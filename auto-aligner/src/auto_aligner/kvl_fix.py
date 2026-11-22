"""Kiến Văn Lục text fixes applied in prep (story mode only; never touches the OCR work dirs).

Việt: footnote markers "(1)" / "(I)" inside the text, tone-mark OCR errors (safe non-word list + a few
context rules; only tone marks change), a phrase repeated across a line break.
Hán: simplified characters -> traditional (OpenCC s2t, only on lines that contain simplified forms), and
hand fixes. Every change is returned as a log row so the reviewer can check the diff."""
from __future__ import annotations

import re

VI_MARKER = re.compile(r"\s?\((?:\d{1,2}|I{1,3}|l)\)")

# non-words the OCR produced: safe to replace blindly (word-bounded)
VI_SAFE = {"iắm": "lắm", "xorg": "xong", "hộm": "hôm", "nghc": "nghe", "vọug": "vọng", "khầu": "khẩu",
           "nõ": "nỡ", "mún": "món", "khội": "khôi"}
# ambiguous pairs (both are words): change only with the context word right after / before; tone marks only
_V = "mua|xem|cho|làm|tìm|thử|kiểm|xét|giúp|ăn|uống|biết|nói|cầu|mượn|cắt|dùng|nghe|giải|chữa"
VI_CTX = [
    (re.compile(rf"\b(đề)(?= (?:{_V})\b)", re.I), "để"),
    (re.compile(r"\b(kề)(?= (?:cho|lại|rằng|chuyện|truyện|tội)\b)", re.I), "kể"),
    (re.compile(r"\b(nồi)(?= (?:lên|dậy|tiếng|danh|giận|loạn|cơn|sóng|gió)\b)", re.I), "nổi"),
    (re.compile(r"\b(trồ)(?= (?:tài|hoa|cành|thành)\b)", re.I), "trổ"),
    (re.compile(r"((?:xuống|ra|ngoài|dưới) )(bề)", re.I), "bể"),
    (re.compile(r"\b(sồ)(?= (?:sách|sàng)\b)", re.I), "sổ"),
    (re.compile(r"((?:một|bài|nộp|làm xong|chép thành|vào|chép) )(quyền)(?= (?:thi|văn|sách|bài|mà|ra))", re.I), "quyển"),
]


def _keep_case(old: str, new: str) -> str:
    return new[0].upper() + new[1:] if old[:1].isupper() else new


def fix_vi_text(text: str, log: list, where) -> str:
    out = text
    n = VI_MARKER.subn("", out)
    if n[1]:
        out = n[0]
        log.append((*where, "marker", text, out))
    for bad, good in VI_SAFE.items():
        out = re.sub(rf"\b{bad}\b", good, out, flags=re.I)
    for rx, good in VI_CTX:
        if rx.groups == 2:  # keep the context word, change only the last group
            out = rx.sub(lambda m, g=good: m.group(1) + _keep_case(m.group(2), g), out)
        else:
            out = rx.sub(lambda m, g=good: _keep_case(m.group(0), g), out)
    if out != text and not log[-1:] == [(*where, "marker", text, out)]:
        log.append((*where, "tone/word", text, out))
    return out


def dedup_break(prev: str, cur: str, log: list, where) -> str:
    """'... nào cả.' + 'nào cả. Mới ...': drop the repeated words from the start of the next line."""
    pw, cw = prev.split(), cur.split()
    for k in range(min(5, len(pw), len(cw) - 1), 1, -1):
        norm = lambda ws: [re.sub(r"\W", "", w).lower() for w in ws]
        if norm(pw[-k:]) == norm(cw[:k]):
            new = " ".join(cw[k:])
            log.append((*where, "dup", cur, new))
            return new
    return cur


# Simplified-only characters seen in the Hán OCR (list built by scanning the book; variant forms that are
# legitimate in the printed edition — 卧 携 媪 禄 云 余 里 后 斗 ... — are deliberately NOT converted).
SIMPLIFIED = "丛妇觅见体狞恶骇无归顾贷滚静颓阔织对饭带颖愦挂抛撑摇唤户墙禀"
HAN_HAND = [("且戒之曰：一夜", "且戒之曰：「一夜")]
_TABLE = None


def fix_zh_text(text: str, log: list, where) -> str:
    global _TABLE
    if _TABLE is None:
        from opencc import OpenCC
        cc = OpenCC("s2t")
        _TABLE = {ord(c): cc.convert(c) for c in SIMPLIFIED}
    out = text
    for a, b in HAN_HAND:
        out = out.replace(a, b)
    out = out.translate(_TABLE)
    if out != text:
        log.append((*where, "han", text, out))
    return out
