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


def hanfirst_prior(groups, merge_pen: float = MERGE_PEN, cut_relief: float = CUT_RELIEF) -> dict:
    """Fixed (not learnt) offsets added to the logit: the Guideline's Hán-first preference.

    Self-supervision cannot learn these two costs: positives come from the model's own MAP path, which
    rarely cuts mid-sentence, so the learnt `cut_mid` weight overstates the cost of a cut and the HMM merges
    Hán sentences instead. `merge_pen` is subtracted per extra Hán sentence (a_gt1) and `cut_relief` added
    back per Việt span end inside a sentence (cut_mid)."""
    return {"a_gt1": -merge_pen, "cut_mid": cut_relief} if "shape" in groups else {}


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


def feature_cols(groups: list[str]) -> list[int]:
    keep = [f for g in groups for f in GROUPS[g]] + [f"t{a}{b}" for a, b in TYPES]
    return [NAMES.index(f) for f in keep]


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


def run_sections(secs, pots, null_pot: float, links=None) -> list[dict]:
    out = []
    for s, pot in zip(secs, pots):
        P = {tuple(map(int, bd)): float(v) for bd, v in zip(s["beads"], pot)}
        for bd in s["nulls"]:
            P[tuple(map(int, bd))] = null_pot
        out.append(align.run(s["n"], s["m"], P, links=(links or {}).get(s["sec"], ())))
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
        neg -= pos
        rows = sorted(pos) + sorted(neg)
        Xs.append(X[rows])
        ys.append(np.r_[np.ones(len(pos)), np.zeros(len(neg))])
    return np.vstack(Xs), np.concatenate(ys)


def fit_align(secs, groups=tuple(FULL), rounds: int = 2, null_pot: float = -5.0, l2: float = 1.0,
              merge_pen: float = MERGE_PEN, cut_relief: float = CUT_RELIEF):
    groups = list(groups)
    results = run_sections(secs, [heuristic(s["X"], groups) for s in secs], null_pot)
    model, stats = None, []
    for r in range(rounds):
        X, y = training_set(secs, results, groups, min_post=0.0 if r == 0 else 0.9)
        model = Logistic(feature_cols(groups), l2, hanfirst_prior(groups, merge_pen, cut_relief)).fit(X, y)
        results = run_sections(secs, [model.logit(s["X"]) for s in secs], null_pot)
        stats.append({"round": r + 1, "pos": int(y.sum()), "neg": int(len(y) - y.sum())})
    return model, results, stats
