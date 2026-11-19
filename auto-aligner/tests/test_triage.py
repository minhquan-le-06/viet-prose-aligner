import pytest

from auto_aligner.align import band_beads
from auto_aligner.triage import find_regions, parse_groups, parse_judge, regroup, status


def row(sec, p, zh=1, vi=1):
    return {"sec": sec, "posterior": p, "zh": ["z"] * zh, "vi": ["v"] * vi}


# ---- judge parsing

def test_parse_judge_variants():
    assert parse_judge('{"label": "ok", "reason": "khớp"}') == {"label": "ok", "reason": "khớp"}
    assert parse_judge('```json\n{"label": "omission", "reason": "thiếu"}\n```')["label"] == "OMISSION"
    assert parse_judge('<think>hmm</think>{"label":"ADDITION","reason":"x"}')["label"] == "ADDITION"
    assert parse_judge("không biết")["label"] == "unparsed"
    assert parse_judge('{"label": "maybe"}')["label"] == "unparsed"


# ---- grouping parsing

def test_parse_groups_valid_and_fills_gaps():
    s = '{"groups": [{"h": [1], "v": [1, 2], "label": "ok"}, {"h": [3], "v": [4], "label": "ok"}]}'
    g = parse_groups(s, 3, 4)
    assert [(h, v) for h, v, _, _ in g] == [([0], [0, 1]), ([1], []), ([], [2]), ([2], [3])]
    assert g[1][2] == "OMISSION" and g[2][2] == "ADDITION"


def test_parse_groups_single_sided_and_trailing():
    g = parse_groups('{"groups": [{"h": [1], "v": [1], "label": "ok"}, {"h": [], "v": [2], "label": "ADDITION"}]}', 2, 3)
    assert [(h, v) for h, v, _, _ in g] == [([0], [0]), ([], [1]), ([1], []), ([], [2])]


@pytest.mark.parametrize("s", [
    "nope",
    '{"groups": [{"h": [1], "v": [2]}, {"h": [2], "v": [1]}]}',      # crossing
    '{"groups": [{"h": [1, 3], "v": [1]}]}',                          # non-contiguous
    '{"groups": [{"h": [1], "v": [1]}, {"h": [1], "v": [2]}]}',      # reused unit
    '{"groups": [{"h": [5], "v": [1]}]}',                             # out of range
    '{"groups": [{"h": ["a"], "v": [1]}]}',                           # not an int
])
def test_parse_groups_rejects(s):
    assert parse_groups(s, 3, 3) is None


# ---- status rule

def test_status_rule():
    t = 0.9
    assert status(True, 0.99, "ok", True, True, 0.99, t) == "human"        # null beads always human
    assert status(False, 0.95, "ok", False, True, None, t) == "auto"
    assert status(False, 0.95, "OMISSION", False, True, None, t) == "human"  # judge vetoes
    assert status(False, 0.5, "ok", False, True, None, t) == "human"
    assert status(False, 0.5, "ok", True, True, 0.2, t) == "llm"           # LLM agrees with MAP
    assert status(False, 0.3, "ok", True, False, 0.95, t) == "llm"         # scorer agrees with LLM locally
    assert status(False, 0.3, "ok", True, False, 0.5, t) == "human"
    assert status(False, 0.3, "ADDITION", True, True, 0.99, t) == "human"
    assert status(False, 0.3, "ok", False, False, 0.99, t) == "human"      # region not parsed


# ---- regions

def test_find_regions_extends_and_merges():
    rows = [row("1", .99), row("1", .5), row("1", .99), row("1", .4), row("1", .99), row("1", .99), row("2", .3)]
    # cores {1}, {3} extended by one bead -> [0,3) and [2,5) overlap -> merged; section 2 alone at the start
    assert find_regions(rows, 0.9) == [(0, 5), (6, 7)]
    rows = [row("1", .99), row("1", .99, zh=0), row("1", .99)]
    assert find_regions(rows, 0.9) == [(0, 3)]  # null beads are uncertain whatever their posterior


def test_find_regions_stops_at_section_boundary():
    rows = [row("1", .99), row("1", .5), row("2", .99)]
    assert find_regions(rows, 0.9) == [(0, 2)]


# ---- regroup on a box lattice

def test_regroup_follows_llm_and_splits_unrepresentable_groups():
    n = m = 6
    pot = {bd: (4.0 if bd[2:] == (1, 1) and bd[0] == bd[1] else -2.0) for bd in band_beads(n, m, 10)}
    # box = (1,1)-(5,6): 4 zh, 5 vi. LLM: H1-V1, H2-V2V3, H3H4 with V4V5 (2-2)
    groups = [([0], [0], "ok", ""), ([1], [1, 2], "ok", ""), ([2, 3], [3, 4], "ok", "")]
    out = regroup(pot, (1, 1, 5, 6), groups)
    assert [b["bead"] for b in out] == [(1, 1, 1, 1), (2, 2, 1, 2), (3, 4, 2, 2)]
    assert [b["group"] for b in out] == [0, 1, 2]
    assert all(0 <= b["p_llm"] <= 1 and 0 <= b["posterior"] <= 1 for b in out)
    # a 1-4 group is not a bead type: it is split by the constrained path, still inside its group
    out = regroup(pot, (1, 1, 3, 6), [([0], [0, 1, 2, 3], "ok", ""), ([1], [4], "ok", "")])
    assert [b["group"] for b in out][-1] == 1 and sum(b["bead"][3] for b in out if b["group"] == 0) == 4


def test_parse_groups_repair():
    # V2 reused by the 2nd group: dropped from it; crossing group dropped; out-of-range index ignored
    s = ('{"groups": [{"h": [1], "v": [1, 2], "label": "ok"}, {"h": [2], "v": [2, 3], "label": "ok"},'
         ' {"h": [4], "v": [9], "label": "ok"}, {"h": [3], "v": [1], "label": "ok"}]}')
    assert parse_groups(s, 4, 3) is None
    info = {}
    g = parse_groups(s, 4, 3, repair=True, info=info)
    assert [(h, v) for h, v, _, _ in g] == [([0], [0, 1]), ([1], [2]), ([2], []), ([3], [])]
    assert info["dropped"] == 1  # the crossing H3-V1 group
    assert parse_groups("no json", 2, 2, repair=True) is None


def test_parse_groups_repair_drops_noncontiguous_after_dedupe():
    s = '{"groups": [{"h": [2], "v": [2]}, {"h": [1, 2, 3], "v": [3]}]}'
    g = parse_groups(s, 3, 3, repair=True)
    # 2nd group loses H2 -> {H1, H3} not contiguous -> dropped; H1 cannot go before H2 anyway
    assert [(h, v) for h, v, _, _ in g] == [([0], []), ([], [0]), ([1], [1]), ([2], []), ([], [2])]


# ---- region answers in the "ends" format (clause each Hán sentence ends on)

def test_parse_ends_basic_merge_omission_and_trailing():
    from auto_aligner.triage import parse_ends, parse_region
    g = parse_ends('{"ends": [2, 3, 3, 4], "labels": ["ok", "ok", "ok", "OMISSION"]}', 4, 5)
    # H3 has an empty range with label ok -> merged into H2's group; V5 left over -> ADDITION
    assert [(h, v) for h, v, _, _ in g] == [([0], [0, 1]), ([1, 2], [2]), ([3], [3]), ([], [4])]
    assert [lab for _, _, lab, _ in g] == ["ok", "ok", "OMISSION", "ADDITION"]
    g = parse_ends('{"ends": [0, 2], "labels": ["ok", "ok"]}', 2, 2)
    assert [(h, v, lab) for h, v, lab, _ in g] == [([0], [], "OMISSION"), ([1], [0, 1], "ok")]
    assert parse_region('{"ends": [1, 2], "labels": ["ok", "ok"]}', 2, 2) == parse_ends(
        '{"ends": [1, 2], "labels": ["ok", "ok"]}', 2, 2)
    assert parse_region('{"groups": [{"h": [1], "v": [1], "label": "ok"}]}', 1, 1) == [([0], [0], "ok", "")]


@pytest.mark.parametrize("s", ['{"ends": [2, 1]}', '{"ends": [1]}', '{"ends": [1, 9]}', '{"ends": ["x", 2]}', "no"])
def test_parse_ends_strict_rejects(s):
    from auto_aligner.triage import parse_ends
    assert parse_ends(s, 2, 3) is None


def test_parse_ends_repair():
    from auto_aligner.triage import parse_ends
    info = {}
    g = parse_ends('{"ends": [2, 1, 9], "labels": ["ok", "ok", "ok"]}', 3, 3, repair=True, info=info)
    assert info["dropped"] == 2  # 1 raised to 2, 9 clamped to 3
    assert [(h, v) for h, v, _, _ in g] == [([0, 1], [0, 1]), ([2], [2])]
    g = parse_ends('{"ends": [1], "labels": ["ok"]}', 2, 2, repair=True)  # padded with the last value
    assert [(h, v) for h, v, _, _ in g] == [([0], [0]), ([1], []), ([], [1])]  # no label for H2 -> 1-0
