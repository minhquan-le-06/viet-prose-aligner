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
    assert bs[0]["posterior"] == 0.8 and bs[1]["locked"] and bs[1]["status"] == "done"  # compatible beads keep 05_align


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
    e.save()
    data = json.loads((tmp_path / "rev" / "1.1.json").read_text(encoding="utf-8"))
    assert data["reviewer"] == "alice" and data["updated"] and len(data["locks"]) == 2
    assert data["locks"][0]["zh"] == ZH[:2] and data["log"][0]["op"] == "shift"
    assert [b["zh"] for b in data["beads"]] == [ZH[:2], ZH[2:]]
    e2 = make(tmp_path)  # fresh process
    assert [b["type"] for b in e2.beads("1.1")] == ["2-1", "1-1"] and e2.state["1.1"]["log"]
    e2.apply("1.1", "undo")
    e2.save()
    assert [b["type"] for b in make(tmp_path).beads("1.1")] == ["1-1", "2-1"]


def test_fully_locked_section_needs_no_scorer(tmp_path):
    e = make(tmp_path)
    e.apply("1.1", "shift", 0, side="zh", d=1)
    sd = SecData("1.1", ZH, VI, None)
    e.save()
    e2 = Engine("toy", {"1.1": sd}, units(), base_rows(), tmp_path / "rev", "t")
    assert [b["type"] for b in e2.beads("1.1")] == ["2-1", "1-1"]


def test_gold_export_only_reviewed_sections(tmp_path):
    e = make(tmp_path)
    gold = tmp_path / "rev" / "gold.jsonl"
    assert e.export_gold().read_text() == ""
    e.apply("1.1", "tag", 0, tag="MISSING")
    e.set_reviewed("1.1", True)
    e.save()
    rows = [json.loads(l) for l in gold.read_text(encoding="utf-8").splitlines()]
    assert [r["type"] for r in rows] == ["1-1", "2-1"]
    assert sum(len(r["zh"]) for r in rows) == 3 and sum(len(r["vi"]) for r in rows) == 2
    assert rows[0]["tag"] == "MISSING" and rows[1]["zh_text"] == "字1字2" and rows[1]["vi_text"] == "câu 1"
    e.apply("1.1", "merge", 0)  # editing a reviewed section un-reviews it
    assert not e.state["1.1"]["reviewed"]
    e.save()
    assert gold.read_text() == ""


def test_queue_orders_by_posterior_and_shrinks(tmp_path):
    e = make(tmp_path)
    q = e.queue()
    assert len(q) == 1 and q[0]["n"] == 2 and q[0]["min_post"] == 0.8
    e.apply("1.1", "accept", 0)  # the next bead is untouched by the lock: it keeps its 05_align posterior
    assert len(e.queue()) == 1 and e.queue()[0]["start"] == 1
    e.apply("1.1", "accept", 1)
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
    e.save()
    data = json.loads((tmp_path / "rev" / "1.1.json").read_text(encoding="utf-8"))
    assert data["edits"] == {VI3[1]: "e f g."} and data["splits"] == []
    e.save()
    e2, _ = make3(tmp_path)  # restart
    assert e2.text("1.1", VI3[1]) == "e f g." and e2.beads("1.1")[1]["edited"]
    e2.set_reviewed("1.1", True)
    e2.save()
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
    e.apply("1.1", "edit", 0, vi="a b,", flow=True)  # tail of row 0 moves to the next row
    bs = e.beads("1.1")
    assert [b["type"] for b in bs] == ["1-1", "1-2", "1-1"]
    assert bs[0]["vi"] == [VI3[0] + "a"] and bs[1]["vi"] == [VI3[0] + "b", VI3[1]]
    assert e.text("1.1", VI3[0] + "a") == "a b," and e.text("1.1", VI3[0] + "b") == "c d"
    assert e.state["1.1"]["splits"] == [{"id": VI3[0], "parts": [VI3[0] + "a", VI3[0] + "b"]}]
    assert bs[2]["posterior"] == pytest.approx(0.8) and not bs[2]["locked"]  # base bead kept, remapped across the split
    # a later boundary move still works on the new atoms, and gold reads the overlay
    e.apply("1.1", "shift", 0, side="vi", d=1)
    assert [b["type"] for b in e.beads("1.1")] == ["1-2", "1-1", "1-1"]
    e.save()
    e2, _ = make3(tmp_path)
    assert [b["type"] for b in e2.beads("1.1")] == ["1-2", "1-1", "1-1"]
    e2.set_reviewed("1.1", True)
    e2.save()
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
    e.apply("1.1", "edit", 0, vi="a b. e", flow=True)  # row 0 takes the start of the next atom "e f."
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


# ---------------------------------------------------------------- plain edit, junk, merge-up, resplit

def test_plain_edit_deletes_the_tail_instead_of_moving_it(tmp_path):
    e, _ = make3(tmp_path)
    e.apply("1.1", "edit", 0, vi="a b,")  # default: no flow
    bs = e.beads("1.1")
    assert [b["type"] for b in bs] == ["1-1", "1-1", "1-1"] and not e.state["1.1"]["splits"]
    assert e.text("1.1", VI3[0]) == "a b," and e.text("1.1", VI3[1]) == "e f."


def test_realign_after_edit_does_not_rescore_on_cpu(tmp_path):
    calls = []
    e, _ = make3(tmp_path)
    e.cpu = lambda *a: calls.append(a) or {"pot": {}, "model": {}}
    e.apply("1.1", "edit", 1, vi="e f g.")
    e.apply("1.1", "accept", 2)
    # only the edited row is scored, on its own atoms
    assert all(len(c[2]["zh"]) == 1 and len(c[2]["vi"]) == 1 for c in calls)


def test_junk_toggles_and_undoes(tmp_path):
    e, _ = make3(tmp_path)
    e.apply("1.1", "junk", 1)
    b = e.beads("1.1")[1]
    assert b["junk"] and b["locked"]
    e.apply("1.1", "edit", 1, vi="e f!")  # same bead: still junk
    assert e.beads("1.1")[1]["junk"]
    e.apply("1.1", "junk", 1)
    assert not e.beads("1.1")[1]["junk"]
    e.apply("1.1", "undo")
    assert e.beads("1.1")[1]["junk"]
    e.set_reviewed("1.1", True)
    e.save()
    rows = [json.loads(l) for l in (tmp_path / "rev" / "gold.jsonl").read_text(encoding="utf-8").splitlines()]
    assert [r["junk"] for r in rows] == [False, True, False]


def test_merge_up_is_merge_of_previous_row(tmp_path):
    e, _ = make3(tmp_path)
    r = e.apply("1.1", "merge", 0)
    assert [b["type"] for b in e.beads("1.1")] == ["2-2", "1-1"] and r["focus"] == 0


def test_resplit_moves_boundaries_and_splits_atoms(tmp_path):
    e, _ = make3(tmp_path)
    # rows: [a b, c d] [e f.] [g h.]  ->  [a b,] [c d e f.] [g h.]
    e.apply("1.1", "resplit", 0, k1=2, zh_lines=None, vi_lines=["a b,", "c d e f.", "g h."])
    bs = e.beads("1.1")
    assert [b["vi"] for b in bs] == [[VI3[0] + "a"], [VI3[0] + "b", VI3[1]], [VI3[2]]]
    assert all(b["locked"] for b in bs)
    assert e.text("1.1", VI3[0] + "a") == "a b," and e.text("1.1", VI3[0] + "b") == "c d"
    assert VI3[1] not in e.state["1.1"]["edits"]  # untouched atoms stay out of the overlay
    e.apply("1.1", "undo")
    assert not e.state["1.1"]["splits"] and not e.state["1.1"]["locks"]


def test_resplit_with_typed_fixes_and_empty_row(tmp_path):
    e, _ = make3(tmp_path)
    # fix a typo, move "g h." up, leave the last Han sentence without Viet (1-0 row)
    e.apply("1.1", "resplit", 0, k1=2, zh_lines=["字0。", "字1。", "字2。"],
            vi_lines=["a b, c d", "e F. g h.", ""])
    bs = e.beads("1.1")
    assert [b["type"] for b in bs] == ["1-1", "1-2", "1-0"]
    assert e.text("1.1", VI3[1]) == "e F." and e.text("1.1", VI3[2]) == "g h."
    with pytest.raises(UserError):  # a brand-new line maps to no old text
        e.apply("1.1", "resplit", 2, k1=2, zh_lines=["字2。", "字9。"], vi_lines=["", "xyz"])


def test_shift_that_empties_a_row_drops_it(tmp_path):
    e = make(tmp_path)
    e.apply("1.1", "shift", 0, side="vi", d=-1)  # row 0 -> 1-0
    e.apply("1.1", "shift", 0, side="zh", d=-1)  # its only Hán goes down: row 0 disappears
    bs = e.beads("1.1")
    assert (bs[0]["i"], bs[0]["a"], bs[0]["b"]) == (0, 3, 2) and bs[0]["locked"]


def test_pull_up_skips_rows_without_that_side(tmp_path):
    e = make(tmp_path)
    e.apply("1.1", "split", 1, s=0, t=1)  # rows: (1-1) (0-1) (2-0)
    assert [(b["a"], b["b"]) for b in e.beads("1.1")] == [(1, 1), (0, 1), (2, 0)]
    e.apply("1.1", "shift", 0, side="zh", d=1)  # next row is Việt-only: the Hán comes from the row after it
    assert [(b["i"], b["j"], b["a"], b["b"]) for b in e.beads("1.1")] == [(0, 0, 2, 1), (2, 1, 0, 1), (2, 2, 1, 0)]


def test_move_pushes_current_sentence_and_focus_follows(tmp_path):
    e = make(tmp_path)
    e.apply("1.1", "split", 1, s=0, t=1)  # (1-1) (0-1) (2-0)
    r = e.apply("1.1", "move", 2, side="zh", d=-1)  # first Hán of the last row goes up into the Việt-only row
    assert [(b["i"], b["a"], b["b"]) for b in e.beads("1.1")] == [(0, 1, 1), (1, 1, 1), (2, 1, 0)] and r["focus"] == 1
    r = e.apply("1.1", "move", 1, side="zh", d=-1)  # again: into row 0, row 1 keeps its Việt
    assert [(b["i"], b["a"], b["b"]) for b in e.beads("1.1")] == [(0, 2, 1), (2, 0, 1), (2, 1, 0)] and r["focus"] == 0
    r = e.apply("1.1", "move", 1, side="vi", d=1)  # Việt-only row empties into the last row and disappears
    assert [(b["i"], b["a"], b["b"]) for b in e.beads("1.1")] == [(0, 2, 1), (2, 1, 1)] and r["focus"] == 1
    with pytest.raises(UserError):
        e.apply("1.1", "move", 0, side="zh", d=-1)



def test_nothing_written_until_save_and_reset_restores_last_save(tmp_path):
    e = make(tmp_path)
    e.apply("1.1", "shift", 0, side="zh", d=1)
    assert not (tmp_path / "rev" / "1.1.json").exists() and e.dirty == {"1.1"}
    assert e.save() == ["1.1"] and not e.dirty
    e.apply("1.1", "merge", 0)
    assert [b["type"] for b in e.beads("1.1")] == ["3-2"]
    assert e.reset() == ["1.1"] and not e.dirty
    assert [b["type"] for b in e.beads("1.1")] == ["2-1", "1-1"]


def test_text_typed_after_the_last_atom_is_kept(tmp_path):
    e, _ = make3(tmp_path)
    e.apply("1.1", "merge", 0)
    row = e.beads("1.1")[0]
    assert len(row["vi"]) >= 2
    old = " ".join(e.text("1.1", x) for x in row["vi"])
    e.apply("1.1", "edit", 0, vi="X " + old + " Y")
    got = [e.text("1.1", x) for x in e.beads("1.1")[0]["vi"]]
    assert got[0].startswith("X ") and got[-1].endswith(" Y")


def test_typing_into_an_empty_side_adds_a_unit(tmp_path):
    e = make(tmp_path)
    e.apply("1.1", "split", 1, s=1, t=1)  # (1-1) (1-1) (1-0)
    assert [b["type"] for b in e.beads("1.1")] == ["1-1", "1-1", "1-0"]
    e.apply("1.1", "edit", 2, vi="câu mới")
    bs = e.beads("1.1")
    assert [b["type"] for b in bs] == ["1-1", "1-1", "1-1"]
    assert [e.text("1.1", x) for x in bs[1]["vi"] + bs[2]["vi"]] == ["câu 1", "câu mới"]
    e.save()
    assert [b["type"] for b in make(tmp_path).beads("1.1")] == ["1-1", "1-1", "1-1"]


def test_typing_the_neighbours_tail_into_an_empty_side_moves_it(tmp_path):
    e = make(tmp_path)
    e.apply("1.1", "split", 1, s=1, t=1)  # (1-1) (1-1) (1-0)
    e.apply("1.1", "edit", 2, vi="câu 1")  # exactly the row above's Việt: moved, not copied
    bs = e.beads("1.1")
    assert [b["type"] for b in bs] == ["1-1", "1-0", "1-1"] and bs[2]["vi"] == [VI[1]]


def test_summary_label_toggles_on_a_range_undoes_and_exports(tmp_path):
    e, _ = make3(tmp_path)
    n = len(e.beads("1.1"))
    e.apply("1.1", "summary", 0, k1=1)
    assert [b["summary"] for b in e.beads("1.1")][:2] == [True, True] and all(b["locked"] for b in e.beads("1.1")[:2])
    e.apply("1.1", "accept", 1)  # unchanged bead keeps the label
    assert e.beads("1.1")[1]["summary"]
    e.apply("1.1", "summary", 0, k1=1)  # all set -> clears
    assert not any(b["summary"] for b in e.beads("1.1"))
    e.apply("1.1", "undo")
    assert e.beads("1.1")[0]["summary"]
    e.apply("1.1", "merge", 0)  # a changed bead drops it
    assert not e.beads("1.1")[0]["summary"] and len(e.beads("1.1")) == n - 1
    e.apply("1.1", "summary", 0)
    e.set_reviewed("1.1", True)
    e.save()
    rows = [json.loads(l) for l in (tmp_path / "rev" / "gold.jsonl").read_text(encoding="utf-8").splitlines()]
    assert rows[0]["summary"] is True
    assert json.loads(e.path("1.1").read_text(encoding="utf-8"))["beads"][0]["summary"] is True


def test_loader_params_and_cache_key(tmp_path):
    from human_labelling import loader
    w = tmp_path
    assert loader.load_params(w) == {"null_pot": -5.0, "max_zh": 1}
    (w / "scorer.json").write_text(json.dumps({"null_pot": -4, "cut_relief": 2, "max_vi": 3, "other": 1}), encoding="utf-8")
    p = loader.load_params(w)
    assert p == {"null_pot": -4, "max_zh": 1, "cut_relief": 2, "max_vi": 3}

    def f(secs, null_pot=-5.0, cut_relief=1.5):
        pass
    assert loader.accepted(f, p) == {"null_pot": -4, "cut_relief": 2}  # only what the function takes
    (w / "04_signals.npz").write_bytes(b"x")
    a = loader.Fitter.__new__(loader.Fitter)
    keys = []
    for prm in (p, {**p, "merge_pen": 2}, {**p, "max_zh": 2}):
        a.sig, a.rounds, a.params = w / "04_signals.npz", 2, {**loader.load_params(w), **prm}
        keys.append(a._key())
    assert len(set(keys)) == 3


def _rows3():
    return [{"sec": "1.1", "zh": [ZH3[k]], "vi": [VI3[k]], "posterior": 0.8 + 0.01 * k, "tag": ("swap" if k == 2 else None),
             **({"swap": {"zh": [ZH3[0]], "pot": 1.0}} if k == 2 else {})} for k in range(3)]


def test_no_lock_is_05_align_and_a_lock_changes_only_its_window(tmp_path):
    n = 12
    z = [f"zh1.1-{k:04d}" for k in range(n)]
    v = [f"vi1.1-{k:04d}" for k in range(n)]
    pot = {(k, k, 1, 1): 2.0 for k in range(n)}
    pot |= {(k, k, 2, 2): 1.0 for k in range(n - 1)} | {(k, k, 1, 0): -5.0 for k in range(n)} | {(k, k, 0, 1): -5.0 for k in range(n)}
    pot |= {(k, k + 1, 1, 1): 1.5 for k in range(n - 1)}  # an attractive wrong diagonal
    rows = [{"sec": "1.1", "zh": [z[k]], "vi": [v[k]], "posterior": 0.99 - 0.001 * k} for k in range(n)]
    u = {x: {"id": x, "text": x, "src": [], "para": 0} for x in z + v}
    e = Engine("toy", {"1.1": SecData("1.1", z, v, lambda: pot)}, u, rows, tmp_path / "rev", "t")
    base = [(k, k, 1, 1) for k in range(n)]
    assert [(b["i"], b["j"], b["a"], b["b"]) for b in e.beads("1.1")] == base
    e.apply("1.1", "merge", 5)  # lock rows 5+6 as 2-2: only the window around them can change
    bs = e.beads("1.1")
    assert [(b["i"], b["j"], b["a"], b["b"]) for b in bs if b["i"] < 5 or b["i"] >= 7] == [x for x in base if x[0] < 5 or x[0] >= 7]
    assert (5, 5, 2, 2) in [(b["i"], b["j"], b["a"], b["b"]) for b in bs]
    assert [b["posterior"] for b in bs if b["i"] < 4] == [0.99 - 0.001 * k for k in range(4)]  # untouched: 05_align


def test_pipeline_kinds_survive_and_reach_rows(tmp_path):
    sd = SecData("1.1", ZH, VI, lambda: POT)
    rows = [{"sec": "1.1", "zh": ZH[:1], "vi": VI[:1], "posterior": 0.8},
            {"sec": "1.1", "zh": ZH[1:2], "vi": [], "posterior": 0.9, "tag": "swap", "swap": {"vi": [VI[1]], "pot": 3.0}},
            {"sec": "1.1", "zh": ZH[2:], "vi": VI[1:], "posterior": 0.8}]
    e = Engine("toy", {"1.1": sd}, units(), rows, tmp_path / "rev", "t")
    b = e.beads("1.1")[1]
    assert b["kind"] == "swap" and b["swap"]["vi"] == [VI[1]]


def test_local_realign_takes_in_neighbouring_null_row():
    """Lock zh0 <-> vi0..1 on a base that gave zh0 vi0..3 and left zh1 as 1-0: vi2..3 go to zh1, not 0-1."""
    from human_labelling.core import local_realign
    base = [(0, 0, 1, 4), (1, 4, 1, 0)]
    P = {(0, 0, 1, 4): 1.0, (0, 0, 1, 2): 0.5, (1, 2, 1, 2): 3.0, (1, 4, 1, 0): -5.0}
    for i in range(3):
        for j in range(5):
            if i < 2:
                P.setdefault((i, j, 1, 0), -5.0)
            if j < 4:
                P.setdefault((i, j, 0, 1), -5.0)
    path, _, _ = local_realign(base, {}, [(0, 0, 1, 2)], lambda: P)
    assert path == [(0, 0, 1, 2), (1, 2, 1, 2)]
    path, _, _ = local_realign(base, {}, [(0, 0, 1, 2)], lambda: P, fixed={(1, 4, 1, 0)})
    assert (1, 4, 1, 0) in path                                    # a swap row stays as it is


def test_crop_scale_renders_page_at_multiple_dpi(tmp_path):
    pytest.importorskip("pymupdf")
    pytest.importorskip("PIL")
    from human_labelling.server import Crops
    import pymupdf
    pdf = tmp_path / "a.pdf"
    d = pymupdf.open()
    d.new_page(width=200, height=200).insert_text((20, 50), "abc")
    d.save(pdf)
    lines = tmp_path / "l.jsonl"
    lines.write_text(json.dumps({"page": 1, "idx": 0, "box": [20, 20, 100, 100]}) + "\n", encoding="utf-8")
    c = Crops({"zh": lines}, {"zh": pdf}, {"zh": 72}, tmp_path / "cache")
    from PIL import Image
    import io
    w1 = Image.open(io.BytesIO(c.png("zh", 1, 0))).width
    w2 = Image.open(io.BytesIO(c.png("zh", 1, 0, 2))).width
    assert w2 == pytest.approx(2 * w1, abs=2) and (tmp_path / "cache" / "zh_0001_x2.png").exists()
