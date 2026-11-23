import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "eval"))

from ocr_zh.split_zh import page_text, read_page  # noqa: E402
from ocr_zh.vote_zh import clean_vlm, merge_page, skeleton  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def body(text):
    return {"text": text, "kind": "body", "flags": []}


def test_clean_vlm():
    assert clean_vlm("图片中的文字内容是：## 萬代不易〔一〕。\n“昨有灸公”") == "萬代不易。「昨有灸公」"


def test_clean_vlm_latex_marker():
    assert clean_vlm("萬代不易$ {}^{〔二〕} $。\n\n驩州") == "萬代不易。驩州"


def test_bracketed_marker_in_the_frame_goes_before_the_vote():
    lines = [body("嘉遠縣[二]。後流居驩州"), body("萬代不易【一】。")]
    merge_page(lines, {"qwen": "嘉遠縣。後流居驩州萬代不易。"})
    assert [ln["text"] for ln in lines] == ["嘉遠縣。後流居驩州", "萬代不易。"]


def test_skeleton():
    assert skeleton("曰：「此也。」男") == ("曰此也男", ["", "：「", "", "。」", ""])


def test_two_readers_outvote_a_on_marks():
    lines = [body("耕種"), body("立業"), body("却說大同有一姓朱，因遠遊")]
    page = "耕種立業。却說大同有一姓朱，因遠遊"
    merge_page(lines, {"hpage": page, "qwen": page})
    assert [ln["text"] for ln in lines] == ["耕種", "立業。", "却說大同有一姓朱，因遠遊"]
    assert lines[1]["flags"] == ["punct_voted"]


def test_punctuation_can_be_disabled_for_unpunctuated_poems():
    lines = [body("天地")]
    merge_page(lines, {"hpage": "天地，", "qwen": "天地。"}, punctuation=False)
    assert lines[0]["text"] == "天地"
    assert not any(flag.startswith("punct_") for flag in lines[0]["flags"])


def test_one_reader_only_flags():
    lines = [body("耕種立業却說大同")]
    merge_page(lines, {"hpage": "耕種立業。却說大同"})
    assert lines[0]["text"] == "耕種立業却說大同" and lines[0]["flags"] == ["punct_disagree"]


def test_marker_read_as_text_is_dropped_real_numeral_kept():
    lines = [body("東烈等社三口，住玉山津，經已十年，剪")]
    merge_page(lines, {"hpage": "東烈等社，住玉山津，經已十年，剪"})
    assert lines[0]["text"] == "東烈等社，住玉山津，經已十年，剪"
    assert "marker_removed" in lines[0]["flags"]


def test_variant_characters_are_neither_replaced_nor_flagged():
    lines = [body("却說景律從父居玉山村，爲人")]
    merge_page(lines, {"hpage": "却说景律从父居玉山村，為人", "qwen": "卻説景律从父居玉山村，为人"})
    assert lines[0]["text"] == "却說景律從父居玉山村，爲人" and lines[0]["flags"] == [] and lines[0]["edits"] == []


def test_two_readers_outvote_a_on_a_character():
    lines = [body("生下一男，名曰瀲，")]
    merge_page(lines, {"hpage": "生下一男，名曰灝，", "qwen": "生下一男，名曰灏，"})
    assert lines[0]["text"] == "生下一男，名曰灝，" and lines[0]["flags"] == ["char_voted"]
    assert lines[0]["edits"] == [{"pos": 7, "kind": "voted", "a": "瀲", "text": "灝",
                                  "votes": {"hpage": "灝", "qwen": "灏"}}]


def test_three_different_characters_keep_a():
    lines = [body("生下一男，名曰瀲，")]
    merge_page(lines, {"hpage": "生下一男，名曰灝，", "qwen": "生下一男，名曰澈，"})
    assert lines[0]["text"] == "生下一男，名曰瀲，" and lines[0]["flags"] == ["char_disagree"]
    assert lines[0]["edits"][0]["kind"] == "disagree"


def test_one_other_reader_never_changes_a_character():
    lines = [body("生下一男，名曰瀲，")]
    merge_page(lines, {"hpage": "生下一男，名曰灝，"})
    assert lines[0]["text"] == "生下一男，名曰瀲，" and "char_disagree" in lines[0]["flags"]


def test_characters_missing_in_a_are_inserted_with_their_marks():
    lines = [body("止取錢一陌，許以散"), body("煎湯，令吞下。")]
    page = "止取錢一陌，許以木瓜散煎湯，令吞下。"
    merge_page(lines, {"hpage": page, "qwen": page})
    assert [ln["text"] for ln in lines] == ["止取錢一陌，許以木瓜散", "煎湯，令吞下。"]
    assert lines[0]["flags"] == ["char_inserted"] and lines[0]["edits"][0]["text"] == "木瓜"


def test_characters_only_in_a_stay_and_are_flagged():
    lines = [body("止取錢一陌，驩州記許以木瓜散")]
    page = "止取錢一陌，許以木瓜散"
    merge_page(lines, {"hpage": page, "qwen": page})
    assert lines[0]["text"] == "止取錢一陌，驩州記許以木瓜散" and lines[0]["flags"] == ["char_extra"]
    assert [(e["kind"], e["text"]) for e in lines[0]["edits"]] == [("extra", "驩州記")]


def test_marks_only_vote_leaves_characters():
    lines = [body("生下一男名曰瀲，")]
    merge_page(lines, {"hpage": "生下一男，名曰灝，", "qwen": "生下一男，名曰灝，"}, chars=False)
    assert lines[0]["text"] == "生下一男，名曰瀲，" and lines[0]["flags"] == ["punct_voted"]


def test_note_brackets_come_from_a_reader():
    lines = [body("不幸爲老翁俗號虎爲老翁所害，棄其瓢篋")]
    merge_page(lines, {"qwen": "不幸爲老翁（俗號虎爲老翁）所害，棄其瓢篋"})
    assert lines[0]["text"] == "不幸爲老翁（俗號虎爲老翁）所害，棄其瓢篋"


def test_reader_of_another_page_is_ignored():
    lines = [body("耕種立業却說大同")]
    _, stats = merge_page(lines, {"hpage": "天地生我祖享。玉嶺之山高，"})
    assert stats["readers"] == ["cols"] and lines[0]["flags"] == []


def test_pages_8_9_vote_reaches_the_reference():
    from eval_zh import score_page, total

    scores = []
    for p in (8, 9):
        ref = read_page(ROOT / f"eval/ref/ref_han{p}.txt")
        hyp = read_page(ROOT / f"tests/data/tool_han{p}.txt")
        perfect = "".join(ln["text"] for ln in ref)
        merge_page(hyp, {"hpage": perfect.replace("（", "").replace("）", ""), "qwen": perfect})
        scores.append(score_page(page_text(ref), page_text(hyp)))
    t = total(scores)
    assert sum(t["fp"].values()) + sum(t["fn"].values()) == 0
    assert t["markers_left"] == 0 and t["notes_hit"] == t["notes_ref"] == 3
