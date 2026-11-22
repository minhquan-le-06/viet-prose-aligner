"""Stdlib HTTP server + single HTML page (same pattern as ocr-vi review)."""
from __future__ import annotations

import io
import json
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .core import Engine, UserError

HTML = Path(__file__).with_name("review.html")
PAD_X, PAD_Y = 30, 12


class Crops:
    """Line crops from the page PDFs. Works without PDFs/pymupdf: `png()` just returns None."""

    def __init__(self, lines: dict[str, Path | None], pdfs: dict[str, Path | None], dpi: dict[str, int], cache: Path):
        self.pdfs, self.dpi, self.cache = pdfs, dpi, cache
        self.boxes: dict[str, dict] = {}
        for side, p in lines.items():
            if p and Path(p).exists():
                self.boxes[side] = {(r["page"], r["idx"]): r["box"] for r in map(json.loads, Path(p).read_text(
                    encoding="utf-8").splitlines()) if r.get("box")}
        self.lock = threading.Lock()

    def available(self) -> dict[str, bool]:
        return {s: bool(self.pdfs.get(s) and Path(self.pdfs[s]).exists() and s in self.boxes) for s in ("zh", "vi")}

    def page(self, side: str, page: int, scale: int = 1) -> Path | None:
        pdf = self.pdfs.get(side)
        if not pdf or not Path(pdf).exists():
            return None
        out = self.cache / (f"{side}_{page:04d}.png" if scale == 1 else f"{side}_{page:04d}_x{scale}.png")
        with self.lock:
            if not out.exists():
                try:
                    import pymupdf
                except ImportError:
                    return None
                out.parent.mkdir(parents=True, exist_ok=True)
                with pymupdf.open(pdf) as d:
                    d[page - 1].get_pixmap(dpi=self.dpi[side] * scale, colorspace=pymupdf.csGRAY).save(out)
        return out

    def png(self, side: str, page: int, idx: int, scale: int = 1) -> bytes | None:
        """Line crop; scale 2-3 re-renders the page at that multiple of the DPI (cached) for the zoom view."""
        scale = max(1, min(3, int(scale)))
        box = self.boxes.get(side, {}).get((page, idx))
        png = self.page(side, page, scale) if box else None
        if not png:
            return None
        from PIL import Image
        with Image.open(png) as im:
            x0, y0, x1, y1 = box
            c = im.crop((max(0, int(x0 * scale) - PAD_X * scale), max(0, int(y0 * scale) - PAD_Y * scale),
                         min(im.width, int(x1 * scale) + PAD_X * scale), min(im.height, int(y1 * scale) + PAD_Y * scale)))
            buf = io.BytesIO()
            c.save(buf, "PNG")
            return buf.getvalue()


def make_handler(eng: Engine, crops: Crops):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _send(self, code: int, body: bytes, ctype: str, cache: str = "no-store") -> None:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", cache)
            self.end_headers()
            self.wfile.write(body)

        def _json(self, obj, code: int = 200) -> None:
            self._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

        def do_GET(self):
            u = urlparse(self.path)
            q = {k: v[0] for k, v in parse_qs(u.query).items()}
            try:
                if u.path == "/":
                    self._send(200, HTML.read_bytes(), "text/html; charset=utf-8")
                elif u.path == "/api/state":
                    self._json({"book": eng.book, "reviewer": eng.reviewer, "sections": eng.overview(),
                                "triage": eng.has_triage, "images": crops.available(), "dirty": sorted(eng.dirty)})
                elif u.path == "/api/section":
                    self._json(eng.section_payload(q["sec"]))
                elif u.path == "/api/queue":
                    self._json(eng.queue())
                elif u.path == "/api/crop":
                    data = crops.png(q["side"], int(q["page"]), int(q["idx"]), int(q.get("scale", 1)))
                    if data is None:
                        self._send(404, b"no image", "text/plain")
                    else:
                        self._send(200, data, "image/png", "no-cache")  # same URL is another book's crop on the same port
                else:
                    self._send(404, b"not found", "text/plain")
            except UserError as e:
                self._json({"error": str(e)}, 400)
            except KeyError as e:
                self._json({"error": f"thiếu hoặc sai tham số {e}"}, 400)

        def do_POST(self):
            u = urlparse(self.path)
            try:
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
                if u.path == "/api/op":
                    sec = body.pop("sec")
                    op = body.pop("op")
                    r = eng.apply(sec, op, body.pop("k", None), **body)
                    # one round trip per keypress: the queue and the section list come back too
                    self._json({**r, **eng.section_payload(sec), "queue": eng.queue(), "sections": eng.overview()})
                elif u.path == "/api/reviewed":
                    eng.set_reviewed(body["sec"], bool(body["value"]))
                    self._json({**eng.section_payload(body["sec"]), "queue": eng.queue(), "sections": eng.overview()})
                elif u.path in ("/api/save", "/api/reset"):
                    done = eng.save() if u.path == "/api/save" else eng.reset()
                    sec = body.get("sec")
                    self._json({"done": done, **(eng.section_payload(sec) if sec else {}),
                                "queue": eng.queue(), "sections": eng.overview()})
                elif u.path == "/api/export":
                    self._json({"path": str(eng.export_gold())})
                else:
                    self._send(404, b"not found", "text/plain")
            except UserError as e:
                self._json({"error": str(e)}, 400)
            except (KeyError, ValueError, TypeError) as e:
                self._json({"error": f"yêu cầu không hợp lệ: {e!r}"}, 400)

    return H


def serve(eng: Engine, crops: Crops, port: int, open_browser: bool = True) -> int:
    srv = ThreadingHTTPServer(("127.0.0.1", port), make_handler(eng, crops))
    url = f"http://127.0.0.1:{srv.server_address[1]}/"
    print(f"human-labelling: {url}  (Ctrl+C to stop)", flush=True)
    if open_browser:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0
