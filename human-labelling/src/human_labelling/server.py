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

    def page_boxes(self, side: str, page: int) -> dict | None:
        """{pages in the side's PDF, boxes of this page's lines (pixels of `page()`)}."""
        pdf = self.pdfs.get(side)
        if not pdf or not Path(pdf).exists():
            return None
        try:
            import pymupdf
        except ImportError:
            return None
        with self.lock, pymupdf.open(pdf) as d:
            pages = len(d)
        return {"pages": pages, "boxes": {i: box for (p, i), box in self.boxes.get(side, {}).items() if p == page}}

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


class SourceBook:
    """The scanned book the region crops were cut from: a whole page, and where a crop line sits on it.
    `regions[side][n]` = {page, box_px} says that page n of that side's crop PDF is `box_px` (pixels of the
    book page's embedded scan) of book page `page`; that crop page is 1 point per scan pixel. With `box_dpi`,
    `box_px` are pixels of the book page rendered at that dpi and the crop page keeps the book's points."""

    DPI = 150

    def __init__(self, pdf: Path, crops: Crops, offset: int = 0, box_dpi: int | None = None):
        self.pdf, self.crops, self.offset, self.box_dpi = Path(pdf), crops, offset, box_dpi
        self.regions: dict[str, dict] = {}
        for side, crop in crops.pdfs.items():
            found = list(Path(crop).parent.glob("*_regions.json")) if crop else []
            if found:
                self.regions[side] = json.loads(found[0].read_text(encoding="utf-8"))["regions"]

    def info(self) -> dict | None:
        if not self.regions or not self.pdf.is_file():
            return None
        try:
            import pymupdf
        except ImportError:
            return None
        with pymupdf.open(self.pdf) as d:
            return {"pages": len(d), "offset": self.offset}  # printed page = PDF page - offset

    def png(self, page: int) -> Path:
        out = self.crops.cache / f"book_{page:04d}.png"
        with self.crops.lock:
            if not out.exists():
                import pymupdf
                with pymupdf.open(self.pdf) as d:
                    if not 1 <= page <= len(d):
                        raise IndexError(f"trang {page}")
                    out.parent.mkdir(parents=True, exist_ok=True)
                    d[page - 1].get_pixmap(dpi=self.DPI, colorspace=pymupdf.csGRAY).save(out)
        return out

    def locate(self, side: str, page: int, idx: int | None = None) -> dict:
        """{page: book page, rect: [x0, y0, x1, y1] as fractions of it} of a crop line, or of the whole region
        when there is no line box."""
        import pymupdf
        region = self.regions[side][str(page)]
        unit = 72 / self.box_dpi if self.box_dpi else 1  # region box -> points of the crop page
        x0, y0, x1, y1 = (v * unit for v in region["box_px"])
        box = None if idx is None else self.crops.boxes.get(side, {}).get((page, idx))
        if box:
            k = 72 / self.crops.dpi[side]  # line boxes are pixels of the crop page at the OCR dpi
            x0, y0, x1, y1 = x0 + box[0] * k, y0 + box[1] * k, x0 + box[2] * k, y0 + box[3] * k
        with pymupdf.open(self.pdf) as d:
            page_ = d[region["page"] - 1]
            width, height = (page_.rect.width, page_.rect.height) if self.box_dpi else page_.get_images()[0][2:4]
        return {"page": region["page"], "rect": [x0 / width, y0 / height, x1 / width, y1 / height]}


def make_handler(eng: Engine, crops: Crops, book: SourceBook | None = None, result: Path | None = None,
                 part: str | None = None):
    result = Path(result) if result else eng.dir / f"KET_QUA_{eng.book}.json"
    info = book.info() if book else None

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
                    self._send(200, getattr(eng, "html", HTML).read_bytes(), "text/html; charset=utf-8")
                elif u.path == "/api/state":
                    self._json({"book": eng.book, "reviewer": eng.reviewer, "sections": eng.overview(),
                                "triage": eng.has_triage, "images": crops.available(), "source": info, "dirty": sorted(eng.dirty)})
                elif u.path == "/api/section":
                    self._json(eng.section_payload(q["sec"]))
                elif u.path == "/api/queue":
                    self._json(eng.queue())
                elif u.path == "/api/page":  # a whole page of the side's PDF
                    page = crops.page(q["side"], max(1, int(q["page"])))
                    if page is None:
                        self._send(404, b"no image", "text/plain")
                    else:
                        self._send(200, page.read_bytes(), "image/png", "no-cache")
                elif u.path == "/api/boxes":
                    r = crops.page_boxes(q["side"], int(q["page"]))
                    self._json(r if r else {"error": "không có PDF trang"}, 200 if r else 404)
                elif u.path == "/api/locate" and info:
                    self._json(book.locate(q["side"], int(q["page"]), int(q["idx"]) if "idx" in q else None))
                elif u.path == "/api/bookpage" and info:
                    self._send(200, book.png(int(q["page"])).read_bytes(), "image/png", "no-cache")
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
            except (KeyError, ValueError, IndexError) as e:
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
                elif u.path == "/api/result":
                    r = eng.export_result(result, part)
                    sec = body.get("sec")
                    self._json({"result": r, "done": [], **(eng.section_payload(sec) if sec else {}),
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


def serve(eng: Engine, crops: Crops, port: int, open_browser: bool = True, book: SourceBook | None = None,
          result: Path | None = None, part: str | None = None) -> int:
    srv = ThreadingHTTPServer(("127.0.0.1", port), make_handler(eng, crops, book, result, part))
    url = f"http://127.0.0.1:{srv.server_address[1]}/"
    print(f"human-labelling: {url}  (Ctrl+C to stop)", flush=True)
    if open_browser:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0
