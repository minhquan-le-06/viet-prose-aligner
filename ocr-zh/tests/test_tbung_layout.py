from ocr_zh.base import OcrLine
from ocr_zh.layout_zh import han_layout
from ocr_zh.readers import region_qwen_lines
from ocr_zh.vote_zh import merge_page


def test_horizontal_han_rows_are_left_to_right_and_typed():
    lines = [
        OcrLine(20, 40, 60, 70, "正文", 0.9),
        OcrLine(100, 5, 180, 45, "題目", 0.9),
        OcrLine(30, 75, 50, 85, "小注", 0.9),
        OcrLine(0, 40, 15, 70, "詩", 0.9),
    ]
    got = han_layout(lines, 200, 100, horizontal_rows=True)
    assert [x.text for x in got] == ["題目", "詩", "正文", "小注"]
    assert [x.kind for x in got] == ["title_zh", "poem_zh", "poem_zh", "ann_zh"]


def test_region_frame_uses_qwen_rows_and_roles():
    text = "自述二首\n時蓋癸丑十六歲也\n其一\n自覺年方志學秋\n功名欲遂每勤劬"
    got = region_qwen_lines(text, [1100, 1000])
    assert [line["text"] for line in got] == text.splitlines()
    assert [line["kind"] for line in got] == ["title_zh", "ann_zh", "poem_zh", "poem_zh", "poem_zh"]
    assert got[0]["y0"] == 0 and got[-1]["y1"] == 1000


def test_region_hunyuan_only_votes_without_replacing_qwen_rows():
    qwen = "自述二首\n時蓋癸丑十六歲也\n其一\n自覺年方志學秋\n功名欲遂每勤劬"
    frame = region_qwen_lines(qwen, [1100, 1000])
    hunyuan = "蓋癸丑十六也時\n其一\n學勤其是道 秋劬寶奴合由\n志每書筆中 方遂計鋤隨 年欲活耕處 必出"
    got, _ = merge_page(frame, {"hpage": hunyuan}, punctuation=False)
    assert [line["text"] for line in got] == qwen.splitlines()
    assert [line["kind"] for line in got[:3]] == ["title_zh", "ann_zh", "poem_zh"]
