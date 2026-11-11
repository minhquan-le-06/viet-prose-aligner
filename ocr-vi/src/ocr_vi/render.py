"""PDF pages -> PNG images."""

from __future__ import annotations

from pathlib import Path


def page_count(pdf: Path) -> int:
    import pymupdf  # noqa: PLC0415

    with pymupdf.open(pdf) as d:
        return len(d)


def render_page(pdf: Path, page_no: int, dpi: int, out: Path) -> None:
    """Render one page (1-based) to a grey PNG. Existing files are kept."""
    import pymupdf  # noqa: PLC0415

    if out.exists():
        return
    out.parent.mkdir(parents=True, exist_ok=True)
    with pymupdf.open(pdf) as d:
        d[page_no - 1].get_pixmap(dpi=dpi, colorspace=pymupdf.csGRAY).save(out)


def parse_pages(spec, total: int) -> list[int]:
    """"7-11,20" or ["7-11", 20] -> [7, 8, 9, 10, 11, 20]; empty -> every page."""
    if not spec:
        return list(range(1, total + 1))
    items = spec.split(",") if isinstance(spec, str) else spec
    out: list[int] = []
    for item in items:
        s = str(item).strip()
        if not s:
            continue
        a, _, b = s.partition("-")
        out.extend(range(int(a), int(b or a) + 1))
    return [p for p in dict.fromkeys(out) if 1 <= p <= total]
