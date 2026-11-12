"""Sentence splitting for Hán text and the plain-text page format used by the tests and the evaluation."""

from __future__ import annotations

import re
from pathlib import Path

from .post_zh import CLOSE, STOPS

_SENT = re.compile(r"[^" + STOPS + r"]*[" + STOPS + r"]+[" + CLOSE + r"]*|[^" + STOPS + r"]+$")


def sentences(text: str) -> list[str]:
    """Split after 。！？ (closing quotes stay with the sentence they end)."""
    return [s for s in _SENT.findall(re.sub(r"\s+", "", text)) if s]


def read_page(path: Path) -> list[dict]:
    """Text page → lines. One column per row, an empty row before a paragraph, `# ` before a heading.

    A page that opens in the middle of a paragraph has no empty row at the top."""
    lines, para = [], False
    for row in path.read_text(encoding="utf-8").splitlines():
        row = row.strip()
        if not row:
            para = True
            continue
        if row.startswith("# "):
            lines.append({"text": row[2:], "kind": "heading", "flags": [], "para": False})
            para = True
            continue
        lines.append({"text": row, "kind": "body", "flags": [], "para": para})
        para = False
    return lines


def page_text(lines: list[dict]) -> str:
    return "".join(ln["text"] for ln in lines if ln.get("kind", "body") in ("body", "note"))
