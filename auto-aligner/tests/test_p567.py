"""Proposals 5 (swap / extra Việt), 6 (conjunction split, flag) and 7 (LLM window re-alignment)."""
import json

import numpy as np

from auto_aligner import llmfix, segment, signals, swap


# ---------------------------------------------------------------- proposal 5

def _lattice(swapped: bool = True):
    """5 Hán × 5 Việt. Truth: zh0..3 <-> vi1..4, zh4 <-> vi0 (the Việt moved zh4's sentence to the front)."""
    n = m = 5
    P = {}
    for i in range(n):
        for j in range(m):
            P[(i, j, 1, 1)] = -3.0
    for i in range(4):
        P[(i, i + 1, 1, 1)] = 3.0
    P[(4, 0, 1, 1)] = 5.0 if swapped else -3.0
    for i in range(n + 1):
        for j in range(m + 1):
            if i < n:
                P[(i, j, 1, 0)] = -5.0
            if j < m:
                P[(i, j, 0, 1)] = -5.0
    return n, m, P


def test_swap_found_and_taken_out_of_dp():
    n, m, P = _lattice()
    res, sw = swap.run(n, m, P, thr=2.0, k=3, pen=3.0)
    assert set(sw) == {4} and sw[4][:4] == (4, 0, 1, 1)
    path = res["path"]
    assert (0, 0, 0, 1) in path and (4, 5, 1, 0) in path          # vi0 -> 0-1 row, zh4 -> 1-0 row
    assert [bd for bd in path if bd[2] and bd[3]] == [(i, i + 1, 1, 1) for i in range(4)]


def test_no_swap_when_not_better_than_monotone():
    n, m, P = _lattice()
    assert swap.run(n, m, P, pen=50.0)[1] == {}                    # penalty larger than the gain
    n, m, P = _lattice(swapped=False)
    assert swap.run(n, m, P)[1] == {}                              # no far mutual-best bead
    assert swap.run(n, m, _lattice()[2], k=6)[1] == {}             # not far enough off the path


def test_swap_params_off_by_default():
    assert swap.params_of({"swap_thr": None}) is None
    kw = swap.params_of({"swap_thr": 2, "swap_k": 4})
    assert kw["thr"] == 2.0 and kw["k"] == 4 and kw["pen"] == 3.0


def test_annotate_and_extra_labels():
    zids = [f"z{k}" for k in range(5)]
    vids = [f"v{k}" for k in range(5)]
    rows = [{"sec": "1", "zh": [], "vi": ["v0"]}] + [{"sec": "1", "zh": [f"z{k}"], "vi": [f"v{k + 1}"]} for k in range(4)]
    rows.append({"sec": "1", "zh": ["z4"], "vi": []})
    swap.annotate(rows, "1", {4: (4, 0, 1, 1, 5.0)}, zids, vids)
    assert rows[0]["tag"] == "swap" and rows[0]["swap"]["zh"] == ["z4"]
    assert rows[-1]["tag"] == "swap" and rows[-1]["swap"]["vi"] == ["v0"]
    assert rows[0]["swap_to"] == ["z4"] and rows[-1]["swap_to"] == ["v0"]
    rows2 = [{"sec": "1", "zh": ["z0"], "vi": ["v0"]}, {"sec": "1", "zh": [], "vi": ["v1"]},
             {"sec": "1", "zh": ["z1"], "vi": ["v2"]}, {"sec": "1", "zh": [], "vi": ["v3"]}]
    assert swap.label_extra(rows2, [("1", "z0", "z1", "p1 idx2")]) == 1
    assert rows2[1]["tag"] == "vi_extra" and "tag" not in rows2[3]


def test_jiaokanji_ranges():
    lines = [{"page": 13, "idx": 2, "reason": "jiaokanji",
              "text": "「驩州阮景族鼻祖諱景吕……又令以黑豆牛膝煎湯」，以上文字(VHv.4199)叙事詳盡，但底本簡約"},
             {"page": 13, "idx": 4, "reason": "jiaokanji", "text": "「一榻竹案」，「案」字原本作「安」，據文意改。"}]
    zh = [{"id": "a", "sec": "1", "text": "天地生我祖享。"}, {"id": "b", "sec": "1", "text": "驩州阮景族鼻祖諱景吕，本貫。"},
          {"id": "c", "sec": "1", "text": "某某。"}, {"id": "d", "sec": "1", "text": "又令以黑豆牛膝煎湯，飲之。"}]
    assert swap.jiaokanji_ranges(lines, zh) == [("1", "b", "d", "p13 idx2")]


# ---------------------------------------------------------------- proposal 6

def _vi_lines(text):
    return [{"side": "vi", "page": 1, "idx": 0, "role": "body", "reason": None, "sec": "1.1", "para": 1,
             "alone": None, "text": text}]


def test_conj_split_off_by_default_and_on_with_flag():
    t = "Hai thầy trò rẽ xuống ven sông đi một hồi thì tới chân Ngọc Sơn."
    assert segment.CONJ_SPLIT is False
    assert [u["text"] for u in segment.units(_vi_lines(t), "vi")] == [t]
    on = segment.units(_vi_lines(t), "vi", conj=True)
    assert [u["text"] for u in on] == ["Hai thầy trò rẽ xuống ven sông đi một hồi", "thì tới chân Ngọc Sơn."]
    assert all(u["conj"] for u in on) and on[0]["sent"] == on[1]["sent"]
    short = "Ăn xong thì đi ngủ."  # too short: no cut
    assert len(segment.units(_vi_lines(short), "vi", conj=True)) == 1


def test_span_vi_uses_cache_width():
    rng = np.random.default_rng(0)
    e12 = rng.normal(size=(20, 12, 4)).astype(np.float32)
    g, b = np.array([0, 3]), np.array([10, 12])
    assert np.allclose(signals.span_vi(e12, g, b), e12[g, b - 1])   # exact with a SPAN_VI = 12 cache
    e8 = e12[:, :8]
    out = signals.span_vi(e8, g, b)                                 # v1 cache: approximated
    assert out.shape == (2, 4) and np.allclose(np.linalg.norm(out, axis=1), 1, atol=1e-5)


# ---------------------------------------------------------------- proposal 7

def _row(sec, zh, vi, p=0.99, **kw):
    return {"sec": sec, "zh": zh, "vi": vi, "type": f"{len(zh)}-{len(vi)}", "posterior": p,
            "features": kw.pop("features", {}), **kw}


def test_windows_seeds_and_swap_boundary():
    rows = [_row("1", ["z0"], ["v0"]), _row("1", ["z1"], ["v1", "v2"], 0.5), _row("1", ["z2"], ["v3"]),
            _row("1", ["z3"], [], tag="swap"), _row("1", ["z4"], ["v4"], 0.4), _row("1", ["z5"], ["v5"]),
            _row("2", ["y0"], ["w0"], features={"quote_agree": -1.0}), _row("2", ["y1"], ["w1"])]
    w = llmfix.windows(rows, tau=0.8, max_vi=12, pad=1)
    spans = [(x["sec"], x["start"], x["end"]) for x in w]
    assert spans == [("1", 0, 3), ("1", 4, 6), ("2", 6, 8)]       # the swap row (3) stays out
    assert w[2]["why"] == ["quote"]
    rows2 = [_row("1", ["z0"], ["v0"]), _row("1", ["z1"], []), _row("1", [], ["v1"]), _row("1", ["z2"], ["v2"])]
    assert llmfix.seeds(rows2) == {1: ["nulls"], 2: ["nulls"]}


def test_parse_strict_and_repair():
    g = llmfix.parse('{"rows": [{"v": [2, 3], "label": "ok"}, {"v": [], "label": "OMISSION"}, {"v": [5, 5]}]}', 3, 6)
    assert g == [([], [0], "ADDITION", "vế Việt không thuộc câu Hán nào"), ([0], [1, 2], "ok", ""),
                 ([1], [], "OMISSION", ""), ([], [3], "ADDITION", "vế Việt không thuộc câu Hán nào"),
                 ([2], [4], "unparsed", ""), ([], [5], "ADDITION", "vế Việt không thuộc câu Hán nào")]
    assert all(len(h) <= 1 for h, *_ in g)                        # 1 Hán sentence per row
    bad = '<think>x</think>{"rows": [[1, 4], [3, 9]]}'
    assert llmfix.parse(bad, 2, 6) is None
    info = {}
    r = llmfix.parse(bad, 2, 6, repair=True, info=info)
    assert info["fixed"] == 2 and [(h, v) for h, v, *_ in r] == [([0], [0, 1, 2, 3]), ([1], [4, 5])]
    assert llmfix.parse("no json", 2, 6, repair=True) is None


def test_messages_shape():
    m = llmfix.messages(["甲。", "乙。"], ["a", "b"], ["một,", "hai."])
    assert m[0]["role"] == "system" and "MỘT câu Hán" in m[0]["content"]
    assert "[1] một, [2] hai." in m[1]["content"] and "H2: 乙。" in m[1]["content"]
    json.dumps(m, ensure_ascii=False)


# ---------------------------------------------------------------- r3: long-bead pruning, null_cut

def test_max_d_long_keeps_expanded_bead():
    import numpy as np
    from auto_aligner import signals
    cz = np.array([0, 30.0])                       # one Hán sentence of 30 chars
    cv = np.concatenate([[0], np.cumsum([25.0] * 10)])  # ten Việt clauses, 250 letters: d ≈ 5.4 at c = 4
    beads, _ = signals.candidate_beads(1, 10, 20, cz, cv, 4.0, max_d=4, max_vi=12)
    assert (0, 0, 1, 10) not in beads
    beads, _ = signals.candidate_beads(1, 10, 20, cz, cv, 4.0, max_d=4, max_vi=12, max_d_long=6, long_vi=8)
    assert (0, 0, 1, 10) in beads and (0, 0, 1, 7) in beads


def test_null_cut_only_for_mid_sentence_clauses():
    from auto_aligner import scorer
    P = {(0, j, 0, 1): -2.0 for j in range(4)}
    scorer.add_null_cut(P, [0, 0, 1, 2], 0.5)      # clauses 0-1 share a sentence; 2 and 3 stand alone
    assert P[(0, 0, 0, 1)] == -2.5 and P[(0, 1, 0, 1)] == -2.5 and P[(0, 2, 0, 1)] == -2.0 == P[(0, 3, 0, 1)]
