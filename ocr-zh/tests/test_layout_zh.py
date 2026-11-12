import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ocr_zh.base import OcrLine  # noqa: E402
from ocr_zh.cli import page_rows  # noqa: E402
from ocr_zh.layout_zh import extend_columns, han_layout  # noqa: E402
from ocr_zh.split_zh import read_page  # noqa: E402

W, H = 1650, 2340


def col(x, y0, y1, text, w=40, conf=0.95):
    return OcrLine(x, y0, x + w, y1, text, conf)


def page():
    """Page 8 in small: header, title, six columns (two indented), margin title, page number, seal."""
    return [
        OcrLine(1050, 190, 1350, 215, "越南漢文小説集成", 0.9),
        col(1280, 300, 480, "第一回", w=70),
        col(900, 380, 1980, "天地生我祖享。"), col(830, 300, 950, "定。後世子孫。"),
        col(760, 380, 1980, "驩州阮景族"), col(690, 300, 1980, "縣。後流居"), col(620, 300, 1980, "除吴賊"),
        col(550, 300, 1500, "順天庚戌年。"),
        col(1450, 500, 580, "驩州記", w=25), col(1440, 1900, 1990, "二七四", w=25),
        col(1300, 1800, 1850, "PDG", conf=0.5),
    ]


def test_reading_order_kinds_and_paragraphs():
    lines = han_layout(page(), W, H)
    body = [ln for ln in lines if ln.kind in ("body", "heading")]
    assert [ln.text[:2] for ln in body] == ["第一", "天地", "定。", "驩州", "縣。", "除吴", "順天"]
    assert body[0].kind == "heading"
    assert [ln.para for ln in body[1:]] == [True, False, True, False, False, False]
    kinds = {ln.text: ln.kind for ln in lines}
    assert kinds["越南漢文小説集成"] == "header" and kinds["驩州記"] == "header" and kinds["二七四"] == "page_no"
    assert kinds["PDG"] in ("noise", "header")


def test_extend_keeps_the_indent():
    boxes = [(900, 380, 940, 1900), (830, 300, 870, 1980), (760, 300, 800, 1980), (690, 300, 730, 1980)]
    out = extend_columns(boxes, H)
    assert out[0][1] == 380 and out[0][3] == 1980


def test_page_rows_round_trip(tmp_path):
    lines = [ln.to_dict() for ln in han_layout(page(), W, H)]
    f = tmp_path / "han_0008.txt"
    f.write_text("\n".join(page_rows(lines)) + "\n", encoding="utf-8")
    back = read_page(f)
    want = [ln for ln in lines if ln["kind"] in ("body", "heading")]
    assert [(ln["text"], ln["kind"], ln["para"]) for ln in back] == [(ln["text"], ln["kind"], ln["para"]) for ln in want]
