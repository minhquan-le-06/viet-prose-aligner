import json

import numpy as np
from PIL import Image

from ocr_zh import readers
from ocr_zh.readers import _drift, majority_glyphs, merge_row, page_image, read_backwards, row_chars, row_texts
from ocr_zh.rows import split_rows, verse_length

GOOD = "行庚四七妙齡男"


def _page(header=(("title", 3),), verses=8, per_row=7, w=1500):
    """A drawn poem region: header rows of other widths, then verse rows on a character grid."""
    g = np.full((200 + 200 * (len(header) + verses), w), 255, dtype=np.uint8)
    y = 60
    for _, n in header:
        for k in range(n):
            g[y:y + 110, 500 + k * 130:610 + k * 130] = 0
        y += 190
    for _ in range(verses):
        for k in range(per_row):
            g[y:y + 110, 100 + k * 180:210 + k * 180] = 0
        y += 190
    return g


def _save(tmp_path, g):
    (tmp_path / "pages").mkdir(exist_ok=True)
    Image.fromarray(g).save(page_image(tmp_path, 1))


def _alt(tmp_path, reader, rows, verse, length=7):
    f = readers.alt_file(tmp_path, reader, 1)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps({"layout": "rows", "size": [10, 10], "verse_length": length, "verse": verse,
                             "max_chars": [12] * len(rows), "rows": rows}), encoding="utf-8")


def test_split_finds_title_and_verse_for_any_number_of_rows():
    for verses in (2, 3, 8, 10):
        g = _page(verses=verses)
        rows, why = split_rows(g)
        assert why == "ok" and [r.verse for r in rows] == [False] + [True] * verses
        assert verse_length(g, rows) == 7
    g = _page(header=(), verses=4, per_row=5)
    rows, _ = split_rows(g)
    assert all(r.verse for r in rows) and verse_length(g, rows) == 5


def test_row_chars_keeps_only_han():
    assert row_chars("# **行庚四七**，妙齡男。\n") == GOOD


def test_drift_uses_the_measured_length():
    assert _drift(GOOD, 7) is None
    assert _drift("男齡妙", 7) == "length 3 of 7"
    assert _drift("", 7) == "empty"
    assert _drift("男" * 30, None, 9) == "length 30 over 9"


def test_drifted_row_is_read_again_in_the_same_run(tmp_path):
    _save(tmp_path, _page())
    n = {"first": 0}

    def first(crop):
        if crop.width < 1000:      # the left part of a row, read alone for the direction
            return GOOD[:4]
        n["first"] += 1
        return "男齡妙" if n["first"] == 3 else GOOD if n["first"] > 1 else "題目"

    d = row_texts(tmp_path, 1, first, (lambda c: "還是錯", lambda c: GOOD))
    assert d["rows"] == ["題目"] + [GOOD] * 8 and d["retried"] == [2] and d["left_bad"] == []


def test_gate_drops_wrong_length_turns_back_reversed_and_drops_odd_one_out():
    p, ok, flags = merge_row({"qwen": "男堪義", "hpage": GOOD, "cols": GOOD}, 7, 12)
    assert p == "hpage" and set(ok) == {"hpage", "cols"} and flags == ["row_drift:qwen:length 3 of 7"]
    # hpage and cols are one model: they agree on a wrong direction and must not outvote qwen
    p, ok, flags = merge_row({"qwen": GOOD, "hpage": GOOD[::-1], "cols": GOOD[::-1]}, 7, 12)
    assert set(ok.values()) == {GOOD} and flags == ["row_direction:hpage", "row_direction:cols"]
    p, ok, flags = merge_row({"qwen": GOOD, "hpage": "天地玄黃宇宙洪", "cols": GOOD}, 7, 12)
    assert ok[p] == GOOD and "hpage" not in ok
    p, ok, flags = merge_row({"qwen": "天地玄黃宇宙洪", "hpage": GOOD, "cols": GOOD}, 7, 12)
    assert "row_disagree" in flags


def test_left_part_of_the_row_tells_the_direction(tmp_path):
    assert read_backwards(GOOD, GOOD[:4], 4 / 7) is False
    assert read_backwards(GOOD[::-1], GOOD[:4], 4 / 7) is True
    assert read_backwards(GOOD[::-1], GOOD[:4][::-1], 4 / 7) is True      # the part itself may come reversed
    assert read_backwards(GOOD, "天地", 4 / 7) is None
    _save(tmp_path, _page(header=()))
    d = row_texts(tmp_path, 1, lambda c: GOOD[:4][::-1] if c.width < 1000 else GOOD[::-1])
    assert d["rows"] == [GOOD] * 8 and d["turned"] == list(range(8))


def test_majority_glyph():
    assert majority_glyphs({"qwen": "开門", "hpage": "開門", "cols": "開門"}, "qwen") == "開門"
    assert majority_glyphs({"qwen": "詩書", "hpage": "诗书", "cols": "诗書"}, "hpage") == "詩書"
    assert majority_glyphs({"qwen": "為時", "hpage": "爲時", "cols": "爲时"}, "qwen") == "爲時"


def test_no_row_is_lost_and_two_readers_overrule_the_primary(tmp_path):
    verse = [False, True, True, True]
    _alt(tmp_path, "qwen", ["題目", GOOD, "", "行庚"], verse)
    _alt(tmp_path, "hpage", ["題目", "行庚四七妙齢男".replace("妙", "好"), "", "行"], verse)
    _alt(tmp_path, "cols", ["題目", GOOD, "", ""], verse)
    lines, st = readers.merge_rows_page(tmp_path, 1)
    assert [ln["kind"] for ln in lines] == ["title_zh"] + ["poem_zh"] * 3
    assert lines[1]["text"] == GOOD
    assert lines[2]["text"] == "□" * 7 and "row_unread" in lines[2]["flags"]
    assert lines[3]["text"] == "行庚" and "row_all_drift" in lines[3]["flags"]
    assert st["row_drift"] == 2


def test_block_readings_of_older_runs_are_read_again(tmp_path):
    (tmp_path / "tbung_regions.json").write_text("{}", encoding="utf-8")
    f = readers.alt_file(tmp_path, "qwen", 1)
    f.parent.mkdir(parents=True)
    f.write_text('{"text": "x"}', encoding="utf-8")
    assert not readers._read_before(tmp_path, "qwen", 1)
    _alt(tmp_path, "qwen", [GOOD], [True])
    assert readers._read_before(tmp_path, "qwen", 1)
