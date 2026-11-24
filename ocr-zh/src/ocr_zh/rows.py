"""Split a horizontal Han poem region into text rows, and measure from the image what each row must look like.

The region crop is already exact. Reading one row at a time removes the reading-order problem (a model that reads a
block may go down the columns or across the rows). The verse rows stand on a grid, so the image also says how many
characters a verse row has; a reading with another length drifted, whatever model it came from.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

INK = 140                 # gray level under which a pixel is ink
MAX_HEIGHT_RATIO = 1.8    # a row this much taller than the median is two rows that touch
SAME_WIDTH = 0.05         # verse rows of one poem have the same ink width, within this share


@dataclass
class Row:
    y0: int
    y1: int
    x0: int
    x1: int
    verse: bool = False

    @property
    def max_chars(self) -> int:
        """Characters are about square, so a row cannot hold many more than width / height."""
        return int(round(1.25 * (self.x1 - self.x0) / max(1, self.y1 - self.y0))) + 2


def _runs(mask: np.ndarray, gap: int) -> list[tuple[int, int]]:
    idx = np.flatnonzero(mask)
    if not len(idx):
        return []
    cut = np.flatnonzero(np.diff(idx) > gap)
    return [(int(a), int(b) + 1) for a, b in zip(idx[np.r_[0, cut + 1]], idx[np.r_[cut, len(idx) - 1]])]


def ink_bands(gray: np.ndarray, min_ink: float = 0.004, gap: int = 4) -> list[tuple[int, int]]:
    """Horizontal bands (y0, y1) that contain ink, separated by gaps taller than `gap` pixels."""
    return _runs((gray < INK).sum(axis=1) >= max(2, min_ink * gray.shape[1]), gap)


def split_rows(gray: np.ndarray) -> tuple[list[Row] | None, str]:
    """(rows top to bottom, "ok"), or (None, reason) when the bands do not look like separate text rows."""
    ink, rows = gray < INK, []
    bands = ink_bands(gray)
    if not bands:
        return None, "no ink"
    median = float(np.median([b - a for a, b in bands]))
    for y0, y1 in bands:
        xs = np.flatnonzero(ink[y0:y1].any(axis=0))
        # specks go; a thin but long band is a row made of the character 一
        if y1 - y0 < 0.25 * median and xs[-1] - xs[0] < 0.5 * median:
            continue
        rows.append(Row(y0, y1, int(xs[0]), int(xs[-1]) + 1))
    tallest = max(r.y1 - r.y0 for r in rows)
    if tallest > MAX_HEIGHT_RATIO * median:
        return None, f"row of height {tallest}, median {median:.0f}"
    # verse rows: the largest group of full-height rows with the same ink width (a tie goes to the group of the last row)
    tall = [r for r in rows if r.y1 - r.y0 >= 0.88 * median]
    best: list[Row] = []
    for ref in reversed(tall):
        w = ref.x1 - ref.x0
        group = [r for r in tall if abs((r.x1 - r.x0) - w) <= SAME_WIDTH * w and abs(r.x0 - ref.x0) <= SAME_WIDTH * w]
        if len(group) > len(best):
            best = group
    for r in best:
        r.verse = True
    return rows, "ok"


def verse_length(gray: np.ndarray, rows: list[Row]) -> int | None:
    """Characters per verse row, counted on the column grid of the verse rows; None when there is no clear grid."""
    verse = [r for r in rows if r.verse]
    if len(verse) < 2:
        return None
    x0, x1 = min(r.x0 for r in verse), max(r.x1 for r in verse)
    profile = np.zeros(x1 - x0)
    for r in verse:
        profile += (gray[r.y0:r.y1, x0:x1] < INK).any(axis=0)
    height = float(np.median([r.y1 - r.y0 for r in verse]))
    cells = [c for c in _runs(profile > 0.12 * len(verse), max(2, int(0.06 * height))) if c[1] - c[0] >= 0.3 * height]
    if not 3 <= len(cells) <= 12:
        return None
    pitch = np.diff([(a + b) / 2 for a, b in cells])
    return len(cells) if pitch.max() <= 1.35 * pitch.min() else None


def middle_gap(gray: np.ndarray, row: Row) -> int:
    """An x between two characters near the middle of the row (the widest gap there): it cuts the row in two."""
    cells = _runs((gray[row.y0:row.y1, row.x0:row.x1] < INK).any(axis=0), 2)
    mid, width = (row.x1 - row.x0) / 2, row.x1 - row.x0
    gaps = [(b[0] - a[1], (a[1] + b[0]) / 2) for a, b in zip(cells, cells[1:])]
    near = [g for g in gaps if abs(g[1] - mid) <= 0.2 * width]
    return row.x0 + int(max(near)[1] if near else mid)
