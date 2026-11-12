import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "eval"))

from ocr_zh.post_zh import balance, normalise, number, post_page, strip_markers  # noqa: E402
from ocr_zh.split_zh import page_text, read_page, sentences  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def body(text, para=False):
    return {"text": text, "kind": "body", "flags": [], "para": para}


def test_number():
    assert [number(s) for s in ("一", "十", "十二", "二十")] == [1, 10, 12, 20]


def test_normalise_marks_and_spaces():
    assert normalise("姑少待耶？﹂瀲答曰:") == "姑少待耶？」瀲答曰："
    assert normalise("第一節 天之轉也", "heading") == "第一節 天之轉也"
    assert normalise("天 地,生") == "天地，生"


def test_bracketed_marker_always_removed():
    text, expected, flags = strip_markers("萬代不易〔一〕。", 1)
    assert (text, expected, flags) == ("萬代不易。", 2, [])


def test_marker_with_bracket_piece():
    text, expected, flags = strip_markers("東烈等社三口，住玉山津", 1)
    assert (text, expected, flags) == ("東烈等社，住玉山津", 4, ["marker_removed"])


def test_bare_marker_needs_the_sequence():
    assert strip_markers("纔到腰狂庭處四，忽爲虎所傷", 4)[0] == "纔到腰狂庭處，忽爲虎所傷"
    text, expected, flags = strip_markers("纔到腰狂庭處四，忽爲虎所傷", 2)
    assert (text, expected, flags) == ("纔到腰狂庭處四，忽爲虎所傷", 2, ["marker_suspect"])


def test_real_numerals_stay():
    for s in ("經已十年，剪除", "止取錢一陌，許以木瓜散", "年六十，", "已經一載。"):
        assert strip_markers(s, 1) == (s, 1, [])


def test_paragraph_end_gets_full_stop():
    lines = [body("耕種", True), body("立業"), body("却說大同有一姓朱，", True)]
    post_page(lines)
    assert lines[1]["text"] == "立業。" and lines[1]["flags"] == ["punct_added"]
    assert lines[2]["text"].endswith("，")          # the page may stop in the middle of a paragraph


def test_colon_read_as_a_dot_at_a_paragraph_end():
    lines = [body("又曰·", True), body("前三峰，後三峰，", True)]
    post_page(lines)
    assert lines[0]["text"] == "又曰：" and lines[0]["flags"] == ["punct_fixed"]


def test_last_paragraph_closed_only_when_next_page_starts_one():
    lines = [body("指之", True)]
    post_page(lines)
    assert lines[0]["text"] == "指之"
    post_page(lines, next_starts_para=True)
    assert lines[0]["text"] == "指之。"


def test_balance_and_flag():
    assert balance("曰：「此爾先人。」") == []
    assert balance("耶？瀲答曰：「此藥") == ["「 not closed"]
    lines = [body("待耶？」答曰：", True), body("次段。", True)]
    post_page(lines)
    assert "quote_unbalanced" in lines[0]["flags"] and lines[1]["flags"] == []


def test_sentences_keep_closing_quote():
    assert sentences("曰：「此爾先人亡身處也。」男子見其封墳，不敢擅移。因傳") == \
        ["曰：「此爾先人亡身處也。」", "男子見其封墳，不敢擅移。", "因傳"]


def test_pages_8_9_match_reference_after_post():
    from eval_zh import run_post, score_page, total

    ref = {p: read_page(ROOT / f"eval/ref/ref_han{p}.txt") for p in (8, 9)}
    hyp = {p: read_page(ROOT / f"tests/data/tool_han{p}.txt") for p in (8, 9)}
    before = total([score_page(page_text(ref[p]), page_text(hyp[p])) for p in (8, 9)])
    run_post(hyp)
    after = total([score_page(page_text(ref[p]), page_text(hyp[p])) for p in (8, 9)])
    assert sum(before["fp"].values()) + sum(before["fn"].values()) > 0
    assert sum(after["fp"].values()) + sum(after["fn"].values()) == 0
    assert after["sent_hit"] == after["sent_ref"] and after["sent_extra"] == 0
    assert after["markers_left"] == 0 and after["unbalanced"] == 0 and after["moved"] == after["missing"] == 0
