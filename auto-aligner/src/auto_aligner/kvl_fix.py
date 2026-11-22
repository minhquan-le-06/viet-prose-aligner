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
    (re.compile(r"\b((?:xuống|ra|ngoài|dưới) )(bề)\b", re.I), "bể"),
    (re.compile(r"\b(sồ)(?= (?:sách|sàng)\b)", re.I), "sổ"),
    (re.compile(r"\b((?:xong|mượn|nộp|bỏ|lấy|thấy|thành|là|cầm) )(quyền)\b(?= (?:rồi|xem|trắng|đến|đem|mà|của|thi|văn|bài)\b|[.,;:?!”]|$)", re.I), "quyển"),
    (re.compile(r"\b((?:giặc|địch|khi|bị) )(nồi)\b", re.I), "nổi"),
    (re.compile(r"\b((?:cửa|trông|làm|sổ) )(sồ)\b", re.I), "sổ"),
    (re.compile(r"\b(chạm )(trồ)\b", re.I), "trổ"),
    (re.compile(r"(“)(Quyền)(?= (?:tôi|của|này|ấy)\b|$)"), "quyển"),
    (re.compile(r"\b(chạm )(trò)(?= tỉ-m)", re.I), "trổ"),
    (re.compile(r"\b(kè)\b(?= cho nghe)", re.I), "kể"),
]


_DE_KEEP_PREV = {"đầu", "chủ", "kỳ", "khoa"}
_DE_KEEP_NEXT = {"thi", "bài", "mục", "tên", "tựa", "thơ", "cập", "nghị", "phòng", "kháng", "xuất", "danh", "bạt", "kỳ", "cương"}
_BE_PREV = {"xuống", "vượt", "trên", "giữa", "bờ", "to", "ra", "thần", "dưới"}
_KE_NEXT = {"sai", "hết", "rõ", "lại", "cho", "rằng", "chuyện", "truyện", "tội"}
_WORD = re.compile(r"(\w+)([^\w]*)", re.U)


def _ctx_tones(text: str) -> str:
    """đề->để, bề->bể, kề->kể by neighbouring words (tone only). Ambiguous cases that no rule covers stay."""
    ws = [(m.group(1), m.start(1), m.end(1), m.group(2)) for m in _WORD.finditer(text)]
    out, last = [], 0
    for k, (w, a, b, tail) in enumerate(ws):
        lw = w.lower()
        prev = ws[k - 1][0].lower() if k else ""
        nxt = ws[k + 1][0].lower() if k + 1 < len(ws) else ""
        new = None
        if lw == "đề" and prev not in _DE_KEEP_PREV and nxt not in _DE_KEEP_NEXT:
            new = "để"
        elif lw == "bề" and prev in _BE_PREV:
            new = "bể"
        elif lw == "kề" and (nxt in _KE_NEXT or text[b:b + 1] == ":"):
            new = "kể"
        if new:
            out.append(text[last:a] + _keep_case(w, new))
            last = b
    return "".join(out) + text[last:] if out else text


def _keep_case(old: str, new: str) -> str:
    return new[0].upper() + new[1:] if old[:1].isupper() else new


VI_LITERAL = [("tỉ-mi ", "tỉ-mỉ "), ("Bá.Nhạc", "Bá-Nhạc")]


def fix_vi_text(text: str, log: list, where) -> str:
    out = text
    for a, b in VI_LITERAL:
        out = out.replace(a, b)
    n = VI_MARKER.subn("", out)
    if n[1]:
        out = n[0]
        log.append((*where, "marker", text, out))
    for bad, good in VI_SAFE.items():
        out = re.sub(rf"\b{bad}\b", good, out, flags=re.I)
    out = _ctx_tones(out)
    for rx, good in VI_CTX:
        if rx.groups == 1:
            out = rx.sub(lambda m, g=good: _keep_case(m.group(1), g), out)
        elif rx.groups == 2:  # keep the context word, change only the last group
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
