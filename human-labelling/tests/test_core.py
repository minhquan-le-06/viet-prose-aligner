import json
from pathlib import Path

import pytest

from human_labelling.core import Engine, SecData, UserError, constrain, realign

ZH = [f"zh1.1-{k:04d}" for k in range(1, 4)]
VI = [f"vi1.1-{k:04d}" for k in range(1, 3)]
# two competing paths: A = (1-1)(2-1), B = (2-1)(1-1)
POT = {(0, 0, 1, 1): 2.0, (1, 1, 2, 1): 2.0, (0, 0, 2, 1): 1.5, (2, 1, 1, 1): 1.5}


def units():
    u = {z: {"id": z, "text": f"字{k}", "src": [[8, k, 0, 2]], "para": 0} for k, z in enumerate(ZH)}
    u.update({v: {"id": v, "text": f"câu {k}", "src": [[7, k, 0, 2]], "para": 0} for k, v in enumerate(VI)})
    return u


def base_rows():
    return [{"sec": "1.1", "zh": ZH[:1], "vi": VI[:1], "posterior": 0.8},
            {"sec": "1.1", "zh": ZH[1:], "vi": VI[1:], "posterior": 0.8}]


def make(tmp_path, reviewer="t"):
    sd = SecData("1.1", ZH, VI, lambda: POT)
    return Engine("toy", {"1.1": sd}, units(), base_rows(), tmp_path / "rev", reviewer)


def test_realign_without_links_matches_base_and_posterior_is_split():
    path, post = realign(3, 2, POT)
    assert path == [(0, 0, 1, 1), (1, 1, 2, 1)]
    assert 0.5 < post[path[0]] < 1.0  # B competes


def test_accept_is_a_hard_link_that_fixes_the_neighbour(tmp_path):
    e = make(tmp_path)
    assert e.beads("1.1")[1]["posterior"] == 0.8
    e.apply("1.1", "accept", 1)
    bs = e.beads("1.1")
    assert [b["type"] for b in bs] == ["1-1", "2-1"]
    assert bs[0]["posterior"] == pytest.approx(1.0) and bs[1]["locked"] and bs[1]["status"] == "done"


def test_shift_boundary_realigns_to_other_path(tmp_path):
    e = make(tmp_path)
    r = e.apply("1.1", "shift", 0, side="zh", d=1)
    bs = e.beads("1.1")
    assert [(b["a"], b["b"]) for b in bs] == [(2, 1), (1, 1)] and all(b["locked"] for b in bs)
    assert r["focus"] == 0
    assert bs[0]["zh"] == ZH[:2] and bs[1]["zh"] == ZH[2:]


def test_forced_bead_may_have_non_lattice_shape():
    P, links = constrain(POT, [(0, 0, 3, 2)])
    path, post = realign(3, 2, POT, [(0, 0, 3, 2)])
    assert path == [(0, 0, 3, 2)] and post[(0, 0, 3, 2)] == pytest.approx(1.0)


def test_merge_split_tag_undo(tmp_path):
    e = make(tmp_path)
    e.apply("1.1", "merge", 0)
    assert [b["type"] for b in e.beads("1.1")] == ["3-2"]
    e.apply("1.1", "split", 0, s=1, t=1)
    assert [b["type"] for b in e.beads("1.1")] == ["1-1", "2-1"]
    e.apply("1.1", "tag", 1, tag="OMISSION")
    assert e.beads("1.1")[1]["tag"] == "OMISSION"
    e.apply("1.1", "undo")
    e.apply("1.1", "undo")
    e.apply("1.1", "undo")
    bs = e.beads("1.1")
    assert not any(b["locked"] for b in bs) and [b["type"] for b in bs] == ["1-1", "2-1"]
    with pytest.raises(UserError):
        e.apply("1.1", "undo")


def test_bad_edit_leaves_state_unchanged(tmp_path):
    e = make(tmp_path)
    with pytest.raises(UserError):
        e.apply("1.1", "shift", 0, side="zh", d=3)  # next bead would get -1 zh units
    assert not e.state["1.1"]["locks"] and not e.state["1.1"]["log"]
    assert [b["type"] for b in e.beads("1.1")] == ["1-1", "2-1"]
    with pytest.raises(UserError):
        e.apply("1.1", "tag", 0, tag="BOGUS")


def test_persistence_roundtrip(tmp_path):
    e = make(tmp_path, reviewer="alice")
    e.apply("1.1", "shift", 0, side="zh", d=1)
    data = json.loads((tmp_path / "rev" / "1.1.json").read_text(encoding="utf-8"))
    assert data["reviewer"] == "alice" and data["updated"] and len(data["locks"]) == 2
    assert data["locks"][0]["zh"] == ZH[:2] and data["log"][0]["op"] == "shift"
    assert [b["zh"] for b in data["beads"]] == [ZH[:2], ZH[2:]]
    e2 = make(tmp_path)  # fresh process
    assert [b["type"] for b in e2.beads("1.1")] == ["2-1", "1-1"] and e2.state["1.1"]["log"]
    e2.apply("1.1", "undo")
    assert [b["type"] for b in make(tmp_path).beads("1.1")] == ["1-1", "2-1"]


def test_fully_locked_section_needs_no_scorer(tmp_path):
    e = make(tmp_path)
    e.apply("1.1", "shift", 0, side="zh", d=1)
    sd = SecData("1.1", ZH, VI, None)
    e2 = Engine("toy", {"1.1": sd}, units(), base_rows(), tmp_path / "rev", "t")
    assert [b["type"] for b in e2.beads("1.1")] == ["2-1", "1-1"]


def test_gold_export_only_reviewed_sections(tmp_path):
    e = make(tmp_path)
    gold = tmp_path / "rev" / "gold.jsonl"
    assert e.export_gold().read_text() == ""
    e.apply("1.1", "tag", 0, tag="MISSING")
    e.set_reviewed("1.1", True)
    rows = [json.loads(l) for l in gold.read_text(encoding="utf-8").splitlines()]
    assert [r["type"] for r in rows] == ["1-1", "2-1"]
    assert sum(len(r["zh"]) for r in rows) == 3 and sum(len(r["vi"]) for r in rows) == 2
    assert rows[0]["tag"] == "MISSING" and rows[1]["zh_text"] == "字1字2" and rows[1]["vi_text"] == "câu 1"
    e.apply("1.1", "merge", 0)  # editing a reviewed section un-reviews it
    assert not e.state["1.1"]["reviewed"]
    e.export_gold()
    assert gold.read_text() == ""


def test_queue_orders_by_posterior_and_shrinks(tmp_path):
    e = make(tmp_path)
    q = e.queue()
    assert len(q) == 1 and q[0]["n"] == 2 and q[0]["min_post"] == 0.8
    e.apply("1.1", "accept", 0)  # the link at (1,1) leaves one path, so the next bead fixes itself
    assert e.queue() == []


# ---------------------------------------------------------------- typing box / overlay

ZH3 = [f"zh1.1-{k:04d}" for k in range(1, 4)]
VI3 = [f"vi1.1-{k:04d}" for k in range(1, 4)]
POT3 = {(0, 0, 1, 1): 2.0, (1, 1, 1, 1): 2.0, (2, 2, 1, 1): 2.0}


def make3(tmp_path, vi_first="a b, c d", mt=None):
    u = {z: {"id": z, "side": "zh", "text": f"字{k}。", "src": [[8, k, 0, 2]], "para": 0} for k, z in enumerate(ZH3)}
    texts = [vi_first, "e f.", "g h."]
    u.update({v: {"id": v, "side": "vi", "text": texts[k], "src": [[7, k, 0, 2]], "para": 0, "sent": k}
              for k, v in enumerate(VI3)})
    rows = [{"sec": "1.1", "zh": [ZH3[k]], "vi": [VI3[k]], "posterior": 0.8} for k in range(3)]
    sd = SecData("1.1", ZH3, VI3, lambda: POT3)
    mt = mt if mt is not None else {z: f"mt {k}" for k, z in enumerate(ZH3)}
    return Engine("toy", {"1.1": sd}, u, rows, tmp_path / "rev", "t", None, mt), u


def test_viet_edit_is_overlay_and_keeps_mt_valid(tmp_path):
    e, units = make3(tmp_path)
    e.apply("1.1", "edit", 1, vi="e f g.")
    bs = e.beads("1.1")
    assert bs[1]["locked"] and bs[1]["edited"] and not bs[1]["mt_stale"]
    assert bs[1]["local"]["mt"] is True and bs[1]["local"]["chrf"] is not None  # MT still used for a Viet edit
    assert units[VI3[1]]["text"] == "e f."  # 02_units record untouched
    data = json.loads((tmp_path / "rev" / "1.1.json").read_text(encoding="utf-8"))
    assert data["edits"] == {VI3[1]: "e f g."} and data["splits"] == []
    e2, _ = make3(tmp_path)  # restart
    assert e2.text("1.1", VI3[1]) == "e f g." and e2.beads("1.1")[1]["edited"]
    e2.set_reviewed("1.1", True)
    rows = [json.loads(l) for l in (tmp_path / "rev" / "gold.jsonl").read_text(encoding="utf-8").splitlines()]
    assert rows[1]["vi_text"] == "e f g." and rows[1]["edited"]
    e2.apply("1.1", "undo")  # undoes "reviewed"
    e2.apply("1.1", "undo")  # undoes the edit
    assert e2.text("1.1", VI3[1]) == "e f." and not e2.state["1.1"]["edits"]


def test_han_edit_marks_mt_stale(tmp_path):
    e, _ = make3(tmp_path)
    e.apply("1.1", "edit", 0, zh="字9。")
    b = e.beads("1.1")[0]
    assert b["edited"] and b["mt_stale"] and b["local"]["mt"] is False and b["local"]["chrf"] is None
    p = e.section_payload("1.1")
    assert p["zh"][0]["mt_stale"] and p["zh"][0]["text"] == "字9。" and not p["zh"][1]["mt_stale"]
    e.apply("1.1", "undo")
    assert not e.beads("1.1")[0]["mt_stale"]
    e.apply("1.1", "edit", 0, zh="字0。")  # typing the original text back is not an edit
    assert not e.beads("1.1")[0]["mt_stale"] or e.state["1.1"]["edits"] == {}


def test_moving_text_across_rows_splits_an_atom(tmp_path):
    e, units = make3(tmp_path)
    e.apply("1.1", "edit", 0, vi="a b,")  # tail of row 0 moves to the next row
    bs = e.beads("1.1")
    assert [b["type"] for b in bs] == ["1-1", "1-2", "1-1"]
    assert bs[0]["vi"] == [VI3[0] + "a"] and bs[1]["vi"] == [VI3[0] + "b", VI3[1]]
    assert e.text("1.1", VI3[0] + "a") == "a b," and e.text("1.1", VI3[0] + "b") == "c d"
    assert e.state["1.1"]["splits"] == [{"id": VI3[0], "parts": [VI3[0] + "a", VI3[0] + "b"]}]
    assert bs[2]["posterior"] == pytest.approx(1.0) and not bs[2]["locked"]  # pot remapped across the split
    # a later boundary move still works on the new atoms, and gold reads the overlay
    e.apply("1.1", "shift", 0, side="vi", d=1)
    assert [b["type"] for b in e.beads("1.1")] == ["1-2", "1-1", "1-1"]
    e2, _ = make3(tmp_path)
    assert [b["type"] for b in e2.beads("1.1")] == ["1-2", "1-1", "1-1"]
    e2.set_reviewed("1.1", True)
    rows = [json.loads(l) for l in (tmp_path / "rev" / "gold.jsonl").read_text(encoding="utf-8").splitlines()]
    assert rows[0]["vi_text"] == "a b, c d" and rows[0]["vi"] == [VI3[0] + "a", VI3[0] + "b"]
    for _ in range(4):  # reviewed, shift, edit
        try:
            e2.apply("1.1", "undo")
        except UserError:
            break
    assert not e2.state["1.1"]["splits"] and not e2.state["1.1"]["locks"]
    assert [b["type"] for b in e2.beads("1.1")] == ["1-1", "1-1", "1-1"]


def test_pulling_text_from_next_row(tmp_path):
    e, _ = make3(tmp_path, vi_first="a b.")
    e.apply("1.1", "edit", 0, vi="a b. e")  # row 0 takes the start of the next atom "e f."
    bs = e.beads("1.1")
    assert bs[0]["vi"] == [VI3[0], VI3[1] + "a"] and bs[1]["vi"] == [VI3[1] + "b"]
    assert e.text("1.1", VI3[1] + "a") == "e" and e.text("1.1", VI3[1] + "b") == "f."


def test_shift_by_sentence_uses_sent(tmp_path):
    vi = [f"vi1.1-{k:04d}" for k in range(1, 5)]
    u = {z: {"id": z, "side": "zh", "text": "字", "src": []} for z in ZH[:2]}
    u.update({v: {"id": v, "side": "vi", "text": "x", "src": [], "sent": s} for v, s in zip(vi, (0, 0, 1, 1))})
    rows = [{"sec": "1.1", "zh": [ZH[0]], "vi": vi[:2], "posterior": 0.9},
            {"sec": "1.1", "zh": [ZH[1]], "vi": vi[2:], "posterior": 0.9}]
    e = Engine("toy", {"1.1": SecData("1.1", ZH[:2], vi, lambda: {})}, u, rows, tmp_path / "r", "t")
    e.apply("1.1", "shift", 0, side="vi", d=-1, unit="sent")  # both clauses of sentence 0 move
    assert [b["type"] for b in e.beads("1.1")] == ["1-0", "1-4"]
    e.apply("1.1", "undo")
    e.apply("1.1", "shift", 0, side="vi", d=1, unit="sent")
    assert [b["type"] for b in e.beads("1.1")] == ["1-4", "1-0"]
