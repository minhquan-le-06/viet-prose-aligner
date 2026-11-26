"""Woodblock profile (work/<book>/book.json) for the Việt layout: generation / name headings, tight footnotes."""
from ocr_vi.base import OcrLine
from ocr_vi.layout import vi_layout

W, H = 3550, 5050


def ln(x0, x1, y0, text, h=150):
    return OcrLine(x0, y0, x1, y0 + h, text, 0.9)


def page():
    """Shaped like page 661: a short centred title block, body lines, a footnote set as tight as the body."""
    body = [ln(240, 3240, 2400 + 124 * i, "Thiền sư họ Đỗ, người huyện Chu Diên, thân cao bảy thước ba tấc " + str(i))
            for i in range(17)]
    return [ln(1057, 2298, 1713, "Thế hệ thứ hai: 1 người"), ln(1057, 2366, 1870, "Thiền sư PHÁP HIỀN (626)"),
            ln(1430, 1998, 2066, "3?626)"), *body,
            ln(458, 3248, 4671, "1. Lăng Già (Lankavatara): Tên một ngọn núi ở Sri Lanca, tương truyền là nơi"),
            ln(282, 2966, 4772, "Phật đã hiện thân thuyết pháp.")]


def kinds(woodblock):
    return {ln.text[:8]: ln.kind for ln in vi_layout(page(), W, H, woodblock=woodblock)}


def test_default_unchanged():
    k = kinds(False)
    assert k["Thế hệ t"] == "body" and k["1. Lăng "] == "body"


def test_woodblock_titles_and_footnote():
    k = kinds(True)
    assert k["Thế hệ t"] == "heading" and k["Thiền sư"] in ("heading", "body")
    assert k["3?626)"] == "heading"
    assert k["1. Lăng "] == "footnote" and k["Phật đã "] == "footnote"
    assert sum(v == "body" for v in k.values()) >= 1
