"""v2 grid / scorer changes: quote_agree, smooth type prior, max_vi 12, max_d_short, contextual null, shared params."""
import json
import math
from pathlib import Path

import numpy as np
import pytest

from auto_aligner import align, scorer, signals
from auto_aligner import hanviet as hv
from auto_aligner.signals import NAMES


def feats(zh_texts, vi_texts, **kw):
    zh = [{"id": f"z{k}", "text": t} for k, t in enumerate(zh_texts)]
    vi = [{"id": f"v{k}", "text": t, "sent": k} for k, t in enumerate(vi_texts)]
    ov = hv.Overlap([u["text"] for u in vi])
    return signals.section_features("t", list(range(len(zh))), list(range(len(vi))), zh, vi, {}, None, ov,
                                    width=20, max_d=99, **kw)


def col(f, name):
    return {tuple(map(int, bd)): float(x) for bd, x in zip(f["beads"], f["X"][:, NAMES.index(name)])}


def test_quote_agree_values():
    f = feats(["天地。", "山高水長。」"], ["Trời đất.", "Núi cao sông dài.”"])
    q = col(f, "quote_agree")
    assert q[(1, 1, 1, 1)] == 1.0      # 」 ⇔ ”
    assert q[(0, 0, 1, 1)] == 0.0      # neither closes
    assert q[(1, 0, 1, 1)] == -1.0     # Hán closes, Việt does not
    assert q[(0, 1, 1, 1)] == -1.0     # Việt closes, Hán does not


def test_quote_prior_is_added_only_when_weighted():
    assert "quote_agree" not in scorer.hanfirst_prior(["len", "shape"])
    assert scorer.hanfirst_prior(["len"], quote_w=2.0) == {"quote_agree": 2.0}  # text-only: valid without "shape"
    f = feats(["天地。」"], ["Trời đất.”"])
    m = scorer.Logistic(scorer.feature_cols(["len"]), prior={"quote_agree": 2.0})
    m.mu, m.sd, m.w = np.zeros(len(m.cols)), np.ones(len(m.cols)), np.zeros(len(m.cols) + 1)
    lg = dict(zip(map(tuple, f["beads"].tolist()), m.logit(f["X"])))
    assert lg[(0, 0, 1, 1)] == pytest.approx(2.0)


def test_smooth_type_prior_has_no_per_type_columns():
    onehot = [NAMES[c] for c in scorer.feature_cols(["len"])]
    smooth = [NAMES[c] for c in scorer.feature_cols(["len"], "smooth")]
    assert "t17" in onehot and "b_lin" not in onehot          # legacy default unchanged
    assert "b_lin" in smooth and "b_sq" in smooth and not any(n.startswith("t1") for n in smooth)


def test_grid_max_vi_and_defaults():
    assert (1, 8) in align.bead_types() and (1, 9) not in align.bead_types()   # v1 grid by default
    assert (1, 12) in align.bead_types(max_vi=12) and (1, 13) not in align.bead_types(max_vi=12)
    zh, vi = ["天地人和。"], ["a b c d."] * 12
    assert max(bd[3] for bd in feats(zh, vi)["beads"].tolist()) == 8
    assert max(bd[3] for bd in feats(zh, vi, max_vi=12)["beads"].tolist()) == 12


def test_max_d_short_relaxes_only_short_hans():
    zh_short, zh_long = ["天地人和。"], ["天地人和山高水長" * 10 + "。"]
    def keep(zh, reps=200, **kw):
        z = [{"id": "z", "text": zh[0]}]
        v = [{"id": "v0", "text": "x " * reps + "y.", "sent": 0}]
        f = signals.section_features("t", [0], [0], z, v, {}, None, hv.Overlap(["x"]), width=5,
                                     max_d=4, ratio=4.0, **kw)
        return len(f["beads"])
    assert keep(zh_short) == 0 and keep(zh_short, max_d_short=60) == 1
    assert keep(zh_long, reps=1000, max_d_short=60) == 0   # not short: max_d still applies


def test_span_vi_cache_and_long_span_approximation():
    rng = np.random.default_rng(0)
    E = rng.normal(size=(20, 8, 6)).astype(np.float16)
    E /= np.linalg.norm(E.astype(np.float32), axis=2, keepdims=True).astype(np.float16)
    g = np.array([0, 2, 5])
    assert np.allclose(signals.span_vi(E, g, np.array([1, 8, 3])), E[g, [0, 7, 2]].astype(np.float32))
    v = signals.span_vi(E, g, np.array([9, 12, 10]))
    assert np.allclose(np.linalg.norm(v, axis=1), 1.0, atol=1e-5)
    ref = E[0, 7].astype(np.float32) + E[8, 0].astype(np.float32)
    assert np.allclose(v[0], ref / np.linalg.norm(ref), atol=1e-5)


def test_load_saved_remaps_columns_of_older_files(tmp_path):
    secs = [feats(["天地。"], ["Trời đất."])]
    secs[0]["sec"] = "s"
    secs[0]["vsent"] = [0]
    p = tmp_path / "s.npz"
    signals.save(secs, p, params={"max_vi": 12})
    assert signals.load_params(p) == {"max_vi": 12}
    z = dict(np.load(p))
    keep = [k for k, n in enumerate(NAMES) if n not in ("quote_agree", "b_lin", "b_sq")]  # an old feature layout
    z["names"] = np.array([NAMES[k] for k in keep])
    z["0_X"] = z["0_X"][:, keep]
    z.pop("params")
    np.savez(tmp_path / "old.npz", **z)
    old = signals.load_saved(tmp_path / "old.npz")[0]
    assert old["X"].shape[1] == len(NAMES)
    assert np.array_equal(old["X"][:, NAMES.index("len_d2")], secs[0]["X"][:, NAMES.index("len_d2")])
    assert not old["X"][:, NAMES.index("b_lin")].any()
    assert signals.load_params(tmp_path / "old.npz") == {}


def test_contextual_null_deepens_only_between_good_neighbours():
    n = 5
    P = {(i, i, 1, 1): (2.0 if i != 2 else -9.0) for i in range(n)}     # row 2 has no good bead, rows 1,3 do
    nulls = [(i, i, 1, 0) for i in range(n)] + [(i, i, 0, 1) for i in range(n)]
    plain = scorer.add_nulls(dict(P), nulls, n, -5.0)
    ctx = scorer.add_nulls(dict(P), nulls, n, -5.0, (-10.0, 0.0))
    assert all(plain[bd] == -5.0 for bd in nulls)
    assert ctx[(2, 2, 1, 0)] == -10.0 and ctx[(1, 1, 1, 0)] == -5.0 and ctx[(0, 0, 1, 0)] == -5.0
    assert all(ctx[(i, i, 0, 1)] == -5.0 for i in range(n))              # 0-1 never deepened


def test_params_from_scorer_json():
    assert scorer.params_from({}) == scorer.LEGACY_PARAMS                # v1 work dirs: old behaviour
    p = scorer.params_from({"null_pot": -4.0, "max_vi": 12, "null_ctx_pot": -10.0, "null_ctx_thr": 0.5, "x": 1})
    assert p["max_vi"] == 12 and p["null_pot"] == -4.0 and "x" not in p
    assert scorer.null_ctx_of(p) == (-10.0, 0.5) and scorer.null_ctx_of(scorer.params_from({})) is None


def test_fit_align_keeps_old_signature():
    import inspect
    sig = inspect.signature(scorer.fit_align)
    assert sig.parameters["type_prior"].default == "onehot" and sig.parameters["quote_w"].default == 0.0
    assert sig.parameters["null_ctx"].default is None


V2 = Path(__file__).resolve().parents[1] / "work/hoan-chau-ky-v2"


@pytest.mark.skipif(not (V2 / "scorer.json").exists(), reason="run align on work/hoan-chau-ky-v2 first")
def test_v2_scorer_json_params_and_cpu_potentials():
    meta = json.loads((V2 / "scorer.json").read_text(encoding="utf-8"))
    for k in ("null_pot", "cut_relief", "merge_pen", "max_vi", "max_zh", "max_d"):
        assert k in meta
    from auto_aligner.cpu import cpu_potentials
    r = cpu_potentials(V2, "4.4")
    assert max(b for (_, _, _, b) in r["pot"]) <= meta["max_vi"]
    res = align.run(r["n"], r["m"], r["pot"])
    assert res["path"] and math.isfinite(res["score"])
