"""Blank rows and Ctrl+Enter (split at the cursor into a new row)."""
from human_labelling.core import Engine, SecData, UserError

import pytest


def make(tmp_path):
    zh = [("zh1", "甲乙"), ("zh2", "丙丁"), ("zh3", "戊己")]
    vi = [("vi1", "Một hai."), ("vi2", "Ba bốn."), ("vi3", "Năm sáu.")]
    units = {i: {"id": i, "text": t, "sec": "1.1", "side": i[:2]} for i, t in zh + vi}
    base = [{"sec": "1.1", "zh": [z], "vi": [v], "posterior": 0.99} for (z, _), (v, _) in zip(zh, vi)]
    pot = {(i, j, a, b): 0.0 for i in range(4) for j in range(4) for a, b in ((1, 1), (1, 0), (0, 1), (2, 1), (1, 2))
           if i + a <= 3 and j + b <= 3}
    secs = {"1.1": SecData("1.1", [i for i, _ in zh], [i for i, _ in vi], lambda: pot)}
    return Engine("t", secs, units, base, tmp_path, "t")


def rows(e):
    return [("".join(e.text("1.1", x) for x in b["zh"]), " ".join(e.text("1.1", x) for x in b["vi"]))
            for b in e.beads("1.1")]


START = [("甲乙", "Một hai."), ("丙丁", "Ba bốn."), ("戊己", "Năm sáu.")]


def test_blank_row_added_removed_saved(tmp_path):
    e = make(tmp_path)
    assert e.apply("1.1", "newrow", 0)["focus"] == 1
    assert rows(e) == [START[0], ("", ""), *START[1:]]
    with pytest.raises(UserError):
        e.apply("1.1", "newrow", 1)
    with pytest.raises(UserError):
        e.apply("1.1", "accept", 1)
    e.save()
    assert rows(make(tmp_path)) == rows(e)  # survives a restart
    assert all(b["zh"] or b["vi"] for b in __import__("json").loads((tmp_path / "1.1.json").read_text("utf-8"))["beads"])
    e.apply("1.1", "merge", 0)  # Backspace on the blank row
    assert rows(e) == START
    e.apply("1.1", "undo")
    assert len(rows(e)) == 4


def test_blank_row_at_end_and_filled_by_move(tmp_path):
    e = make(tmp_path)
    e.apply("1.1", "newrow", 2)
    assert rows(e) == [*START, ("", "")]
    e.apply("1.1", "undo")
    e.apply("1.1", "newrow", 0)
    e.apply("1.1", "move", 0, side="zh", d=1)  # push the Han clause into the blank row
    assert rows(e) == [("", "Một hai."), ("甲乙", ""), *START[1:]]


def test_split_at_cursor_makes_a_row(tmp_path):
    e = make(tmp_path)
    e.apply("1.1", "newrow", 1, side="vi", zh="丙丁", vi="Ba bốn.", pos=3)
    assert rows(e) == [START[0], ("丙丁", "Ba"), ("", "bốn."), START[2]]
    e.apply("1.1", "newrow", 0, side="zh", zh="甲乙", vi="Một hai.", pos=1)
    assert rows(e)[:3] == [("甲", "Một hai."), ("乙", ""), ("丙丁", "Ba")]


def test_split_at_cursor_ends(tmp_path):
    e = make(tmp_path)
    e.apply("1.1", "newrow", 0, side="vi", zh="甲乙", vi="Một hai.", pos=8)  # cursor at the end: empty row below
    assert rows(e) == [START[0], ("", ""), *START[1:]]
    e.apply("1.1", "reviewed", 0)
    assert rows(e) == START


def test_blank_survives_split_elsewhere(tmp_path):
    e = make(tmp_path)
    e.apply("1.1", "newrow", 1)
    e.apply("1.1", "newrow", 0, side="zh", zh="甲乙", vi="Một hai.", pos=1)
    assert rows(e) == [("甲", "Một hai."), ("乙", ""), START[1], ("", ""), START[2]]
    e.apply("1.1", "edit", 3, zh="", vi="chen")  # typing into the blank row
    assert ("", "chen") in rows(e) and ("", "") not in rows(e)
