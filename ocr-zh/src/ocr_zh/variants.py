"""Variant glyphs: a comparison key under which 爲/為, 說/説, 吳/吴 are the same character.

The key is the simplified form (OpenCC t2s). It is only used to compare readers, never written out. It also merges
a few characters that are really different (發/髮): such an error is then taken for a variant and left alone.
"""

from __future__ import annotations

from functools import lru_cache

_EXTRA = {"眞": "真", "卽": "即", "旣": "既", "敎": "教", "淸": "清", "靑": "青", "幷": "并", "並": "并", "竝": "并"}


@lru_cache(maxsize=1)
def _converter():
    from opencc import OpenCC  # noqa: PLC0415

    return OpenCC("t2s")


@lru_cache(maxsize=None)
def fold(ch: str) -> str:
    """The comparison key of one character."""
    ch = _EXTRA.get(ch, ch)
    out = _converter().convert(ch)
    return _EXTRA.get(out, out) if len(out) == 1 else ch


@lru_cache(maxsize=1)
def _to_traditional():
    from opencc import OpenCC  # noqa: PLC0415

    return OpenCC("s2t")


def is_simplified(ch: str) -> bool:
    """Is it a simplified form (诗, not 教 or 為)?"""
    return _to_traditional().convert(ch) != ch


def fold_text(text: str) -> str:
    return "".join(fold(ch) for ch in text)


def load_glossary(path) -> dict[str, str]:
    """A book's table of misread characters: one `wrong<TAB>right` per line, `#` starts a comment.

    For a name that every reader gets wrong (灝 read as 瀕 瀦 瀾 …). The left side may hold several characters,
    each of them is replaced by the right one."""
    table = {}
    for row in open(path, encoding="utf-8"):
        row = row.split("#")[0].strip()
        if row:
            wrong, right = row.split()[:2]
            table.update({w: right for w in wrong if w != right})
    return table


def apply_glossary(lines: list[dict], table: dict[str, str]) -> int:
    """Replace the listed characters in body and heading lines; every change is flagged `char_glossary`."""
    n = 0
    for ln in lines:
        if ln.get("kind", "body") not in ("body", "heading") or not any(c in table for c in ln["text"]):
            continue
        edits = [{"pos": i, "kind": "glossary", "a": c, "text": table[c], "votes": {}}
                 for i, c in enumerate(ln["text"]) if c in table]
        ln["text"] = "".join(table.get(c, c) for c in ln["text"])
        taken = {e["pos"] for e in edits}        # the glossary settles these: a vote on the same character is moot
        kept = [e for e in ln.get("edits", []) if not (e["pos"] in taken and len(e["text"]) == 1)]
        ln["edits"] = sorted([*kept, *edits], key=lambda e: e["pos"])
        ln["flags"] = sorted({f for f in ln.get("flags", []) if not f.startswith("char_")} |
                             {"char_" + e["kind"] for e in ln["edits"]})
        n += len(edits)
    return n
