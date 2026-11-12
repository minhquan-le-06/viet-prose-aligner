import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ocr_zh.cli import edit_notes, flag_type  # noqa: E402
from ocr_zh.variants import apply_glossary, fold, fold_text, load_glossary  # noqa: E402
from ocr_zh.vote_zh import merge_page  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def test_variant_glyphs_share_a_key():
    for a, b in ("爲為", "說説", "吳吴", "呂吕", "卻却", "眞真"):
        assert fold(a) == fold(b)
    assert fold("昌") != fold("呂") and fold_text("爲人説") == fold_text("為人說")


def test_glossary_file():
    table = load_glossary(ROOT / "glossary/hoan_chau_ky.tsv")
    assert table["瀕"] == table["瀦"] == "灝" and "灝" not in table


def test_glossary_replaces_and_takes_over_the_vote():
    lines = [{"text": "男子瀦見其封墳，", "kind": "body", "flags": []}, {"text": "不敢擅移。", "kind": "body", "flags": []}]
    merge_page(lines, {"hpage": "男子瀕見其封墳，不敢擅移。", "qwen": "男子瀕見其封墳，不敢擅移。"})
    assert lines[0]["text"] == "男子瀕見其封墳，" and lines[0]["flags"] == ["char_voted"]
    assert apply_glossary(lines, {"瀕": "灝", "瀦": "灝"}) == 1
    assert lines[0]["text"] == "男子灝見其封墳，" and lines[0]["flags"] == ["char_glossary"]
    assert lines[0]["edits"] == [{"pos": 2, "kind": "glossary", "a": "瀕", "text": "灝", "votes": {}}]
    assert lines[1]["flags"] == []


def test_review_type_and_notes():
    assert flag_type(["punct_voted"]) == "punct" and flag_type(["char_voted"]) == "char"
    assert flag_type(["char_disagree", "marker_removed"]) == "both"
    edits = [{"pos": 7, "kind": "voted", "a": "昌", "text": "呂", "votes": {}},
             {"pos": 9, "kind": "disagree", "a": "稟", "text": "稟", "votes": {"hpage": "稾", "qwen": "墓"}},
             {"pos": 3, "kind": "inserted", "a": "", "text": "木瓜", "votes": {}},
             {"pos": 0, "kind": "extra", "a": "曾", "text": "曾", "votes": {}}]
    assert edit_notes(edits) == "昌→呂@7 稟?稾/墓@9 +木瓜@3 !曾@0"
