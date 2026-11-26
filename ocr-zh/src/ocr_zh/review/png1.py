"""Crop and outline 1-bit page images without Pillow (review packages made by tools/pack_punct_review.py).

Only reads what `write_1bit` writes: grayscale, 1 bit, no row filter. 1 = white."""

from __future__ import annotations

import struct
import zlib
from functools import lru_cache
from pathlib import Path

_BITS = [bytes((b >> k) & 1 for k in range(7, -1, -1)) for b in range(256)]
_SIG = b"\x89PNG\r\n\x1a\n"


def _chunk(kind: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def write_1bit(width: int, height: int, packed: bytes) -> bytes:
    """packed: rows of ceil(width / 8) bytes, most significant bit first."""
    n = (width + 7) // 8
    raw = b"".join(b"\0" + packed[y * n:(y + 1) * n] for y in range(height))
    return _SIG + _chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 1, 0, 0, 0, 0)) + \
        _chunk(b"IDAT", zlib.compress(raw, 9)) + _chunk(b"IEND", b"")


@lru_cache(maxsize=4)
def _read(path: str) -> tuple[int, int, bytes]:
    data, at, idat, head = Path(path).read_bytes(), len(_SIG), b"", None
    while at < len(data):
        size, kind = struct.unpack(">I4s", data[at:at + 8])
        body = data[at + 8:at + 8 + size]
        if kind == b"IHDR":
            head = struct.unpack(">IIBBBBB", body)
        elif kind == b"IDAT":
            idat += body
        at += 12 + size
    w, h, depth, colour, *_ = head
    raw = zlib.decompress(idat)
    n = (w + 7) // 8 + 1
    if depth != 1 or colour != 0 or any(raw[y * n] for y in range(h)):
        raise ValueError("not a 1-bit page image: install Pillow (pip install pillow)")
    return w, h, b"".join(raw[y * n + 1:(y + 1) * n] for y in range(h))


def page_png(path: Path, box: list[float] | None, mark: bool, pad: int) -> bytes:
    """Whole page (box None), page with the box outlined in red (mark), or the box with a margin."""
    w, h, bits = _read(str(path))
    n = (w + 7) // 8
    x0, y0, x1, y1 = (0, 0, w, h) if box is None else (int(v) for v in box)
    if box is None or mark:
        cx0, cy0, cx1, cy1 = 0, 0, w, h
    else:
        cx0, cy0, cx1, cy1 = max(0, x0 - pad), max(0, y0 - pad), min(w, x1 + pad), min(h, y1 + pad)
    rows = []
    for y in range(cy0, cy1):
        row = bytearray(b"".join([_BITS[b] for b in bits[y * n:(y + 1) * n]])[cx0:cx1])
        if box is not None and mark and y0 - 3 <= y < y1 + 3:
            a, b = max(0, x0 - 3), min(w, x1 + 3)
            if y < y0 + 3 or y >= y1 - 3:
                row[a:b] = b"\2" * (b - a)
            else:
                for s in (a, b - 6):
                    row[s:s + 6] = b"\2" * 6
        rows.append(b"\0" + bytes(row))
    return _SIG + _chunk(b"IHDR", struct.pack(">IIBBBBB", cx1 - cx0, cy1 - cy0, 8, 3, 0, 0, 0)) + \
        _chunk(b"PLTE", b"\0\0\0\xff\xff\xff\xff\0\0") + _chunk(b"IDAT", zlib.compress(b"".join(rows), 1)) + \
        _chunk(b"IEND", b"")
