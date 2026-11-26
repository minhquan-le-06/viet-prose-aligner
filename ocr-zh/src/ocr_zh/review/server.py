"""Local review server:  python -X utf8 -m ocr_zh.review --out out/<book> --work work/<book> [--state review/<book>/<name>.json]

Shows each flagged column (crop of the page image) next to its editable text. Corrections go to
<out>/review_state.json; lines.jsonl is never touched. Needs Pillow (already a dependency)."""

from __future__ import annotations

import argparse
import io
import json
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .core import CONTEXT, Review

HTML = Path(__file__).with_name("review.html")
PAD = 40


def image_png(work: Path, page: int, box: list[float] | None, mark: bool) -> bytes | None:
    p = work / "pages" / f"han_{page:04d}.png"
    if not p.exists():
        return None
    try:
        from PIL import Image, ImageDraw  # noqa: PLC0415
    except ImportError:      # a review package on a machine without Pillow
        from .png1 import page_png  # noqa: PLC0415

        return page_png(p, box, mark, PAD)
    im = Image.open(p).convert("RGB")
    buf = io.BytesIO()
    if box is None:
        im.save(buf, "PNG")
    elif mark:      # whole page at full resolution (the page can be zoomed), box outlined
        ImageDraw.Draw(im).rectangle(box, outline=(255, 0, 0), width=6)
        im.save(buf, "PNG")
    else:
        x0, y0, x1, y1 = box
        im.crop((max(0, x0 - PAD), max(0, y0 - PAD), min(im.width, x1 + PAD), min(im.height, y1 + PAD))).save(buf, "PNG")
    return buf.getvalue()


def make_handler(rv: Review, work: Path):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _send(self, code, body: bytes, ctype):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _json(self, obj, code=200):
            self._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

        def do_GET(self):
            u = urlparse(self.path)
            q = parse_qs(u.query)
            key = (q.get("key") or [""])[0]
            try:
                if u.path == "/":
                    self._send(200, HTML.read_bytes(), "text/html; charset=utf-8")
                elif u.path == "/api/items":
                    self._json({"context": CONTEXT, "items": rv.items(every="all" in q)})
                elif u.path == "/api/item":
                    d = rv.detail(key)
                    self._json(d, 200) if d else self._json({"error": "unknown key"}, 404)
                elif u.path in ("/img/crop", "/img/page"):
                    d = rv.detail(key)
                    b = image_png(work, d["page"], d["box"], u.path.endswith("page")) if d else None
                    self._send(200, b, "image/png") if b else self._json({"error": "no image"}, 404)
                else:
                    self._json({"error": "not found"}, 404)
            except Exception as e:  # noqa: BLE001
                self._json({"error": f"{type(e).__name__}: {e}"}, 500)

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
            try:
                if self.path == "/api/save":
                    ok = rv.save(body.get("key", ""), body.get("text"), body.get("done", False), body.get("who", ""))
                    self._json({"ok": ok}, 200 if ok else 404)
                elif self.path == "/api/apply":
                    self._json(rv.apply())
                elif self.path == "/api/export":
                    self._json({"files": [str(p) for p in rv.export()]})
                else:
                    self._json({"error": "not found"}, 404)
            except Exception as e:  # noqa: BLE001
                self._json({"error": f"{type(e).__name__}: {e}"}, 500)

    return H


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="ocr_zh.review", description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True, help="the book's export folder, e.g. out/kien-van-luc")
    ap.add_argument("--work", required=True, help="the book's workdir (page images), e.g. work/kien-van-luc")
    ap.add_argument("--port", type=int, default=8766)
    ap.add_argument("--state", help="file for the corrections; collaborators use review/<book>/<name>.json (default <out>/review_state.json)")
    ap.add_argument("--no-browser", action="store_true")
    ap.add_argument("--export", action="store_true", help="only write out/review_text/*.txt and exit")
    a = ap.parse_args(argv)
    rv = Review(Path(a.out), Path(a.work), Path(a.state) if a.state else None)
    if a.export:
        for p in rv.export():
            print(p)
        return 0
    items = rv.items()
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), make_handler(rv, Path(a.work)))
    url = f"http://127.0.0.1:{a.port}/"
    items = [i for i in items if not i["ctx"]]
    print(f"review: {len(items)} flagged lines, {sum(i['done'] for i in items)} done -> {url}   Ctrl+C to stop")
    if not a.no_browser:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
    return 0
