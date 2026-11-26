"""Ring books (book.json "marks": "ring"): 。 is the only printed mark, readers miss rings, frame ornaments are junk."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ocr_zh.vote_zh import drop_junk, flag_sparse, merge_page, missing_runs, ring_vote  # noqa: E402


def col(text, x=1000, w=200, h=2800, kind="body"):
    return {"x0": x, "y0": 300, "x1": x + w, "y1": 300 + h, "text": text, "kind": kind, "flags": [], "conf": 0.9}


def test_blind_reader_has_no_vote():
    assert ring_vote({"cols": "。", "hpage": "", "qwen": ""}, {"cols"}) == ("。", None)
    assert ring_vote({"cols": "", "hpage": "", "qwen": "。"}, {"cols", "qwen"}) == ("。", "punct_single")
    assert ring_vote({"cols": "，", "hpage": "", "qwen": "。"}, {"cols", "qwen"}) == ("。", None)
    assert ring_vote({"cols": "", "hpage": "", "qwen": ""}, {"cols"}) == ("", None)


def test_marks_survive_two_blind_readers():
    """Page 25: cols saw the rings, the two page readers none of them."""
    lines = [col("冤。故受異名別號。昔日本人倫之類。今生爲殊")]
    page = "冤故受異名別號昔日本人倫之類今生爲殊"
    out, _ = merge_page(lines, {"hpage": page, "qwen": page}, rings=True)
    assert out[0]["text"] == "冤。故受異名別號。昔日本人倫之類。今生爲殊"
    assert out[0]["flags"] == []
    out, _ = merge_page([col("冤。故受異名別號。昔日本人倫之類。今生爲殊")], {"hpage": page, "qwen": page})
    assert "。" not in out[0]["text"]                 # the default vote is unchanged


def test_numerals_are_not_footnote_markers():
    lines = [col("不知其身有難逢者三。何者爲三。一者")]
    out, _ = merge_page(lines, {"hpage": "不知其身有難逢者何者爲一者", "qwen": "不知其身有難逢者何者爲一者"}, rings=True)
    assert "者三。" in out[0]["text"]


def test_junk_columns():
    page = "夫卵胎濕化性同見聞覺知豈異種因造業積冤故受異名別號啟白跪白云"
    lines = [col("夫卵胎濕化性同見聞覺知豈異種因造業積", 2000), col("冤故受異名別號", 1800),
             col("图片中没有文字。", 100, 60, 300), col("18", 100, 60, 60), col("子父丁", 100, 50, 200),
             col("跪自云。", 1500, 100, 500), col("曲曲曲曲曲曲曲曲", 1200)]
    assert drop_junk(lines, {"hpage": page, "qwen": page}) == 3
    assert [ln["kind"] for ln in lines] == ["body", "body", "noise", "noise", "noise", "body", "body"]


def test_preamble_and_empty_crop():
    page = "舉文殊見女子近佛坐三昧\n網明出得。\n冤家之子喪我家風"
    lines = [col("图片中的文本是\n\n舉文殊見女子近佛坐三昧", 2000), col("图中没有文字", 1800), col("冤家之子喪我家風", 1600)]
    assert drop_junk(lines, {"hpage": page, "qwen": page}) == 0
    assert [ln["text"] for ln in lines] == ["舉文殊見女子近佛坐三昧", "網明出得", "冤家之子喪我家風"]
    assert "char_filled" in lines[1]["flags"]


def test_sparse_and_missing():
    ok = [col("原夫四大本無。五蘊非有。由空起妄。妄成色") for _ in range(8)]
    bad = [col("原夫四大本無五蘊非有由空起妄妄成色") for _ in range(8)] + [col("原夫四大本無五蘊非有。由空起妄妄成色")]
    assert flag_sparse([ok, ok, bad]) == 9 and not ok[0]["flags"]
    assert missing_runs("啓跪白云", [("hpage", "啓白再拈香胡跪白云"), ("qwen", "啓白再拈香胡跪白云")]) == [0]
    assert missing_runs("啓跪白云", [("hpage", "啓白再拈香胡跪白云"), ("qwen", "啓跪白云")]) == []
