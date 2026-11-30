"""Self-supervised logistic bead scorer + section alignment with posteriors.

Round 0: a hand-weighted score over the features gives a MAP path per section.
Positives = MAP beads that the signals agree on: the bead is the best vi start for its (zh start, type)
under every available similarity (emb, MT cos, chrF, Hán-Việt), or it shares a Việt entity / number with
the Hán side and has no entity mismatch. Negatives = the same beads shifted by ±1/±2 Việt clauses, plus
one clause too many / too few at either end (a "cut short / overrun" bead), plus ±1 Hán sentence.
Rounds 1..R: fit logistic regression, realign, reselect positives from the new MAP path (posterior ≥ 0.9
and agreed by the signals), refit. The potential of a bead in the lattice is the scorer's logit; null
beads (0-1, 1-0) get a constant potential `null_pot`.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from . import align
from .signals import GROUPS, NAMES, TYPES

SIMS = {"emb": "emb", "mtemb": "mt", "chrf": "chrf", "hv": "hv"}  # group -> similarity used for agreement
FULL = ["len", "emb", "mtemb", "chrf", "hv", "shape"]
NOEMB = ["len", "chrf", "hv", "shape"]     # CPU only: edited Việt text (MT still valid)
NOMT = ["len", "hv", "shape"]              # CPU only, MT stale: edited Hán text


MERGE_PEN, CUT_RELIEF = 3.0, 1.5
# scorer.json keys shared by align (CLI), the review UI and cpu.cpu_potentials; a key that is absent means the v1 value
LEGACY_PARAMS = {"null_pot": -5.0, "merge_pen": MERGE_PEN, "cut_relief": CUT_RELIEF, "quote_w": 0.0,
                 "type_prior": "onehot", "null_ctx_pot": None, "null_ctx_thr": 0.0,
                 "max_vi": 8, "max_zh": 1, "max_d": 4.0, "max_d_short": None, "short_zh": 20,
                 # proposal 5 (swap.py): off when swap_thr is None; extra_pot = 0-1 potential inside a 校勘記
                 # "the Việt edition is longer" range (None = null_pot)
                 "swap_thr": None, "swap_k": 3, "swap_near": 4, "swap_near_thr": 0.5, "swap_pen": 3.0,
                 "swap_rounds": 2, "extra_pot": None, "null_cut": None}


def params_from(meta: dict | None) -> dict:
    """Full parameter dict from a scorer.json `meta` (missing keys -> v1 values)."""
    out = dict(LEGACY_PARAMS)
    out.update({k: v for k, v in (meta or {}).items() if k in LEGACY_PARAMS and v is not None or k == "null_ctx_pot"})
    return out


def null_ctx_of(p: dict) -> tuple | None:
    return None if p.get("null_ctx_pot") is None else (float(p["null_ctx_pot"]), float(p.get("null_ctx_thr") or 0.0))


def hanfirst_prior(groups, merge_pen: float = MERGE_PEN, cut_relief: float = CUT_RELIEF,
                   quote_w: float = 0.0) -> dict:
    """Fixed (not learnt) offsets added to the logit: the Guideline's Hán-first preference.

    Self-supervision cannot learn these two costs: positives come from the model's own MAP path, which
    rarely cuts mid-sentence, so the learnt `cut_mid` weight overstates the cost of a cut and the HMM merges
    Hán sentences instead. `merge_pen` is subtracted per extra Hán sentence (a_gt1) and `cut_relief` added
    back per Việt span end inside a sentence (cut_mid)."""
    out = {"a_gt1": -merge_pen, "cut_mid": cut_relief} if "shape" in groups else {}
    if quote_w:  # text-only feature, valid for every scorer (full / noemb / nomt)
        out["quote_agree"] = quote_w
    return out


class Logistic:
    def __init__(self, cols: list[int], l2: float = 1.0, prior: dict | None = None):
        self.cols, self.l2, self.prior = cols, l2, dict(prior or {})

    def fit(self, X, y, iters: int = 30):
        Z = X[:, self.cols].astype(np.float64)
        self.mu, self.sd = Z.mean(0), Z.std(0) + 1e-6
        Z = np.hstack([(Z - self.mu) / self.sd, np.ones((len(Z), 1))])
        sw = np.where(y == 1, 0.5 / max(y.mean(), 1e-9), 0.5 / max(1 - y.mean(), 1e-9))  # balanced
        w = np.zeros(Z.shape[1])
        reg = np.full(Z.shape[1], self.l2)
        reg[-1] = 0
        for _ in range(iters):
            p = 1 / (1 + np.exp(-(Z @ w)))
            g = Z.T @ (sw * (p - y)) + reg * w
            H = (Z * (sw * p * (1 - p))[:, None]).T @ Z + np.diag(reg)
            step = np.linalg.solve(H, g)
            w -= step
            if np.abs(step).max() < 1e-6:
                break
        self.w = w
        return self

    def logit(self, X):
        """Learnt logit + the fixed prior (potential used by the HMM)."""
        Z = (X[:, self.cols].astype(np.float64) - self.mu) / self.sd
        out = Z @ self.w[:-1] + self.w[-1]
        for f, wt in self.prior.items():
            out = out + wt * X[:, NAMES.index(f)]
        return out

    def to_dict(self) -> dict:
        return {"cols": [NAMES[c] for c in self.cols], "l2": self.l2, "mu": self.mu.tolist(),
                "sd": self.sd.tolist(), "w": self.w.tolist(), "prior": self.prior}

    @classmethod
    def from_dict(cls, d: dict) -> "Logistic":
        m = cls([NAMES.index(n) for n in d["cols"]], d["l2"], d.get("prior"))
        m.mu, m.sd, m.w = np.array(d["mu"]), np.array(d["sd"]), np.array(d["w"])
        return m


def save_models(path: Path, models: dict, null_pot: float, **meta) -> None:
    path.write_text(json.dumps({"null_pot": null_pot, **meta,
                                "models": {k: m.to_dict() for k, m in models.items()}}, indent=1), encoding="utf-8")


def load_models(path: Path) -> tuple[dict, dict]:
    d = json.loads(path.read_text(encoding="utf-8"))
    return {k: Logistic.from_dict(v) for k, v in d.pop("models").items()}, d


def feature_cols(groups: list[str], type_prior: str = "onehot") -> list[int]:
    """type_prior "onehot": one weight per bead type (legacy; rare types get inflated weights, e.g. 1-7 = -8 sd);
    "smooth": no per-type weight, only smooth terms in b (b, b²)."""
    if type_prior == "onehot":
        types = [f"t{a}{b}" for a, b in TYPES]
    elif type_prior == "grouped":  # one weight per common type (b <= 4), smooth in b for the long tail (Kiến Văn Lục)
        types = [f"t{a}{b}" for a, b in TYPES if b <= 4] + ["b_lin", "b_sq"]
    else:
        types = ["b_lin", "b_sq"]
    return [NAMES.index(f) for f in [f for g in groups for f in GROUPS[g]] + types]


def heuristic(X: np.ndarray, groups: list[str]) -> np.ndarray:
    c = {n: k for k, n in enumerate(NAMES)}
    s = -0.5 * X[:, c["len_d2"]]
    if "emb" in groups:
        s = s + 25 * X[:, c["emb_m"]]
    if "mtemb" in groups or "mt" in groups:
        s = s + 25 * X[:, c["mt_m"]]
    if "chrf" in groups or "mt" in groups:
        s = s + 10 * X[:, c["chrf_m"]]
    if "shape" in groups:
        s = s - 0.7 * X[:, c["cut_mid"]] - 1.0 * X[:, c["a_gt1"]]
    if "hv" in groups:
        s = s + 8 * X[:, c["hv_m"]] + 1.5 * X[:, c["ent_hit"]] - 1.0 * X[:, c["ent_miss"]] \
            + 1.0 * X[:, c["num_hit"]] - 0.5 * X[:, c["num_miss"]]
    return s + 1.0


def add_nulls(P: dict, nulls, n: int, null_pot: float, null_ctx: tuple | None = None) -> dict:
    """Add the null beads (0-1, 1-0) to the potentials P in place; returns P.

    `null_ctx` = (pot, thr): a Hán sentence whose two neighbours both have a bead with potential >= thr gets
    the deeper 1-0 potential `pot` (it is most likely mismatched, not left out); the first/last sentence and
    0-1 beads keep `null_pot`."""
    deep = set()
    if null_ctx is not None and n > 2:
        ctx_pot, thr = null_ctx
        best = np.full(n, -np.inf)
        for (i, j, a, b), v in P.items():
            if a == 1 and b >= 1 and v > best[i]:
                best[i] = v
        good = best >= thr
        deep = {i for i in range(1, n - 1) if good[i - 1] and good[i + 1]}
    for bd in nulls:
        bd = tuple(map(int, bd))
        P[bd] = null_ctx[0] if (bd[2:] == (1, 0) and bd[0] in deep) else null_pot
    return P


def add_extra(P: dict, rng, extra_pot: float) -> dict:
    """0-1 beads at Hán grid points rng[0]..rng[1] (a 校勘記 range: the Việt edition is longer) get `extra_pot`."""
    lo, hi = rng
    for bd in P:
        if bd[2] == 0 and lo <= bd[0] <= hi:
            P[bd] = extra_pot
    return P


def add_null_cut(P: dict, vsent, null_cut: float) -> dict:
    """A 0-1 bead whose clause shares a sentence with the clause before / after it pays `null_cut` per such
    end: leaving a piece of a Việt sentence unaligned is a cut like `cut_mid`, but null beads have no
    features, so without this the DP sheds mid-sentence clauses as 0-1 (cheap inside a 校勘記 range)."""
    if vsent is None or not null_cut:
        return P
    m = len(vsent)
    for (i, j, a, b) in list(P):
        if a == 0 and b == 1:
            mid = (j > 0 and vsent[j - 1] == vsent[j]) + (j + 1 < m and vsent[j + 1] == vsent[j])
            if mid:
                P[(i, j, a, b)] -= null_cut * mid
    return P


def section_P(s, pot, null_pot: float, null_ctx: tuple | None = None, extra: dict | None = None,
              null_cut: float | None = None) -> dict:
    """Potential dict of one section: scorer logits + null beads (+ the extra-Việt 0-1 potential,
    + the mid-sentence cost of 0-1 beads)."""
    P = {tuple(map(int, bd)): float(v) for bd, v in zip(s["beads"], pot)}
    add_nulls(P, s["nulls"], s["n"], null_pot, null_ctx)
    if extra and s["sec"] in extra:
        for rng, ep in extra[s["sec"]]:
            add_extra(P, rng, ep)
    if null_cut:
        add_null_cut(P, s.get("vsent"), null_cut)
    if s.get("tail0") is not None:
        lock_tail(P, s["tail0"], s["n"], s["m"], null_pot)
    return P


def lock_tail(P: dict, i0: int, n: int, m: int, null_pot: float, reach: int = 16) -> dict:
    """Hán sentences i0..n-1 have no Việt counterpart (report.lock_tails): the path must pass through (i0, m),
    so they become consecutive 1-0 beads at the end of the section. Edits P in place."""
    keep = {bd: v for bd, v in P.items() if align.respects(bd, [(i0, m)])}
    P.clear()
    P.update(keep)
    for i in range(i0, n):
        P[(i, m, 1, 0)] = null_pot
    for j in range(max(0, m - reach), m):
        P.setdefault((i0, j, 0, 1), null_pot)
    return P


def run_sections(secs, pots, null_pot: float, links=None, null_ctx: tuple | None = None,
                 swap_kw: dict | None = None, extra: dict | None = None, null_cut: float | None = None) -> list[dict]:
    """swap_kw: swap.run keyword arguments (proposal 5; None = plain monotone DP); the result then has
    "swaps" {i: (i, j, 1, b, pot)}. extra: {sec: [((i_lo, i_hi), pot), ...]} (see add_extra)."""
    from . import swap
    out = []
    for s, pot in zip(secs, pots):
        P = section_P(s, pot, null_pot, null_ctx, extra, null_cut)
        lk = (links or {}).get(s["sec"], ())
        if swap_kw is None:
            out.append(align.run(s["n"], s["m"], P, links=lk))
        else:
            res, sw = swap.run(s["n"], s["m"], P, links=lk, **swap_kw)
            out.append({**res, "swaps": sw})
    return out


def best_in_row(s, feat: int) -> np.ndarray:
    """True where the bead has the max of feature `feat` among beads with the same (i, a, b)."""
    B, v = s["beads"], s["X"][:, feat]
    _, inv = np.unique(B[:, [0, 2, 3]], axis=0, return_inverse=True)
    inv = inv.ravel()
    mx = np.full(inv.max() + 1, -np.inf)
    np.maximum.at(mx, inv, v)
    return v >= mx[inv]


def training_set(secs, results, groups, min_post: float = 0.0):
    c = {n: k for k, n in enumerate(NAMES)}
    sims = [f for g, f in SIMS.items() if g in groups]
    Xs, ys = [], []
    for s, res in zip(secs, results):
        index = {tuple(map(int, bd)): r for r, bd in enumerate(s["beads"])}
        X = s["X"]
        agree = np.ones(len(X), bool)
        for f in sims:
            agree &= best_in_row(s, c[f])
        anchored = (X[:, c["ent_hit"]] + X[:, c["num_hit"]] >= 1) & (X[:, c["ent_miss"]] + X[:, c["num_miss"]] == 0)
        vs = s.get("vsent") or list(range(s["m"]))
        sb = [q for q in range(s["m"] + 1) if q in (0, s["m"]) or vs[q - 1] != vs[q]]  # sentence boundaries
        pos, neg = set(), set()
        for bd in res["path"]:
            r = index.get(bd)
            if r is None or res["post"].get(bd, 0) < min_post:
                continue
            if not (agree[r] or anchored[r]):
                continue
            pos.add(r)
            i, j, a, b = bd
            for dj in (-2, -1, 1, 2):
                q = index.get((i, j + dj, a, b))
                if q is not None:
                    neg.add(q)
            for bd2 in ((i, j, a, b - 1), (i, j, a, b + 1), (i, j - 1, a, b + 1), (i, j + 1, a, b - 1)):
                q = index.get(bd2)
                if q is not None:
                    neg.add(q)
            # the same errors at sentence granularity, so `cut_mid` is not a proxy for "negative"
            e = j + b
            starts = [x for x in (max((q for q in sb if q < j), default=None), min((q for q in sb if q > j), default=None))
                      if x is not None]
            ends = [x for x in (max((q for q in sb if q < e), default=None), min((q for q in sb if q > e), default=None))
                    if x is not None]
            for j2, e2 in [(x, e) for x in starts] + [(j, x) for x in ends]:
                q = index.get((i, j2, a, e2 - j2))
                if q is not None:
                    neg.add(q)
            for na in (a - 1, a + 1):
                q = index.get((i, j, na, b))
                if q is not None:
                    neg.add(q)
            if s.get("anchor") == "vi":  # the Hán side is the elastic one: shifted and mis-started Hán spans
                for di, da in ((-2, 0), (-1, 0), (1, 0), (2, 0), (-1, 1), (1, -1)):
                    q = index.get((i + di, j, a + da, b))
                    if q is not None:
                        neg.add(q)
        neg -= pos
        rows = sorted(pos) + sorted(neg)
        Xs.append(X[rows])
        ys.append(np.r_[np.ones(len(pos)), np.zeros(len(neg))])
    return np.vstack(Xs), np.concatenate(ys)


def fit_align(secs, groups=tuple(FULL), rounds: int = 2, null_pot: float = -5.0, l2: float = 1.0,
              merge_pen: float = MERGE_PEN, cut_relief: float = CUT_RELIEF, quote_w: float = 0.0,
              type_prior: str = "onehot", null_ctx: tuple | None = None, swap_kw: dict | None = None,
              extra: dict | None = None, null_cut: float | None = None):
    groups = list(groups)
    rk = {"null_ctx": null_ctx, "extra": extra, "null_cut": null_cut}  # swaps (slow: one DP per candidate) only on the final path
    results = run_sections(secs, [heuristic(s["X"], groups) for s in secs], null_pot, **rk)
    model, stats = None, []
    for r in range(rounds):
        X, y = training_set(secs, results, groups, min_post=0.0 if r == 0 else 0.9)
        model = Logistic(feature_cols(groups, type_prior), l2,
                         hanfirst_prior(groups, merge_pen, cut_relief, quote_w)).fit(X, y)
        last = r == rounds - 1
        results = run_sections(secs, [model.logit(s["X"]) for s in secs], null_pot, **rk,
                               swap_kw=swap_kw if last else None)
        stats.append({"round": r + 1, "pos": int(y.sum()), "neg": int(len(y) - y.sum())})
    return model, results, stats
