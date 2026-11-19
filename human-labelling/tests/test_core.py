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
