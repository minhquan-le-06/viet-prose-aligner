"""Split a horizontal Han poem region into text rows, and check that the split looks like a poem.

The region crop is already exact. Reading one row at a time removes the reading-order problem (a model that reads a
block may go down the columns or across the rows); each row is a crop of its own. A split that does not look like a
poem is refused, so the caller can flag the item instead of reading it wrongly.
"""
from __future__ import annotations

import numpy as np

POEM_ROW_COUNTS = (4, 6, 8)     # 絕句, 五言/七言 律詩 with 8 lines; 6 covers 排律 cut short
MAX_HEIGHT_RATIO = 1.5          # poem rows have the same height; a bigger ratio is a merged or split band


def ink_bands(gray: np.ndarray, min_ink: float = 0.004, gap: int = 4) -> list[tuple[int, int]]:
    """Horizontal bands (y0, y1) that contain ink, separated by gaps taller than `gap` pixels."""
    ink = gray < 140
    h, w = gray.shape
    rows = np.flatnonzero(ink.sum(axis=1) >= max(2, min_ink * w))
    if not len(rows):
        return []
    bands, start, prev = [], int(rows[0]), int(rows[0])
    for y in rows[1:]:
        y = int(y)
        if y - prev > gap:
            bands.append((start, prev + 1))
            start = y
        prev = y
    bands.append((start, prev + 1))
    return bands


def split_poem(gray: np.ndarray) -> tuple[tuple[list, list] | None, str]:
    """Return ((header_bands, poem_bands), "ok") when the split looks like a poem, else (None, reason).

    Layout: an optional header (title, and an annotation line when smaller) and then 4, 6 or 8 poem rows of equal
    height. Anything else is refused so the caller can flag it."""
    bands = ink_bands(gray)
    if not bands:
        return None, "no ink"
    heights = np.array([b - a for a, b in bands])
    # drop specks: a band under a quarter of the median height is not text
    keep = heights >= 0.25 * np.median(heights)
    bands = [b for b, k in zip(bands, keep) if k]
    # try a header of 0, 1 or 2 bands (title, annotation); the rest must be 4, 6 or 8 rows of equal height
    reasons = []
    for header in (0, 1, 2):
        poem = bands[header:]
        if len(poem) not in POEM_ROW_COUNTS:
            reasons.append(f"{len(poem)} rows after {header} header")
            continue
        ph = np.array([b - a for a, b in poem])
        if ph.max() > MAX_HEIGHT_RATIO * ph.min():
            reasons.append(f"heights differ after {header} header")
            continue
        return (bands[:header], poem), "ok"
    return None, "; ".join(reasons)
