import json

import pytest

from human_labelling.migrate import group_units, migrate, migrate_section


def U(sec, zh, vi):
    u = {}
    for k, t in enumerate(zh):
        u[f"zh{sec}-{k:04d}"] = {"id": f"zh{sec}-{k:04d}", "sec": sec, "side": "zh", "text": t}
    for k, t in enumerate(vi):
        u[f"vi{sec}-{k:04d}"] = {"id": f"vi{sec}-{k:04d}", "sec": sec, "side": "vi", "text": t}
    return u


ZH = ["甲乙", "丙丁", "戊己", "庚辛"]
VI = ["giáp ất", "bính đinh", "mậu kỷ canh tân"]


def state():
    z = [f"zh1.1-{k:04d}" for k in range(4)]
    v = [f"vi1.1-{k:04d}" for k in range(3)]
    return {"book": "b", "sec": "1.1", "reviewer": "t", "updated": "x", "reviewed": False,
            "locks": [{"b": [0, 0, 1, 1], "zh": z[:1], "vi": v[:1], "tag": "OTHER", "op": "accept"},
                      {"b": [1, 1, 1, 1], "zh": z[1:2], "vi": v[1:2], "tag": None, "junk": True},
                      {"b": [2, 2, 2, 1], "zh": z[2:], "vi": v[2:], "tag": None, "summary": True}],
            "edits": {v[1]: "bính đinh!"}, "splits": [], "log": [], "beads": []}


def test_identity_keeps_everything():
    ou = U("1.1", ZH, VI)
    st, rep = migrate_section(ou, state(), ou, "1.1")
    assert [l["b"] for l in st["locks"]] == [l["b"] for l in state()["locks"]]
    assert st["locks"][1]["junk"] and st["locks"][2]["summary"] and st["locks"][0]["tag"] == "OTHER"
    assert st["edits"] == state()["edits"] and rep["locks_kept"] == 3 and rep["tiled"]
    assert len(st["beads"]) == 3


def test_new_ids_and_split_viet_unit():
    ou = U("1.1", ZH, VI)
    nu = U("1.1", ZH, ["giáp ất", "bính đinh", "mậu kỷ", "canh tân"])  # last Viet unit cut in two
    st, rep = migrate_section(ou, state(), nu, "1.1")
    assert rep["locks_kept"] == 3
    assert st["locks"][2]["b"] == [2, 2, 2, 2] and st["locks"][2]["summary"]
    assert st["locks"][1]["b"] == [1, 1, 1, 1]
    assert st["edits"] == {"vi1.1-0001": "bính đinh!"}


def test_ambiguous_lock_is_dropped_not_guessed():
    ou = U("1.1", ZH, VI)
    nu = U("1.1", ZH, ["giáp ất", "bính đinh", "mậu kỷ canh tân"])
    s = state()
    s["locks"][0]["vi"] = ["vi1.1-0000"]
    # Viet unit 3 edited, and the new run cuts it: its lock must not be carried
    s["edits"]["vi1.1-0002"] = "x"
    nu2 = U("1.1", ZH, ["giáp ất", "bính đinh", "mậu kỷ", "canh tân"])
    st, rep = migrate_section(ou, s, nu2, "1.1")
    assert rep["locks_kept"] == 2 and len(rep["dropped"]) == 1 and "vi1.1-0002" in rep["edits_lost"]
    assert not st["reviewed"]


def test_merged_old_units_need_whole_lock():
    ou = U("1.1", ZH, ["a b", "c d", "e"])
    nu = U("1.1", ZH, ["a b c d", "e"])
    z = [f"zh1.1-{k:04d}" for k in range(4)]
    s = {"book": "b", "sec": "1.1", "locks": [
        {"b": [0, 0, 2, 2], "zh": z[:2], "vi": ["vi1.1-0000", "vi1.1-0001"]},
        {"b": [2, 2, 2, 1], "zh": z[2:], "vi": ["vi1.1-0002"]}], "edits": {}, "splits": [], "reviewed": True}
    st, rep = migrate_section(ou, s, nu, "1.1")
    assert rep["locks_kept"] == 2 and st["locks"][0]["b"] == [0, 0, 2, 1] and st["reviewed"]
    s["locks"][0]["b"] = [0, 0, 2, 1]
    s["locks"][0]["vi"] = ["vi1.1-0000"]
    s["locks"][1] = {"b": [2, 2, 2, 1], "zh": z[2:], "vi": ["vi1.1-0002"]}
    st, rep = migrate_section(ou, s, nu, "1.1")
    assert rep["locks_kept"] == 1 and len(rep["dropped"]) == 1  # first lock holds half of a merged unit


def test_splits_are_carried_and_renamed():
    ou = U("1.1", ZH, VI)
    nu = U("9.9", ZH, VI)  # fresh ids
    nu = {k.replace("9.9", "1.1"): v | {"id": k.replace("9.9", "1.1")} for k, v in nu.items()}
    nu = {"n" + k: v | {"id": "n" + k, "sec": "1.1"} for k, v in nu.items()}
    s = state()
    s["splits"] = [{"id": "vi1.1-0002", "parts": ["vi1.1-0002a", "vi1.1-0002b"]}]
    s["edits"].update({"vi1.1-0002a": "mậu kỷ", "vi1.1-0002b": "canh tân"})
    s["locks"][2]["vi"] = ["vi1.1-0002a"]
    s["locks"][2]["b"] = [2, 2, 2, 1]
    st, rep = migrate_section(ou, s, nu, "1.1")
    assert rep["splits_kept"] == 1 and st["splits"][0]["parts"] == ["nvi1.1-0002a", "nvi1.1-0002b"]
    assert st["edits"]["nvi1.1-0002b"] == "canh tân"
    assert st["locks"][0]["zh"] == ["nzh1.1-0000"]


def test_group_units_resyncs_over_unmatched():
    g, lo, ln = group_units([("a", "x"), ("b", "zzz"), ("c", "y")], [("A", "x"), ("C", "y")])
    assert g == [(["a"], ["A"]), (["c"], ["C"])] and lo == ["b"] and ln == []


def test_never_overwrites(tmp_path):
    ou = U("1.1", ZH, VI)
    w = tmp_path / "w"
    w.mkdir()
    (w / "02_units.jsonl").write_text("\n".join(json.dumps(u, ensure_ascii=False) for u in ou.values()), encoding="utf-8")
    old = tmp_path / "old.json"
    old.write_text(json.dumps(state(), ensure_ascii=False), encoding="utf-8")
    out = tmp_path / "o" / "1.1.json"
    migrate(w, old, w, out)
    before = out.read_text(encoding="utf-8")
    with pytest.raises(SystemExit):
        migrate(w, old, w, out)
    with pytest.raises(SystemExit):
        migrate(w, old, w, old, force=True)  # never the old file itself
    assert out.read_text(encoding="utf-8") == before
    migrate(w, old, w, out, force=True)
