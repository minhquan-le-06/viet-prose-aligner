"""Local web page for checking the lines the OCR vote flagged (`ocr_disagree`, `ocr_fallback`).

  ocr-vi review --workdir work/<book> --out out/<book> --pdf docs/pdf/sach_vi.pdf

Shows each flagged line as an image crop next to what every reader read. Corrections are cached at once in
<workdir>/review.json; the Apply button writes them into <workdir>/ocr/vi_NNNN.json (flags removed, `reviewed`
added) and runs the export again. Standard library only.
"""

from __future__ import annotations

import difflib
import io
import json
import os
import threading
import unicodedata
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from . import cli, readers, render
from .post import align_tokens, parts, skel
from .vote import clean_vlm

WINDOW_SLACK = 4      # words of page text kept on each side of the anchored line
FLAGS = ("ocr_disagree", "ocr_fallback")
REVIEWED = "reviewed"
PAD_X, PAD_Y = 40, 25
CONTEXT = 2          # lines shown above and below a flagged line when the context switch is on
HTML = Path(__file__).with_name("review.html")


# ---------------- data ----------------
def load_lines(workdir: Path) -> tuple[list[dict], dict[str, dict]]:
    """Review items in page order (top to bottom) and every line of every page by key.

    Items are the flagged body/heading lines and lines already reviewed (the anchors), plus, marked `ctx`, the
    CONTEXT lines of any kind (header, footnote, …) above and below each anchor on the same page. Every line
    carries `around`: the keys of its CONTEXT neighbours. `idx` is the line index used by lines.jsonl."""
    items, by_key = [], {}
    region_file = workdir / "tbung_regions.json"
    region_map = json.loads(region_file.read_text(encoding="utf-8")).get("regions", {}) if region_file.exists() else {}
    for p in cli._done_pages(workdir):
        lines, raws, _ = cli.page_lines(workdir, p)
        recs = []
        for i, (ln, merged) in enumerate(zip(lines, raws)):
            flags = [f for f in ln.flags if f in FLAGS]
            region = region_map.get(str(p), {})
            recs.append({"key": f"{p}:{i}", "page": p, "source_page": region.get("page", p),
                         "item_id": region.get("item_id"), "idx": i, "kind": ln.kind, "flags": flags,
                         "text": ln.text, "merged": merged, "box": [ln.x0, ln.y0, ln.x1, ln.y1],
                         "reviewed": REVIEWED in ln.flags, "ctx": False, "anchors": []})
        recs.sort(key=lambda r: (r["box"][1] + r["box"][3]) / 2)     # reading position, whatever the kind
        for pos, r in enumerate(recs):
            r["before"] = [x["key"] for x in recs[max(0, pos - CONTEXT):pos]]
            r["after"] = [x["key"] for x in recs[pos + 1:pos + 1 + CONTEXT]]
            r["around"] = r["before"] + r["after"]
            by_key[r["key"]] = r
        anchor = {r["key"] for r in recs
                  if r["kind"] in ("body", "heading", "title_vi", "ann_vi", "item_label") and
                  (r["flags"] or r["reviewed"])}
        for r in recs:
            if r["key"] in anchor:
                items.append(r)
            else:
                r["anchors"] = [k for k in r["around"] if k in anchor]
                if r["anchors"]:
                    r["ctx"] = True
                    items.append(r)
    return items, by_key


def load_items(workdir: Path) -> list[dict]:
    return load_lines(workdir)[0]


def overlap(a: list[float], b: list[float]) -> float:
    ix = min(a[2], b[2]) - max(a[0], b[0])
    iy = min(a[3], b[3]) - max(a[1], b[1])
    if ix <= 0 or iy <= 0:
        return 0.0
    return ix * iy / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - ix * iy)


def vietocr_text(alt: dict | None, box: list[float]) -> str:
    """VietOCR reading (`vt`) of the detected line that overlaps `box` most."""
    best, best_o = "", 0.0
    for d in (alt or {}).get("lines", []):
        o = overlap(box, [d["x0"], d["y0"], d["x1"], d["y1"]])
        if o > best_o:
            best, best_o = d.get("vt", ""), o
    return best


def span_text(line_text: str, page_text: str) -> str:
    """The words of a whole-page transcription that line up with `line_text` (the span is widened by the
    unmatched words at both ends of the line, so a word the reader got differently stays visible)."""
    a = line_text.split()
    b = clean_vlm(page_text)
    if not a or not b:
        return ""
    # Anchor on the longest run of identical words, then align inside a window around it. A plain global
    # alignment of one line against a whole page ties on repeated words and can match them far away.
    sa, sb = [skel(parts(t)[1]) for t in a], [skel(parts(t)[1]) for t in b]
    blocks = [x for x in difflib.SequenceMatcher(None, sa, sb, autojunk=False).get_matching_blocks() if x.size]
    if not blocks:
        return ""
    ia, jb, _ = max(blocks, key=lambda x: x.size)
    w0 = max(0, jb - ia - WINDOW_SLACK)
    w1 = min(len(b), jb - ia + len(a) + WINDOW_SLACK)
    m = align_tokens(a, b[w0:w1])
    hits = [(i, j) for i, j in enumerate(m) if j is not None]
    if not hits:
        return ""
    (i0, j0), (i1, j1) = hits[0], hits[-1]
    lo = max(w0, w0 + j0 - i0)
    hi = min(len(b), w0 + j1 + (len(a) - 1 - i1) + 1)
    return " ".join(b[lo:hi])


def readings(workdir: Path, item: dict) -> dict:
    p = item["page"]
    out = {}
    for r in readers.READERS:
        f = readers.alt_file(workdir, r, p)
        d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else None
        if r == "vietocr":
            out[r] = vietocr_text(d, item["box"]) if d else ""
        else:
            out[r] = span_text(item["merged"], d.get("text", "")) if d else ""
    return out


# ---------------- cache + apply ----------------
def read_cache(workdir: Path, state: Path | None = None) -> dict:
    f = state or (workdir / "review.json")
    if f.exists():
        d = json.loads(f.read_text(encoding="utf-8"))
        d.setdefault("items", {})
        return d
    return {"pdf": None, "items": {}}


def write_cache(workdir: Path, cache: dict, state: Path | None = None) -> None:
    f = state or (workdir / "review.json")
    f.parent.mkdir(parents=True, exist_ok=True)
    tmp = f.with_suffix(".tmp")
    tmp.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, f)


def same_box(a: list[float], b: list[float]) -> bool:
    return all(abs(x - y) < 1.0 for x, y in zip(a, b))


def apply_reviews(workdir: Path, cache: dict) -> dict:
    """Write the cached corrections into <workdir>/ocr/vi_NNNN.json. The line is found by its box (the line index of
    the export can differ from the order in the file). Returns {"applied": n, "conflicts": [...]}."""
    todo: dict[int, list[tuple[str, dict]]] = {}
    for key, it in cache["items"].items():
        if it.get("status") in ("fixed", "ok") and not it.get("applied"):
            todo.setdefault(it["page"], []).append((key, it))
    applied, conflicts = 0, []
    for p, group in sorted(todo.items()):
        f = workdir / "ocr" / f"vi_{p:04d}.json"
        data = json.loads(f.read_text(encoding="utf-8"))
        changed = False
        for key, it in group:
            ln = next((d for d in data["lines"] if same_box([d["x0"], d["y0"], d["x1"], d["y1"]], it["box"])), None)
            if ln is None or ln["text"] not in (it["merged"], it["text"]):
                conflicts.append(key)
                continue
            ln["text"] = it["text"]
            ln["flags"] = [x for x in ln.get("flags", []) if x not in FLAGS]
            if REVIEWED not in ln["flags"]:
                ln["flags"].append(REVIEWED)
            it["applied"] = True
            applied += 1
            changed = True
        if changed:
            tmp = f.with_suffix(".tmp")
            tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            os.replace(tmp, f)
    return {"applied": applied, "conflicts": conflicts}


# ---------------- images ----------------
def page_png(workdir: Path, pdf: Path, p: int) -> Path:
    png = readers.page_image(workdir, p)
    if not png.exists():
        data = json.loads((workdir / "ocr" / f"vi_{p:04d}.json").read_text(encoding="utf-8"))
        render.render_page(pdf, p, int(data.get("dpi", 300)), png)
    return png


def crop_png(png: Path, box: list[float]) -> bytes:
    from PIL import Image  # noqa: PLC0415

    with Image.open(png) as im:
        x0, y0, x1, y1 = box
        c = im.crop((max(0, int(x0) - PAD_X), max(0, int(y0) - PAD_Y), min(im.width, int(x1) + PAD_X),
                     min(im.height, int(y1) + PAD_Y)))
        buf = io.BytesIO()
        c.save(buf, "PNG")
        return buf.getvalue()


def marked_page_png(png: Path, box: list[float], width: int = 1100) -> bytes:
    from PIL import Image, ImageDraw  # noqa: PLC0415

    with Image.open(png) as im:
        rgb = im.convert("RGB")
        ImageDraw.Draw(rgb).rectangle(box, outline=(220, 30, 30), width=max(3, im.width // 400))
        rgb = rgb.resize((width, round(im.height * width / im.width)))
        buf = io.BytesIO()
        rgb.save(buf, "PNG")
        return buf.getvalue()


# ---------------- server ----------------
class Review:
    def __init__(self, workdir: Path, out: Path, pdf: Path, state: Path | None = None):
        self.workdir, self.out, self.pdf = workdir, out, pdf
        self.state_path = state
        self.lock = threading.Lock()
        self.cache = read_cache(workdir, state)
        self.cache["pdf"] = pdf.as_posix()
        self.items, self.by_key = load_lines(workdir)
        self.readings: dict[str, dict] = {}

    def row(self, it: dict) -> dict:
        c = self.cache["items"].get(it["key"], {})
        # a line reviewed on another machine (flag `reviewed` in <workdir>/ocr) counts as done without a cache entry
        done = it["reviewed"] and not c
        return {"key": it["key"], "page": it["page"], "source_page": it.get("source_page", it["page"]),
                "item_id": it.get("item_id"), "idx": it["idx"], "kind": it["kind"], "ctx": it["ctx"],
                "anchors": it["anchors"], "flags": it["flags"] or ([c["flag"]] if c.get("flag") else []),
                "text": it["text"], "saved": it["text"] if done else c.get("text"),
                "status": "ok" if done else c.get("status"), "applied": done or bool(c.get("applied"))}

    def state(self) -> dict:
        return {"pdf": self.pdf.as_posix(), "context": CONTEXT, "items": [self.row(it) for it in self.items]}

    def item(self, key: str) -> dict | None:
        it = self.by_key.get(key)
        if it is None:
            return None
        with self.lock:
            if key not in self.readings:
                self.readings[key] = readings(self.workdir, it)
        return {"key": key, "box": it["box"], "merged": it["text"], "readings": self.readings[key],
                "before": [self.row(self.by_key[k]) for k in it["before"]],
                "after": [self.row(self.by_key[k]) for k in it["after"]]}

    def save(self, key: str, text: str | None) -> bool:
        it = self.by_key.get(key)
        if it is None:
            return False
        with self.lock:
            if text is None:
                self.cache["items"].pop(key, None)
            else:
                text = " ".join(text.split())
                self.cache["items"][key] = {
                    "page": it["page"], "idx": it["idx"], "box": it["box"], "merged": it["merged"], "text": text,
                    "status": "ok" if text == it["text"] else "fixed", "applied": False,
                    "flag": (it["flags"] or [""])[0]}
            write_cache(self.workdir, self.cache, self.state_path)
        return True

    def apply(self) -> dict:
        with self.lock:
            res = apply_reviews(self.workdir, self.cache)
            write_cache(self.workdir, self.cache, self.state_path)
            if res["applied"]:
                cli.export(self.workdir, self.out, reviews=[self.state_path] if self.state_path else [])
        self.items, self.by_key = load_lines(self.workdir)
        self.readings.clear()
        res["left"] = sum(1 for it in self.items if it["flags"] and not it["ctx"])
        return res

    def png(self, kind: str, key: str) -> bytes | None:
        it = self.by_key.get(key)
        if it is None:
            return None
        with self.lock:   # pymupdf is not thread safe
            png = page_png(self.workdir, self.pdf, it["page"])
        return crop_png(png, it["box"]) if kind == "crop" else marked_page_png(png, it["box"])


def make_handler(rv: Review):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):  # quiet
            pass

        def _send(self, code: int, body: bytes, ctype: str) -> None:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _json(self, obj, code: int = 200) -> None:
            self._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

        def do_GET(self):
            u = urlparse(self.path)
            q = parse_qs(u.query)
            key = (q.get("key") or [""])[0]
            try:
                if u.path == "/":
                    self._send(200, HTML.read_bytes(), "text/html; charset=utf-8")
                elif u.path == "/api/state":
                    self._json(rv.state())
                elif u.path == "/api/item":
                    d = rv.item(key)
                    self._json(d, 200) if d else self._json({"error": "unknown key"}, 404)
                elif u.path in ("/img/crop", "/img/page"):
                    b = rv.png(u.path.rsplit("/", 1)[1], key)
                    self._send(200, b, "image/png") if b else self._json({"error": "unknown key"}, 404)
                else:
                    self._json({"error": "not found"}, 404)
            except Exception as e:  # noqa: BLE001 - report to the page instead of dropping the connection
                self._json({"error": f"{type(e).__name__}: {e}"}, 500)

        def do_POST(self):
            n = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(n) or b"{}")
            try:
                if self.path == "/api/save":
                    ok = rv.save(body.get("key", ""), body.get("text"))
                    self._json({"ok": ok}, 200 if ok else 404)
                elif self.path == "/api/apply":
                    self._json(rv.apply())
                else:
                    self._json({"error": "not found"}, 404)
            except Exception as e:  # noqa: BLE001
                self._json({"error": f"{type(e).__name__}: {e}"}, 500)

    return H


def resolve_pdf(arg: str | None, workdir: Path, state: Path | None = None) -> Path:
    """--pdf, else the path remembered in review.json (stored relative to the working directory)."""
    pdf = arg or read_cache(workdir, state).get("pdf")
    if not pdf:
        raise SystemExit("review: give --pdf <path to the PDF>, e.g. --pdf docs/pdf/sach_vi.pdf")
    p = Path(pdf)
    if not p.exists():     # Vietnamese file names come composed (NFC) or decomposed (NFD); NTFS compares exactly
        for form in ("NFC", "NFD"):
            q = Path(unicodedata.normalize(form, pdf))
            if q.exists():
                p = q
                break
    if not p.exists():
        raise SystemExit(f"review: PDF not found: {p} (run from the project folder or pass --pdf)")
    try:
        return Path(os.path.relpath(p))
    except ValueError:    # another drive
        return p.resolve()


def serve(workdir: Path, out: Path, pdf: Path, port: int, open_browser: bool, state: Path | None = None) -> int:
    rv = Review(workdir, out, pdf, state)
    flagged = sum(1 for it in rv.items if it["flags"])
    srv = ThreadingHTTPServer(("127.0.0.1", port), make_handler(rv))
    url = f"http://127.0.0.1:{port}/"
    print(f"review: {len(rv.items)} lines ({flagged} still flagged) -> {url}   Ctrl+C to stop")
    if open_browser:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
    return 0
