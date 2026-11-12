"""Hán OCR readers and their merge.

Each reader writes one JSON per page under <workdir>/ocr_alt/<reader>/han_<page>.json and skips pages that
are already there, so a stopped run continues where it was. Readers run in separate processes:

  cols   PP-OCRv6 column boxes; HunyuanOCR reads every column crop (the frame)    GPU (detector on CPU is fine)
  hpage  HunyuanOCR on the body region of the page, one text                      GPU
  qwen   Qwen3-VL on the whole page, one text, small notes in （）                 GPU (2 x T4)

merge_pages() votes them (vote_zh), post-processes (post_zh) and writes <workdir>/ocr/han_<page>.json.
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

READERS = ("cols", "hpage", "qwen")
DEFAULTS = {"readers": list(READERS), "hunyuan_model": "tencent/HunyuanOCR",
            "qwen_model": "Qwen/Qwen3-VL-8B-Instruct", "qwen_max_pixels": 2_000_000, "hunyuan_max_side": 2600}
CROP_PROMPT = "请提取图片中的文字内容。"
HUNYUAN_DOC_PROMPT = ("提取文档图片中正文的所有信息用markdown格式表示，其中页眉、页脚部分忽略，表格用html格式表达，"
                      "文档中公式用latex格式表示，按照阅读顺序组织进行解析。")
QWEN_PROMPT = ("這是一頁豎排的漢文古籍排印本，由右至左、由上至下閱讀。請逐字抄錄正文，保留原書的繁體字形與全部標點"
               "（。，、；：？！「」『』《》），不要改寫或簡化。正文中的雙行小字夾注用全形括號（）括起，放在原位置。"
               "校記號碼寫作〔一〕〔二〕。略去頁眉、頁碼和印章。只輸出抄錄的文字，每段一行。")


def log(msg: str) -> None:
    print(msg, flush=True)


def settings(job: dict) -> dict:
    return {**DEFAULTS, **{k: v for k, v in (job or {}).items() if k in DEFAULTS}}


def page_image(workdir: Path, p: int) -> Path:
    return workdir / "pages" / f"han_{p:04d}.png"


def alt_file(workdir: Path, reader: str, p: int) -> Path:
    return workdir / "ocr_alt" / reader / f"han_{p:04d}.json"


def out_file(workdir: Path, p: int) -> Path:
    return workdir / "ocr" / f"han_{p:04d}.json"


def past_deadline() -> bool:
    """HVA_OCR_DEADLINE (epoch seconds): stop starting new pages after it (Kaggle session limit)."""
    d = os.environ.get("HVA_OCR_DEADLINE")
    return bool(d) and time.time() > float(d)


def _save(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def _load(path: Path) -> dict | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def detect(image_path: str, tier: str = "medium") -> list[tuple[float, float, float, float]]:
    """PP-OCRv6 text boxes (x0, y0, x1, y1). CPU: Kaggle's Python has no CUDA build of Paddle."""
    from paddleocr import TextDetection  # noqa: PLC0415

    if "det" not in _CACHE:
        _CACHE["det"] = TextDetection(model_name=f"PP-OCRv6_{tier}_det", device="cpu", enable_mkldnn=False)
    res = _CACHE["det"].predict(image_path)[0]
    j = res.json["res"] if hasattr(res, "json") else res
    return [(min(float(pt[0]) for pt in poly), min(float(pt[1]) for pt in poly),
             max(float(pt[0]) for pt in poly), max(float(pt[1]) for pt in poly)) for poly in j["dt_polys"]]


_CACHE: dict = {}


def _hunyuan(cfg: dict):
    import torch  # noqa: PLC0415
    from transformers import AutoProcessor, HunYuanVLForConditionalGeneration  # noqa: PLC0415

    proc = AutoProcessor.from_pretrained(cfg["hunyuan_model"], use_fast=False)
    model = HunYuanVLForConditionalGeneration.from_pretrained(cfg["hunyuan_model"], torch_dtype=torch.float16,
                                                              device_map="cuda").eval()
    return proc, model


def _chat(proc, model, img, prompt: str, max_new: int, **gen) -> str:
    import torch  # noqa: PLC0415

    msgs = [{"role": "user", "content": [{"type": "image", "image": img}, {"type": "text", "text": prompt}]}]
    inp = proc.apply_chat_template(msgs, add_generation_prompt=True, tokenize=True, return_dict=True,
                                   return_tensors="pt").to(model.device)
    with torch.no_grad():
        g = model.generate(**inp, max_new_tokens=max_new, do_sample=False, **gen)
    return proc.batch_decode(g[:, inp["input_ids"].shape[1]:], skip_special_tokens=True)[0].strip()


def _chat_conf(proc, model, img, prompt: str, max_new: int, **gen) -> tuple[str, float]:
    """Like _chat, with the mean top probability of the generated tokens (layout uses it to drop seal noise)."""
    import torch  # noqa: PLC0415

    msgs = [{"role": "user", "content": [{"type": "image", "image": img}, {"type": "text", "text": prompt}]}]
    inp = proc.apply_chat_template(msgs, add_generation_prompt=True, tokenize=True, return_dict=True,
                                   return_tensors="pt").to(model.device)
    with torch.no_grad():
        g = model.generate(**inp, max_new_tokens=max_new, do_sample=False, output_scores=True,
                           return_dict_in_generate=True, **gen)
    text = proc.batch_decode(g.sequences[:, inp["input_ids"].shape[1]:], skip_special_tokens=True)[0].strip()
    probs = [float(torch.softmax(s[0].float(), -1).max()) for s in g.scores] or [0.0]
    return text, sum(probs) / len(probs)


def _fit(img, max_side: int | None = None, max_pixels: int | None = None):
    from PIL import Image  # noqa: PLC0415

    w, h = img.size
    s = 1.0
    if max_side:
        s = min(s, max_side / max(w, h))
    if max_pixels:
        s = min(s, (max_pixels / (w * h)) ** 0.5)
    return img if s >= 1 else img.resize((max(1, int(w * s)), max(1, int(h * s))), Image.LANCZOS)


def _each_page(reader: str, workdir: Path, pages: list[int], read_one) -> None:
    """read_one(page) -> dict to save, or None. One bad page does not stop the others."""
    for p in pages:
        if alt_file(workdir, reader, p).exists():
            continue
        if past_deadline():
            log(f"han reader {reader}: time budget used up before page {p}; run again to continue")
            break
        t0 = time.time()
        try:
            data = read_one(p)
        except Exception as exc:  # noqa: BLE001
            traceback.print_exc()
            log(f"han reader {reader} page {p}: FAILED ({type(exc).__name__}: {exc})")
            continue
        if not data:
            log(f"han reader {reader} page {p}: empty")
            continue
        secs = round(time.time() - t0, 1)
        _save(alt_file(workdir, reader, p), {"reader": reader, "page": p, **data, "secs": secs})
        log(f"han reader {reader} page {p}: {secs:.0f}s")


def read_cols(workdir: Path, pages: list[int], cfg: dict, pad: int = 12) -> None:
    from PIL import Image  # noqa: PLC0415

    from .layout_zh import extend_columns  # noqa: PLC0415

    proc, model = _hunyuan(cfg)

    def one(p: int) -> dict:
        path = page_image(workdir, p)
        img = Image.open(path).convert("RGB")
        lines = []
        for x0, y0, x1, y1 in extend_columns(detect(str(path)), img.height):
            crop = img.crop((max(0, x0 - pad), max(0, y0 - pad), min(img.width, x1 + pad), min(img.height, y1 + pad)))
            text, conf = _chat_conf(proc, model, crop, CROP_PROMPT, 200, repetition_penalty=1.08)
            if text:
                lines.append({"x0": x0, "y0": y0, "x1": x1, "y1": y1, "text": text, "conf": round(conf, 4)})
        return {"size": [img.width, img.height], "lines": lines}

    _each_page("cols", workdir, pages, one)


def frame_lines(a: dict) -> list[dict]:
    """Reader `cols` page → lines in reading order with layout kinds and paragraph starts."""
    from .base import OcrLine  # noqa: PLC0415
    from .layout_zh import han_layout  # noqa: PLC0415

    w, h = a["size"]
    ols = [OcrLine(ln["x0"], ln["y0"], ln["x1"], ln["y1"], ln["text"], float(ln.get("conf", 1.0)), engine="cols")
           for ln in a["lines"] if ln["text"].strip()]
    return [o.to_dict() for o in han_layout(ols, w, h) if o.text]      # a box that held only the VLM preamble is gone


def body_box(lines: list[dict], size: list[int], pad: int = 30) -> list[int] | None:
    body = [ln for ln in lines if ln["kind"] in ("body", "heading")]
    if not body:
        return None
    return [int(max(0, min(ln["x0"] for ln in body) - pad)), int(max(0, min(ln["y0"] for ln in body) - pad)),
            int(min(size[0], max(ln["x1"] for ln in body) + pad)), int(min(size[1], max(ln["y1"] for ln in body) + pad))]


def read_hpage(workdir: Path, pages: list[int], cfg: dict) -> None:
    from PIL import Image  # noqa: PLC0415

    proc, model = _hunyuan(cfg)

    def one(p: int) -> dict | None:
        a = _load(alt_file(workdir, "cols", p))
        if not a:
            raise RuntimeError("no column reading for this page yet")
        box = body_box(frame_lines(a), a["size"])
        if box is None:
            return None
        img = _fit(Image.open(page_image(workdir, p)).convert("RGB").crop(box), max_side=cfg["hunyuan_max_side"])
        text = _chat(proc, model, img, HUNYUAN_DOC_PROMPT, 2048, repetition_penalty=1.08)
        return {"text": text} if text else None

    _each_page("hpage", workdir, pages, one)


def read_qwen(workdir: Path, pages: list[int], cfg: dict) -> None:
    import torch  # noqa: PLC0415
    from PIL import Image  # noqa: PLC0415
    from transformers import AutoModelForImageTextToText, AutoProcessor  # noqa: PLC0415

    proc = AutoProcessor.from_pretrained(cfg["qwen_model"])
    model = AutoModelForImageTextToText.from_pretrained(cfg["qwen_model"], torch_dtype=torch.float16,
                                                        device_map="auto").eval()

    def one(p: int) -> dict | None:
        img = _fit(Image.open(page_image(workdir, p)).convert("RGB"), max_pixels=cfg["qwen_max_pixels"])
        text = _chat(proc, model, img, QWEN_PROMPT, 2048)
        return {"text": text} if text else None

    _each_page("qwen", workdir, pages, one)


def merge_pages(workdir: Path, pages: list[int], use: tuple[str, ...] = ("hpage", "qwen"), post: bool = True,
                save: bool = True, chars: bool = True, glossary: dict[str, str] | None = None) -> dict[int, list[dict]]:
    """Vote and post-process the pages in order (the marker count and paragraph ends run across pages)."""
    from .post_zh import post_page, strip_page_markers  # noqa: PLC0415
    from .vote_zh import merge_page  # noqa: PLC0415

    done: dict[int, tuple[list[dict], dict]] = {}
    expected = 1
    for p in sorted(pages):
        a = _load(alt_file(workdir, "cols", p))
        if not a:
            continue
        lines = frame_lines(a)
        if post:      # markers first, in page order: their count must not depend on the other readers
            expected = strip_page_markers(lines, expected)
        others = {r: (_load(alt_file(workdir, r, p)) or {}).get("text") for r in use}
        done[p] = merge_page(lines, others, chars=chars)
    order = sorted(done)
    for i, p in enumerate(order):
        lines, stats = done[p]
        if post:
            nxt = done[order[i + 1]][0] if i + 1 < len(order) and order[i + 1] == p + 1 else []
            first = next((ln for ln in nxt if ln["kind"] in ("body", "heading")), None)
            post_page(lines, next_starts_para=bool(first and (first["para"] or first["kind"] == "heading")), markers=False)
        if glossary:
            from .variants import apply_glossary  # noqa: PLC0415

            stats["char_glossary"] = apply_glossary(lines, glossary)
        tag = "han:" + "+".join(stats["readers"]) + ("+post" if post else "")
        for ln in lines:
            ln["engine"] = tag
        if save:
            _save(out_file(workdir, p), {"engine": "han_ensemble", "lines": lines, "stats": stats})
            log(f"ocr han page {p}: [{tag}] chars {stats['chars']}, marks changed {stats['marks_changed']}, "
                f"disputed {stats['marks_disputed']}, markers {stats['markers']}, notes {stats['notes']}; characters voted "
                f"{stats['char_voted']}, inserted {stats['char_inserted']}, disputed {stats['char_disagree']}, "
                f"only in A {stats['char_extra']}")
    return {p: lines for p, (lines, _) in done.items()}


def run_ensemble(workdir: Path, pages: list[int], job: dict, force: bool = False) -> None:
    """Run every configured reader that still has pages to do (one process per GPU), then merge."""
    import torch  # noqa: PLC0415

    cfg = settings(job)
    gpus = torch.cuda.device_count()
    if not gpus:
        raise SystemExit("the Hán readers need a GPU (run them on Kaggle and import the bundle)")
    for reader in [r for r in READERS if r in cfg["readers"]]:      # cols first: the others need its frame
        if force:
            for p in pages:
                alt_file(workdir, reader, p).unlink(missing_ok=True)
        todo = [p for p in pages if not alt_file(workdir, reader, p).exists()]
        if not todo or past_deadline():
            continue
        n = 1 if reader == "qwen" else min(gpus, len(todo))      # qwen needs both T4s for its weights
        log(f"han reader {reader}: {len(todo)} pages, {n} worker(s)")
        base = [sys.executable, "-m", "ocr_zh.readers", reader, "--workdir", str(workdir), "--settings", json.dumps(cfg)]
        if reader == "cols":      # downloads the detector weights once, before the workers start
            subprocess.run([*base, "--pages", ""], env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        procs = []
        for i in range(n):
            env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
            if n > 1:
                env["CUDA_VISIBLE_DEVICES"] = str(i)
            procs.append(subprocess.Popen([*base, "--pages", ",".join(map(str, todo[i::n]))], env=env))
        rc = max(abs(pr.wait()) for pr in procs)
        if rc != 0:
            log(f"han reader {reader}: stopped with exit code {rc}; pages done so far are kept")
        if reader == "cols":
            pages = [p for p in pages if alt_file(workdir, "cols", p).exists()]
    merge_pages(workdir, pages, tuple(r for r in cfg["readers"] if r != "cols"))


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="Run one Hán OCR reader (used by run_ensemble).")
    ap.add_argument("reader", choices=READERS)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--pages", required=True, help="comma-separated 1-based page numbers")
    ap.add_argument("--settings", default="{}")
    a = ap.parse_args(argv)
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    workdir, pages, cfg = Path(a.workdir), [int(x) for x in a.pages.split(",") if x], settings(json.loads(a.settings))
    if a.reader == "cols" and not pages:
        from paddleocr import TextDetection  # noqa: PLC0415

        TextDetection(model_name="PP-OCRv6_medium_det", device="cpu", enable_mkldnn=False)
        return
    {"cols": read_cols, "hpage": read_hpage, "qwen": read_qwen}[a.reader](workdir, pages, cfg)


if __name__ == "__main__":
    main()
