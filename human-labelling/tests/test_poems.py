import json

import pytest

from human_labelling.core import UserError
from human_labelling.poems import PoemEngine


def unit(side, k, text, lane=None, **kw):
    u = {"id": f"{side}T1-{k:04d}", "side": side, "sec": "T1", "text": text, "sent": k - 1, "src": [[1, k, 0, 1]],
         "code": "T1", "kind_ocr": "body"}
    if lane:
        u["lane"], u["lane_auto"] = lane, ""
    return {**u, **kw}


Z1, Z2 = "zhT1-0001", "zhT1-0002"
A, B, C, D = (f"viT1-000{k}" for k in range(1, 5))


@pytest.fixture
def dirs(tmp_path):
    work = tmp_path / "work"
    work.mkdir()
    units = [unit("zh", 1, "甲"), unit("zh", 2, "乙"), unit("vi", 1, "TỰA", "khac"), unit("vi", 2, "một", "pa"),
             unit("vi", 3, "hai,Ba", "dn"), unit("vi", 4, "bốn", "dn")]
    rows = [{"zh": [Z1], "pa": [B], "dn": [C, D], "dt": [], "score": 1, "posterior": 1, "dan": True},
            {"zh": [Z2], "pa": [], "dn": [], "dt": [], "score": 0, "posterior": 0}]
    for name, data in (("02_units.jsonl", units), ("06_poem_rows.jsonl", [
            {"sec": "T1", "src_items": ["T1"], "rows": rows, "other": [A], "flags": ["dn_khoi"]}])):
        (work / name).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in data), encoding="utf-8")
    return work, tmp_path / "review"


def engine(dirs):
    return PoemEngine("b", *dirs, "me")


def cells(eng, lane):
    p = eng.section_payload("T1")
    return [[p["lines"][x]["text"] for x in r[lane]] for r in p["rows"]]


def all_vi(eng):
    p = eng.section_payload("T1")
    return sorted(p["other"] + [x for r in p["rows"] for k in ("pa", "dn", "dt") for x in r[k]])


def test_move_row_takes_the_rest_of_the_cell(dirs):
    eng = engine(dirs)
    eng.apply("T1", "move_row", id=D, dir=1)
    assert cells(eng, "dn") == [["hai,Ba"], ["bốn"]]
    eng.apply("T1", "move_row", id=D, dir=-1)
    assert cells(eng, "dn") == [["hai,Ba", "bốn"], []]
    eng.apply("T1", "move_row", id=C, dir=1)
    assert cells(eng, "dn") == [[], ["hai,Ba", "bốn"]]
    with pytest.raises(UserError):
        eng.apply("T1", "move_row", id=C, dir=1)


def test_lane_moves_keep_every_line(dirs):
    eng = engine(dirs)
    eng.apply("T1", "move_lane", id=C, lane="dt")
    eng.apply("T1", "move_lane", id=B, lane="khac")
    assert cells(eng, "dt") == [["hai,Ba"], []]
    assert eng.state["T1"]["other"] == [A, B]  # reading order
    eng.apply("T1", "move_lane", id=B, lane="pa", row=1)
    assert cells(eng, "pa") == [[], ["một"]]
    assert all_vi(eng) == [A, B, C, D]
    with pytest.raises(UserError):
        eng.apply("T1", "move_lane", id=Z1, lane="pa")


def test_split_join_edit_undo(dirs):
    eng = engine(dirs)
    new = eng.apply("T1", "split", id=C, texts=["hai,", "Ba"])["focus_id"]
    assert cells(eng, "dn") == [["hai,"], ["Ba", "bốn"], []]  # the tail opens a new row
    assert not eng.state["T1"]["edits"] and cells(eng, "zh") == [["甲"], [""], ["乙"]]  # all columns move
    joined = eng.apply("T1", "join", id=new)["focus_id"]
    assert cells(eng, "dn")[1] == ["Ba bốn"]
    eng.apply("T1", "edit", id=joined, text="ba bốn")
    assert eng.section_payload("T1")["lines"][joined]["edited"]
    for _ in range(3):
        eng.apply("T1", "undo")
    assert cells(eng, "dn") == [["hai,Ba", "bốn"], []] and not eng.state["T1"]["made"]
    with pytest.raises(UserError):
        eng.apply("T1", "undo")


def test_save_gold_reload_and_reviewed_reset_on_change(dirs):
    eng = engine(dirs)
    eng.apply("T1", "edit", id=B, text="một sửa")
    eng.apply("T1", "flag", k=1, flag="MISSING", note="mất câu")
    eng.set_reviewed("T1", True)
    assert not (dirs[1] / "T1.json").exists()  # nothing is written before save
    assert eng.save() == ["T1"]
    gold = [json.loads(x) for x in (dirs[1] / "gold.jsonl").read_text(encoding="utf-8").splitlines()]
    assert (gold[0]["pa_text"], gold[0]["edited"], gold[1]["flag"]) == ("một sửa", True, "MISSING")
    assert [g["dan"] for g in gold] == [True, False]  # preface rows (bài dẫn) keep their mark
    again = engine(dirs)
    assert again.state["T1"]["reviewed"] and cells(again, "pa") == [["một sửa"], []]
    again.apply("T1", "move_lane", id=C, lane="dt")
    assert not again.state["T1"]["reviewed"]
    again.reset()
    assert again.state["T1"]["reviewed"]


def test_review_of_another_prep_is_refused(dirs):
    eng = engine(dirs)
    eng.apply("T1", "edit", id=B, text="x")
    eng.save()
    units = dirs[0] / "02_units.jsonl"
    units.write_text(units.read_text(encoding="utf-8").replace('"một"', '"khác"'), encoding="utf-8")
    with pytest.raises(UserError):
        engine(dirs)


def test_reading_hints_mark_same_and_shifted_words():
    from human_labelling.poem_hints import row_hints

    text = {"z1": "山高。", "z2": "水深", "a": "Sơn cao,", "b": "Thuỷ", "d": "Non sơn thuỷ"}
    rows = [{"zh": ["z1"], "pa": ["a"], "dn": ["d"], "dt": []},
            {"zh": ["z2"], "pa": ["b"], "dn": [], "dt": []}]
    h = row_hints(rows, text.get, set())
    assert h[0]["zh"]["z1"] == [["山", "sơn", "hit"], ["高", "cao", "hit"], ["。", "", ""]]
    assert [c[2] for c in h[1]["zh"]["z2"]] == ["hit", "miss"]
    assert h[0]["pa"] == {} and h[0]["dn"]["d"] == [[4, 7, "same"], [8, 12, "near"]]
    text["a"] = "Sơn thấp"  # hints follow an edit
    h = row_hints(rows, text.get, set())
    assert [c[2] for c in h[0]["zh"]["z1"]][:2] == ["hit", "miss"] and h[0]["pa"]["a"] == [[4, 8, "miss"]]


def test_section_payload_carries_hints(dirs):
    assert len(engine(dirs).section_payload("T1")["hints"]) == 2


def test_split_and_add_row_push_every_column(dirs):
    eng = engine(dirs)
    eng.apply("T1", "move_row", id=D, dir=1)
    eng.apply("T1", "split", id=C, texts=["hai, x", "Ba"])  # text retyped before the cut is kept
    assert cells(eng, "dn") == [["hai, x"], ["Ba"], ["bốn"]]
    assert len(eng.state["T1"]["edits"]) == 2 and cells(eng, "zh") == [["甲"], [""], ["乙"]]
    eng.apply("T1", "undo")
    assert cells(eng, "dn") == [["hai,Ba"], ["bốn"]]
    blank = eng.apply("T1", "add_row", k=0)["focus_id"]
    assert cells(eng, "dn") == [["hai,Ba"], [""], ["bốn"]]
    assert cells(eng, "zh") == [["甲"], [""], ["乙"]] and eng.state["T1"]["rows"][1]["pa"] == [blank]
    eng.apply("T1", "edit", id=blank, text="mới")
    eng.apply("T1", "move_row", id=D, dir=-1)  # a real line moved into a blank cell replaces the blank
    assert cells(eng, "dn") == [["hai,Ba"], ["bốn"], []]
    eng.set_reviewed("T1", True)
    eng.save()
    assert cells(engine(dirs), "pa") == [["một"], ["mới"], []]
