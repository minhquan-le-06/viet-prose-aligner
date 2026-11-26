"""Woodblock profile (work/<book>/book.json): no punctuation added, 世 headings, two-column notes paired."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ocr_zh.base import OcrLine  # noqa: E402
from ocr_zh.layout_zh import han_layout  # noqa: E402
from ocr_zh.post_zh import post_page  # noqa: E402

W, H = 2400, 3500


def page():
    """Shaped like page 944 of the Thiền uyển tập anh: a column with a two-column note in the middle."""
    def c(x0, x1, y0, y1, t):
        return OcrLine(x0, y0, x1, y1, t, 0.95)
    return [
        c(2119, 2317, 629, 1841, "禪苑集英語録卷上"),
        c(1946, 2139, 457, 3081, "儒逰扶董鄉建初寺無言通禪師本廣州人"),
        c(1761, 1942, 457, 3081, "也姓鄭氏少慕空學不治家產務州雙林"),
        c(1550, 1765, 453, 3088, "寺受業處性沉厚寡言黙識了逰事槩故時"),
        c(1373, 1558, 465, 1259, "人號無通言"),
        c(1469, 1565, 1233, 1597, "傳登日"),
        c(1365, 1569, 1570, 3081, "常一日禮佛次有禪者問"),
        c(1362, 1498, 1214, 1600, "不語通"),
        c(1150, 1384, 457, 3081, "座主禮甚麽師云禮佛禪者指佛像云祗這"),
    ]


def test_default_profile_unchanged():
    body = [ln for ln in han_layout(page(), W, H) if ln.kind == "body"]
    assert not any("note_pair" in ln.flags for ln in body)


def test_note_pair_and_heading():
    lines = han_layout(page(), W, H, woodblock=True)
    by = {ln.text: ln for ln in lines}
    assert by["禪苑集英語録卷上"].kind == "heading"
    assert "傳登日不語通" in by and "note_pair" in by["傳登日不語通"].flags      # right box first
    order = [ln.text for ln in lines if ln.kind in ("body", "heading")]
    i = order.index("傳登日不語通")
    assert order[i - 1] == "人號無通言" and order[i + 1] == "常一日禮佛次有禪者問"
    assert not by["常一日禮佛次有禪者問"].para


def test_generation_heading():
    lines = [OcrLine(2100, 400, 2300, 1000, "第三世四人", 0.9), OcrLine(1800, 400, 2000, 3000, "杜太傅武" * 10, 0.9),
             OcrLine(1600, 400, 1800, 3000, "文" * 40, 0.9), OcrLine(1400, 400, 1600, 3000, "武" * 40, 0.9)]
    assert next(ln for ln in han_layout(lines, W, H, woodblock=True) if ln.text.startswith("第三世")).kind == "heading"
    assert next(ln for ln in han_layout(lines, W, H) if ln.text.startswith("第三世")).kind == "body"


def test_no_stop_added():
    def mk():
        return [{"text": "常一日禮佛次有禪者問", "kind": "body", "flags": [], "para": True},
                {"text": "座主禮甚麽", "kind": "body", "flags": [], "para": True}]
    a, b = mk(), mk()
    post_page(a, markers=False)
    post_page(b, markers=False, stops=False)
    assert a[0]["text"].endswith("。") and not b[0]["text"].endswith("。") and not b[1]["text"].endswith("。")


def test_woodblock_strips_vlm_chatter():
    from ocr_zh.base import OcrLine
    from ocr_zh.layout_zh import han_layout

    texts = [chr(0xFEFF) + "师問云", "图片中没有文字。", "图片中的文字内容是禪苑"]
    lines = [OcrLine(900 - 200 * i, 300, 1000 - 200 * i, 2000, t, 1.0) for i, t in enumerate(texts)]
    out = [o.text for o in han_layout(lines, 1400, 2400, woodblock=True) if o.text]
    assert sorted(out) == sorted(["师問云", "禪苑"])
