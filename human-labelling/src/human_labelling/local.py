"""Local (CPU, no embedding, no MT run) plausibility score for bead text the reviewer edited.

Fallback built from `auto_aligner.signals` / `hanviet` functions until the aligner exposes its own
no-embedding scorer. Features: length (Gale-Church), Han-Viet overlap, entities, numbers, and chrF against
the machine translation only while that MT is still valid (a Viet edit keeps it valid; a Han edit does not).
"""
from __future__ import annotations

import math

import numpy as np
from auto_aligner import hanviet as hv
from auto_aligner import scorer, signals


def section_ratio(zh_texts: list[str], vi_texts: list[str]) -> float:
    lz = sum(len(hv.han_chars(t)) or 1 for t in zh_texts)
    lv = sum(len(signals.LETTER.findall(t)) for t in vi_texts)
    return (lv / lz) if lz else 1.0


def score(zh: list[str], vi: list[str], mt: list[str] | None, ov: hv.Overlap, ratio: float) -> dict:
    """mt=None means the MT is stale (Han edited) and is ignored."""
    zt, vt = "".join(zh), " ".join(t for t in vi if t)
    X = np.zeros((1, len(signals.NAMES)))
    c = {n: k for k, n in enumerate(signals.NAMES)}
    lz = sum(len(hv.han_chars(t)) or 1 for t in zh) or 1
    lv = sum(len(signals.LETTER.findall(t)) for t in vi)
    d = (lv - ratio * lz) / (ratio * math.sqrt(lz))
    X[0, c["len_d2"]], X[0, c["len_abs"]] = min(d * d, 50), min(abs(d), 7)
    rec, hit = ov.score(hv.han_chars(zt), set(hv.vi_syllables(vt)))
    X[0, c["hv"]], X[0, c["hv_mass"]] = rec, math.log1p(hit)
    ents = [e for e in hv.vi_entities(vt) if hv.transliterable(e)]
    found = sum(hv.find_han(e, zt) for e in ents)
    X[0, c["ent_hit"]], X[0, c["ent_miss"]] = min(found, 4), min(len(ents) - found, 4)
    nz, nv = hv.han_numbers(zt), hv.vi_numbers(vt)
    X[0, c["num_hit"]], X[0, c["num_miss"]] = min(len(nz & nv), 3), min(len(nz ^ nv), 3)
    s = float(scorer.heuristic(X, ["len", "hv"])[0])
    chrf = None
    if mt is not None and any(mt):
        chrf = signals.chrf_sets(signals.ngram_sets(" ".join(mt)), signals.ngram_sets(vt))
        s += 3.0 * (chrf - 0.15)
    return {"logit": round(s, 3), "p": round(1 / (1 + math.exp(-s)), 3), "len_d": round(d, 2),
            "hv": round(rec, 3), "chrf": None if chrf is None else round(chrf, 3), "mt": mt is not None}
