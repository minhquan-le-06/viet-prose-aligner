from ocr_vi.base import OcrLine
from ocr_vi.layout import vi_layout


def test_region_mode_has_transliteration_kinds_and_order():
    lines = [
        OcrLine(100, 5, 300, 25, "Phiên âm:", 0.9),
        OcrLine(100, 35, 300, 65, "Bài thơ", 0.9),
        OcrLine(100, 70, 300, 85, "chú nhỏ", 0.9),
        OcrLine(100, 100, 300, 130, "Câu phiên âm", 0.9),
    ]
    got = vi_layout(lines, 400, 200, region_mode=True)
    assert [x.kind for x in got] == ["item_label", "title_vi", "ann_vi", "body"]


def test_region_label_fuzzy_match_and_parenthesized_annotation():
    lines = [
        OcrLine(100, 5, 300, 25, "Phiên ám:", 0.9),
        OcrLine(100, 35, 300, 65, "Bài thơ", 0.9),
        OcrLine(100, 70, 300, 85, "(Thời cái Quý sửu...)", 0.9),
    ]
    got = vi_layout(lines, 400, 200, region_mode=True)
    assert [line.kind for line in got] == ["item_label", "title_vi", "ann_vi"]
