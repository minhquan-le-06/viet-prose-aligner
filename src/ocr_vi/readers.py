"""Việt OCR ensemble: run the readers, then merge them per page.

Each reader writes one JSON per page under <workdir>/ocr_alt/<reader>/vi_<page>.json and skips pages
that are already there, so a stopped run continues where it was (see past_deadline for Kaggle). Readers run in separate processes
(Paddle, VietOCR and the two VLMs do not fit on one GPU together):

  vietocr  PP-OCRv6 line boxes; per line VietOCR x3 crops + seq2seq                   CPU or GPU
  hunyuan  HunyuanOCR on the body region of the page (needs the vietocr reader)         GPU only
  qwen     Qwen3-VL on the whole page                                                   GPU only (2 x T4)
  pprec    PP-OCRv6 rec per line: punctuation and capitals for reader A. Slow on CPU (about a minute
           a page), so it runs last and only on pages that HunyuanOCR did not cover.

merge_pages() then writes the normal OCR cache <workdir>/ocr/vi_<page>.json (vi_vote.merge_page).
GPU-only readers are skipped on a CPU machine; pages they already read elsewhere are still used.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import traceback
from pathlib import Path

READERS = ("vietocr", "hunyuan", "qwen")
GPU_ONLY = ("hunyuan", "qwen")
DEFAULTS = {"readers": list(READERS), "hunyuan_model": "tencent/HunyuanOCR",
            "qwen_model": "Qwen/Qwen3-VL-8B-Instruct", "qwen_max_pixels": 2_000_000,
            "hunyuan_max_side": 2600, "qwen_batch": 1}
# Seconds per page measured on Kaggle T4 x2 over 12 pages (2 workers for vietocr and hunyuan, qwen one page at a
# time); used by `ocr-vi estimate`. qwen_batch > 1 ran out of GPU memory at 4 pages and is not tuned further.
T4X2_SECS = {"vietocr": 18.0, "hunyuan": 25.0, "qwen": 75.0}
SETUP_SECS = 600        # pip installs + model downloads + model loading of one Kaggle session

HUNYUAN_DOC_PROMPT = ("提取文档图片中正文的所有信息用markdown格式表示，其中页眉、页脚部分忽略，表格用html格式表达，"
                      "文档中公式用latex格式表示，按照阅读顺序组织进行解析。")
QWEN_PROMPT = ("Chép lại chính xác toàn bộ phần thân bài của trang sách tiếng Việt này, giữ nguyên dấu thanh, chữ hoa "
               "và dấu ngoặc kép cong “ ”. Bỏ số trang, số chú thích và phần chú thích cuối trang. "
               "Chỉ trả về văn bản thuần, không markdown.")


def log(msg: str) -> None:
    print(msg, flush=True)


def settings(ocr_vi: dict) -> dict:
    return {**DEFAULTS, **{k: v for k, v in (ocr_vi or {}).items() if k in DEFAULTS}}


def page_image(workdir: Path, p: int) -> Path:
    return workdir / "pages" / f"vi_{p:04d}.png"


def alt_file(workdir: Path, reader: str, p: int) -> Path:
    return workdir / "ocr_alt" / reader / f"vi_{p:04d}.json"


def past_deadline() -> bool:
    """HVA_OCR_DEADLINE (epoch seconds): stop starting new pages after it, so a Kaggle session ends
    by itself with its results saved instead of being killed at the session limit."""
    d = os.environ.get("HVA_OCR_DEADLINE")
    return bool(d) and time.time() > float(d)


def _save(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)      # a killed session never leaves a half-written page


def _load(path: Path) -> dict | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


# ---------------- reader A: line readings ----------------
def _paddle_device(device: str) -> str:
    """GPU only when the installed Paddle is a CUDA build (Kaggle's Python has CPU wheels only)."""
    if device != "cuda":
        return "cpu"
    import paddle  # noqa: PLC0415

    return "gpu:0" if paddle.is_compiled_with_cuda() else "cpu"


_DET = {}


def _detector(device: str = "cpu", tier: str = "medium"):
    from paddleocr import TextDetection  # noqa: PLC0415

    key = (device, tier)
    if key not in _DET:
        # enable_mkldnn=False: the oneDNN path crashes on Windows CPU with paddle 3.3
        _DET[key] = TextDetection(model_name=f"PP-OCRv6_{tier}_det", device=_paddle_device(device), enable_mkldnn=False)
    return _DET[key]


def detect(image_path: str, device: str = "cpu", tier: str = "medium") -> list[tuple[float, float, float, float]]:
    """PP-OCRv6 text-line boxes (x0, y0, x1, y1) of one page image."""
    res = _detector(device, tier).predict(image_path)[0]
    j = res.json["res"] if hasattr(res, "json") else res
    boxes = []
    for poly in j["dt_polys"]:
        xs = [float(pt[0]) for pt in poly]
        ys = [float(pt[1]) for pt in poly]
        boxes.append((min(xs), min(ys), max(xs), max(ys)))
    return boxes


def split_at_gap(im, n: int):
    """Cut a line image into n pieces at the widest inter-word gap near each cut point."""
    import numpy as np  # noqa: PLC0415

    if n < 2:
        return [im]
    ink = (np.asarray(im.convert("L")) < 160).sum(axis=0)
    w = len(ink)
    cuts = []
    for k in range(1, n):
        c = w * k // n
        lo, hi = max(0, c - w // (4 * n)), min(w, c + w // (4 * n))
        best, best_len, run = c, 0, 0
        for x in range(lo, hi):
            if ink[x] == 0:
                run += 1
                if run > best_len:
                    best_len, best = run, x - run // 2
            else:
                run = 0
        cuts.append(best)
    xs = [0, *cuts, w]
    return [im.crop((xs[i], 0, xs[i + 1], im.height)) for i in range(n) if xs[i + 1] > xs[i]]


def _vietocr_predictor(model: str, device: str):
    from vietocr.tool.config import Cfg  # noqa: PLC0415
    from vietocr.tool.predictor import Predictor  # noqa: PLC0415

    cfg = Cfg.load_config_from_name(model)
    cfg["device"] = "cuda:0" if device == "cuda" else "cpu"
    cfg["predictor"]["beamsearch"] = False
    return Predictor(cfg)


def _batched(pred, crops, batch: int = 16):
    texts, probs = [], []
    for i in range(0, len(crops), batch):
        t, p = pred.predict_batch(crops[i:i + batch], return_prob=True)
        texts += list(t)
        probs += [float(x) for x in p]
    return texts, probs


def read_vietocr(workdir: Path, pages: list[int], device: str, tier: str = "medium", pad: int = 4) -> None:
    from PIL import Image  # noqa: PLC0415

    vt = _vietocr_predictor("vgg_transformer", device)
    s2s = _vietocr_predictor("vgg_seq2seq", device)
    _detector(device, tier)      # load (and download) every model before the first page
    for p in pages:
        out = alt_file(workdir, "vietocr", p)
        if out.exists():
            continue
        if past_deadline():
            log(f"vi reader vietocr: time budget used up before page {p}; run again to continue")
            break
        t0 = time.time()
        path = page_image(workdir, p)
        img = Image.open(path).convert("RGB")
        boxes = detect(str(path), device, tier)
        crops = [img.crop((max(0, x0 - pad), max(0, y0 - pad), x1 + pad, y1 + pad)) for x0, y0, x1, y1 in boxes]
        lines = [{"x0": b[0], "y0": b[1], "x1": b[2], "y1": b[3]} for b in boxes]
        if crops:
            texts, probs = _batched(vt, crops)
            for ln, t, pr in zip(lines, texts, probs):
                ln["vt"], ln["conf"] = t, pr
            for n, key in ((2, "vt2"), (3, "vt3")):
                pieces = [split_at_gap(c, n) for c in crops]
                flat, _ = _batched(vt, [x for ps in pieces for x in ps])
                k = 0
                for ln, ps in zip(lines, pieces):
                    ln[key] = " ".join(t.strip() for t in flat[k:k + len(ps)])
                    k += len(ps)
            for ln, t in zip(lines, _batched(s2s, crops)[0]):
                ln["s2s"] = t
        lines = [ln for ln in lines if ln.get("vt", "").strip()]
        _save(out, {"reader": "vietocr", "page": p, "size": list(img.size), "lines": lines,
                    "secs": round(time.time() - t0, 1)})
        log(f"vi reader vietocr page {p}: {len(lines)} lines, {time.time() - t0:.0f}s [{device}]")


def read_pprec(workdir: Path, pages: list[int], device: str, tier: str = "medium", pad: int = 4) -> None:
    """Add the PP-OCRv6 rec reading ("pp") to the lines of pages already read by read_vietocr."""
    import numpy as np  # noqa: PLC0415
    from paddleocr import TextRecognition  # noqa: PLC0415
    from PIL import Image  # noqa: PLC0415

    rec = TextRecognition(model_name=f"PP-OCRv6_{tier}_rec", device=_paddle_device(device), enable_mkldnn=False)
    for p in pages:
        f = alt_file(workdir, "vietocr", p)
        a = _load(f)
        if not a or not a["lines"] or all("pp" in ln for ln in a["lines"]):
            continue
        if past_deadline():
            log(f"vi reader pprec: time budget used up before page {p}; run again to continue")
            break
        t0 = time.time()
        img = Image.open(page_image(workdir, p)).convert("RGB")
        arrays = [np.ascontiguousarray(np.asarray(img.crop((max(0, ln["x0"] - pad), max(0, ln["y0"] - pad),
                                                            ln["x1"] + pad, ln["y1"] + pad)))[:, :, ::-1])
                  for ln in a["lines"]]
        for ln, r in zip(a["lines"], rec.predict(arrays, batch_size=16)):
            j = r.json["res"] if hasattr(r, "json") else r
            ln["pp"] = j.get("rec_text", "")
        a["pp_secs"] = round(time.time() - t0, 1)
        _save(f, a)
        log(f"vi reader pprec page {p}: {len(arrays)} lines, {time.time() - t0:.0f}s")


def pages_needing_pp(workdir: Path, pages: list[int]) -> list[int]:
    """Pages whose merged text still leans on reader A: no HunyuanOCR text, or lines it did not cover."""
    need = []
    for p in pages:
        a = _load(alt_file(workdir, "vietocr", p))
        if not a or not a["lines"] or all("pp" in ln for ln in a["lines"]):
            continue
        st = (_load(workdir / "ocr" / f"vi_{p:04d}.json") or {}).get("stats", {})
        if "hunyuan" not in st.get("readers", []) or st.get("fallback_lines", 0):
            need.append(p)
    return need


# ---------------- frame: reader-A lines with layout kinds ----------------
def frame_lines(a: dict) -> list[dict]:
    """Reader-A page -> lines in reading order with combined text and layout kind."""
    from .base import OcrLine  # noqa: PLC0415
    from .layout import vi_layout  # noqa: PLC0415
    from .post import combine_line  # noqa: PLC0415

    w, h = a["size"]
    ols = [OcrLine(ln["x0"], ln["y0"], ln["x1"], ln["y1"],
                   combine_line(ln["vt"], ln.get("vt2", ""), ln.get("vt3", ""), ln.get("s2s", ""), ln.get("pp", "")),
                   float(ln.get("conf", 0.0)), engine="vi_ensemble") for ln in a["lines"]]
    ols = [o for o in ols if o.text.strip()]
    return [o.to_dict() for o in vi_layout(ols, w, h)]


def body_box(lines: list[dict], size: list[int], pad: int = 30) -> list[int] | None:
    body = [ln for ln in lines if ln["kind"] in ("body", "heading")]
    if not body:
        return None
    return [int(max(0, min(ln["x0"] for ln in body) - pad)), int(max(0, min(ln["y0"] for ln in body) - pad)),
            int(min(size[0], max(ln["x1"] for ln in body) + pad)), int(min(size[1], max(ln["y1"] for ln in body) + pad))]


# ---------------- readers B and C: one text per page ----------------
def _chat(proc, model, img, prompt: str, max_new: int, **gen) -> str:
    import torch  # noqa: PLC0415

    msgs = [{"role": "user", "content": [{"type": "image", "image": img}, {"type": "text", "text": prompt}]}]
    inp = proc.apply_chat_template(msgs, add_generation_prompt=True, tokenize=True, return_dict=True,
                                   return_tensors="pt").to(model.device)
    with torch.no_grad():
        g = model.generate(**inp, max_new_tokens=max_new, do_sample=False, **gen)
    return proc.batch_decode(g[:, inp["input_ids"].shape[1]:], skip_special_tokens=True)[0].strip()


def _chat_many(proc, model, imgs, prompt: str, max_new: int, **gen) -> list[str]:
    """Several pages in one generate call: the decoder is the slow part, and a batch shares its steps."""
    import torch  # noqa: PLC0415

    msgs = [[{"role": "user", "content": [{"type": "image", "image": im}, {"type": "text", "text": prompt}]}]
            for im in imgs]
    proc.tokenizer.padding_side = "left"
    inp = proc.apply_chat_template(msgs, add_generation_prompt=True, tokenize=True, return_dict=True,
                                   return_tensors="pt", padding=True).to(model.device)
    with torch.no_grad():
        g = model.generate(**inp, max_new_tokens=max_new, do_sample=False, **gen)
    return [t.strip() for t in proc.batch_decode(g[:, inp["input_ids"].shape[1]:], skip_special_tokens=True)]


def _fit(img, max_side: int | None = None, max_pixels: int | None = None):
    from PIL import Image  # noqa: PLC0415

    w, h = img.size
    s = 1.0
    if max_side:
        s = min(s, max_side / max(w, h))
    if max_pixels:
        s = min(s, (max_pixels / (w * h)) ** 0.5)
    return img if s >= 1 else img.resize((max(1, int(w * s)), max(1, int(h * s))), Image.LANCZOS)


def _read_pages(reader: str, workdir: Path, pages: list[int], read_one, read_many=None, batch: int = 1) -> None:
    import torch  # noqa: PLC0415

    todo = [p for p in pages if not alt_file(workdir, reader, p).exists()]
    batch = max(1, batch)
    while todo:
        group, todo = todo[:batch], todo[batch:]
        if past_deadline():
            log(f"vi reader {reader}: time budget used up before page {group[0]}; run again to continue")
            break
        t0 = time.time()
        texts: dict[int, str] = {}
        if read_many and len(group) > 1:
            try:
                texts = dict(zip(group, read_many(group)))
            except Exception as exc:  # noqa: BLE001 - out of memory or a bad page: read this group one by one
                batch = max(1, len(group) // 2)      # a batch that does not fit: smaller batches from here on
                log(f"vi reader {reader} pages {group}: batch failed ({type(exc).__name__}: {str(exc)[:200]}), "
                    f"reading one by one; next batches of {batch}")
                torch.cuda.empty_cache()
        share = (time.time() - t0) / len(group)
        for p in group:
            t1 = time.time()
            text, err = texts.get(p, ""), None
            if not text.strip():
                for scale in (1.0, 0.75):       # a page that runs out of GPU memory is retried smaller, once
                    try:
                        text = read_one(p, scale)
                        err = None
                        break
                    except torch.OutOfMemoryError:
                        err = "out of memory"
                        torch.cuda.empty_cache()
                    except Exception as exc:  # noqa: BLE001 - one bad page must not stop the book
                        err = f"{type(exc).__name__}: {exc}"
                        traceback.print_exc()
                        break
            if err or not text.strip():
                log(f"vi reader {reader} page {p}: FAILED ({err or 'empty'}); the merge keeps reader A for this page")
                continue                     # no file: the page is tried again on the next run
            secs = round(share + time.time() - t1, 1)
            _save(alt_file(workdir, reader, p), {"reader": reader, "page": p, "text": text, "secs": secs})
            log(f"vi reader {reader} page {p}: {len(text)} chars, {secs:.0f}s")


def read_hunyuan(workdir: Path, pages: list[int], cfg: dict) -> None:
    import torch  # noqa: PLC0415
    from PIL import Image  # noqa: PLC0415
    from transformers import AutoProcessor, HunYuanVLForConditionalGeneration  # noqa: PLC0415

    mid = cfg["hunyuan_model"]
    proc = AutoProcessor.from_pretrained(mid, use_fast=False)
    model = HunYuanVLForConditionalGeneration.from_pretrained(mid, torch_dtype=torch.float16, device_map="cuda").eval()

    def one(p: int, scale: float) -> str:
        a = _load(alt_file(workdir, "vietocr", p))
        if not a:
            raise RuntimeError("no vietocr reading for this page yet")
        box = body_box(frame_lines(a), a["size"])
        if box is None:
            return ""
        img = Image.open(page_image(workdir, p)).convert("RGB").crop(box)
        img = _fit(img, max_side=int(cfg["hunyuan_max_side"] * scale))
        return _chat(proc, model, img, HUNYUAN_DOC_PROMPT, 2048, repetition_penalty=1.08)

    _read_pages("hunyuan", workdir, pages, one)


def read_qwen(workdir: Path, pages: list[int], cfg: dict) -> None:
    import torch  # noqa: PLC0415
    from PIL import Image  # noqa: PLC0415
    from transformers import AutoModelForImageTextToText, AutoProcessor  # noqa: PLC0415

    mid = cfg["qwen_model"]
    proc = AutoProcessor.from_pretrained(mid)
    model = AutoModelForImageTextToText.from_pretrained(mid, torch_dtype=torch.float16, device_map="auto").eval()

    def image(p: int, scale: float = 1.0):
        img = Image.open(page_image(workdir, p)).convert("RGB")
        return _fit(img, max_pixels=int(cfg["qwen_max_pixels"] * scale * scale))

    def one(p: int, scale: float) -> str:
        return _chat(proc, model, image(p, scale), QWEN_PROMPT, 2048)

    def many(group: list[int]) -> list[str]:
        return _chat_many(proc, model, [image(p) for p in group], QWEN_PROMPT, 2048)

    _read_pages("qwen", workdir, pages, one, many, int(cfg["qwen_batch"]))


# ---------------- merge into the normal OCR cache ----------------
def merge_pages(workdir: Path, pages: list[int], dpi: int, force: bool = False) -> dict:
    from .vote import merge_page  # noqa: PLC0415

    total = {"pages": 0, "words": 0, "disagree": 0, "unresolved": 0, "fallback_lines": 0, "no_vietocr": []}
    for p in pages:
        src = {r: alt_file(workdir, r, p) for r in READERS}
        out = workdir / "ocr" / f"vi_{p:04d}.json"
        a = _load(src["vietocr"])
        if not a:
            total["no_vietocr"].append(p)
            continue
        newest = max(f.stat().st_mtime for f in src.values() if f.exists())
        if out.exists() and not force and out.stat().st_mtime >= newest and \
                (_load(out) or {}).get("engine") == "vi_ensemble":
            continue
        b = (_load(src["hunyuan"]) or {}).get("text")
        c = (_load(src["qwen"]) or {}).get("text")
        lines, stats = merge_page(frame_lines(a), b, c)
        tag = "vi_ensemble:" + "+".join(stats["readers"])
        for ln in lines:
            ln["engine"] = tag
        _save(out, {"engine": "vi_ensemble", "dpi": dpi, "lines": lines, "stats": stats})
        total["pages"] += 1
        for k in ("words", "disagree", "unresolved", "fallback_lines"):
            total[k] += stats[k]
        log(f"ocr vi page {p}: {len(lines)} lines [{tag}] words {stats['words']}, "
            f"disputed {stats['unresolved']}, fallback lines {stats['fallback_lines']}")
    return total


def gpu_count(device: str) -> int:
    if device != "cuda":
        return 1
    import torch  # noqa: PLC0415

    return max(1, torch.cuda.device_count())


def estimate(workdir: Path, pages: list[int], names: list[str]) -> dict:
    """Hours a Kaggle T4 x2 session needs for the pages that are not read yet (from T4X2_SECS)."""
    left = {r: sum(not alt_file(workdir, r, p).exists() for p in pages) for r in READERS if r in names}
    secs = sum(n * T4X2_SECS[r] for r, n in left.items())
    return {"pages": len(pages), "pages_left": left, "seconds_per_page": round(sum(T4X2_SECS[r] for r in left), 1),
            "hours": round((secs + (SETUP_SECS if secs else 0)) / 3600, 2)}


def run_ensemble(workdir: Path, pages: list[int], device: str, dpi: int, ocr_vi: dict, force: bool = False) -> dict:
    """Run every configured reader that still has pages to do (one process each), then merge."""
    cfg = settings(ocr_vi)
    unknown = [r for r in cfg["readers"] if r not in READERS]
    if unknown:
        raise ValueError(f"unknown Việt reader(s) {unknown}; choose from {READERS}")
    for reader in [r for r in READERS if r in cfg["readers"]]:      # vietocr first: the others need its lines
        if force:
            for p in pages:
                alt_file(workdir, reader, p).unlink(missing_ok=True)
        todo = [p for p in pages if not alt_file(workdir, reader, p).exists()]
        if not todo:
            continue
        if past_deadline():
            log(f"vi reader {reader}: not started, time budget used up ({len(todo)} pages left)")
            continue
        if reader in GPU_ONLY and device != "cuda":
            log(f"vi reader {reader}: skipped, needs a GPU ({len(todo)} pages; run them on Kaggle and import the bundle)")
            continue
        # vietocr and hunyuan fit on one GPU: one worker per GPU, pages dealt out in turn.
        # qwen (8B) needs both T4s for its weights, so it runs as one process.
        n = 1 if reader == "qwen" else min(gpu_count(device), len(todo))
        log(f"vi reader {reader}: {len(todo)} pages [{device}, {n} worker(s)]")
        base = [sys.executable, "-m", "ocr_vi.readers", reader, "--workdir", str(workdir), "--device", device,
                "--settings", json.dumps(cfg)]
        if n > 1 and reader == "vietocr":
            # one process with no pages first: it downloads the weights, so the workers do not write the same files
            subprocess.run([*base, "--pages", ""], env={**os.environ, "PYTHONIOENCODING": "utf-8", "CUDA_VISIBLE_DEVICES": "0"})
        procs = []
        for i in range(n):
            cmd = [*base, "--pages", ",".join(map(str, todo[i::n]))]
            env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
            if n > 1:
                env["CUDA_VISIBLE_DEVICES"] = str(i)
            procs.append(subprocess.Popen(cmd, env=env))
        rc = max(abs(pr.wait()) for pr in procs)
        if rc != 0:
            log(f"vi reader {reader}: stopped with exit code {rc}; pages done so far are kept")
            if reader == "vietocr" and not any(alt_file(workdir, "vietocr", p).exists() for p in pages):
                raise RuntimeError("the vietocr reader failed; the other readers and the merge need it")
        if reader == "vietocr":      # the other readers only take pages that have their line frame
            pages = [p for p in pages if alt_file(workdir, "vietocr", p).exists()]
    merge_pages(workdir, pages, dpi, force)
    need = pages_needing_pp(workdir, pages)
    if need and not past_deadline():
        log(f"vi reader pprec: {len(need)} pages lean on reader A (no HunyuanOCR text or uncovered lines)")
        cmd = [sys.executable, "-m", "ocr_vi.readers", "pprec", "--workdir", str(workdir), "--device", device,
               "--pages", ",".join(map(str, need))]
        rc = subprocess.run(cmd, env={**os.environ, "PYTHONIOENCODING": "utf-8"}).returncode
        if rc != 0:
            log(f"vi reader pprec: stopped with exit code {rc}; those pages keep VietOCR punctuation")
        again = merge_pages(workdir, need, dpi)      # the vietocr files are newer now, so these pages re-merge
        log(f"ocr vi: {again['pages']} pages merged again with PP-OCR punctuation")
    return summary(workdir, pages)


def summary(workdir: Path, pages: list[int]) -> dict:
    """Totals over the merged pages (not only the ones merged in this run)."""
    t = {"pages": 0, "words": 0, "disagree": 0, "unresolved": 0, "fallback_lines": 0, "no_vietocr": []}
    for p in pages:
        d = _load(workdir / "ocr" / f"vi_{p:04d}.json")
        if not d:
            t["no_vietocr"].append(p)
            continue
        t["pages"] += 1
        for k in ("words", "disagree", "unresolved", "fallback_lines"):
            t[k] += d.get("stats", {}).get(k, 0)
    return t


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="Run one Việt OCR reader (used by run_ensemble).")
    ap.add_argument("reader", choices=[*READERS, "pprec"])
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--pages", required=True, help="comma-separated 1-based page numbers")
    ap.add_argument("--settings", default="{}")
    a = ap.parse_args(argv)
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    workdir, pages, cfg = Path(a.workdir), [int(x) for x in a.pages.split(",") if x], settings(json.loads(a.settings))
    if a.reader == "vietocr":
        read_vietocr(workdir, pages, a.device)
    elif a.reader == "pprec":
        read_pprec(workdir, pages, a.device)
    elif a.reader == "hunyuan":
        read_hunyuan(workdir, pages, cfg)
    else:
        read_qwen(workdir, pages, cfg)


if __name__ == "__main__":
    main()
