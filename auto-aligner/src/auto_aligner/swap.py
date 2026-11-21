"""Proposal 5: reorder (swap) detection before the monotone DP, and "extra Việt" labels.

A *swap* is a Hán sentence i whose best bead (i, j, 1, b) lies far from where the monotone MAP path puts
it: the bead is mutual-best (no other Hán sentence has a better bead over any of its clauses), its
potential is >= `thr`, and every clause of it is owned on the MAP path by a Hán sentence at least `k`
sentences away. Rows next to a swap (within `near` sentences, clauses within `near` clauses) only need the
lower `near_thr`, and their bead need not be column-best (the reordered block is usually translated as a
whole, e.g. zh0024, 0025, 0028 -> vi58–61 of Hoan Châu Ký 1.1). A candidate is kept only if the DP score
with it taken out + its potential − `pen` beats the monotone score (see run()).

The swap is taken out of the DP: sentence i may only be a 1-0 bead and clauses j..j+b-1 only 0-1 beads,
all with potential 0 (they are accounted for by the swap link), and the DP is run again on the rest.
Detection is repeated (`rounds`) since removing one swap can expose the next.

Output: 05_align stays a monotone tiling (UI / export need that). The swap is written as the 1-0 row of
the Hán sentence and the 0-1 rows of its Việt clauses, with the optional fields
  "tag": "swap", "swap": {"vi": [...]}  (Hán row)   /   "tag": "swap", "swap": {"zh": [...]}  (Việt rows)
and "swap_to": the ids of the other side of the link (Việt ids on the Hán row, Hán ids on the Việt rows).
Other 0-1 rows inside a Hán range that a 校勘記 note (`drop:jiaokanji` line) says the Việt translated from
a longer edition get "tag": "vi_extra", "jiaokanji": "p<page> idx<idx>".
"""
from __future__ import annotations

import re

from . import align

DEFAULTS = {"swap_thr": 2.0, "swap_k": 3, "swap_near": 4, "swap_near_thr": 0.5, "swap_pen": 3.0, "swap_rounds": 2}


def _owners(path) -> dict[int, int]:
    """Việt clause -> grid Hán index of the MAP bead that holds it (0-1 beads: the Hán index of the grid point)."""
    own = {}
    for i, j, a, b in path:
        for q in range(j, j + b):
            own[q] = i
    return own


def _best(P: dict):
    row, col = {}, {}
    for bd, v in P.items():
        i, j, a, b = bd
        if a != 1 or b < 1:
            continue
        if v > row.get(i, (float("-inf"),))[0]:
            row[i] = (v, bd)
        for q in range(j, j + b):
            if v > col.get(q, (float("-inf"),))[0]:
                col[q] = (v, i)
    return row, col


def candidates(P: dict, path, thr: float = 2.0, k: int = 3, near_thr: float = 0.5) -> list[tuple]:
    """Rows whose best bead is far from the MAP path: [(pot, i, j, b, strong)], best first.
    strong = mutual-best and pot >= thr; the others may only join next to an accepted swap."""
    row, col = _best(P)
    own = _owners(path)
    out = []
    for i, (v, (_, j, _, b)) in row.items():
        if v < near_thr or not all(q in own and abs(own[q] - i) >= k for q in range(j, j + b)):
            continue
        strong = v >= thr and all(col[q][1] == i for q in range(j, j + b))
        out.append((v, i, j, b, strong))
    return sorted(out, reverse=True)


def _near(c, swaps: dict, near: int) -> bool:
    _, i, j, b, _ = c
    return any(abs(i - i2) <= near and (abs(j - (j2 + b2)) <= near or abs(j2 - (j + b)) <= near)
               for (i2, j2, _, b2, _) in swaps.values())


def constrain(P: dict, swaps: dict) -> dict:
    """Potentials with the swaps taken out: swapped Hán -> only 1-0 (pot 0), swapped Việt -> only 0-1 (pot 0)."""
    zs = set(swaps)
    vs = {q for (_, j, _, b, _) in swaps.values() for q in range(j, j + b)}
    out = {}
    for bd, v in P.items():
        i, j, a, b = bd
        if a == 1 and i in zs:
            if b == 0:
                out[bd] = 0.0
            continue
        if b and vs & set(range(j, j + b)):
            if a == 0:
                out[bd] = 0.0
            continue
        out[bd] = v
    return out


def run(n: int, m: int, P: dict, links=(), thr: float = 2.0, k: int = 3, near: int = 4, near_thr: float = 0.5,
        pen: float = 3.0, rounds: int = 2) -> tuple[dict, dict]:
    """DP with swap detection. -> (align.run result on the constrained potentials, swaps {i: (i,j,1,b,pot)}).

    A candidate is accepted (strongest first; weak ones only next to an accepted swap) when the best path
    with it taken out, plus its own potential, minus `pen` per swap, beats the current best: the
    non-monotone alignment must explain the data better than the monotone one, not just have a good bead."""
    res = align.run(n, m, P, links=links)
    swaps: dict = {}
    total = res["score"]
    for _ in range(max(rounds, 0)):
        grew = False
        pending = candidates(P, res["path"], thr, k, near_thr)
        progress = True
        while progress:
            progress = False
            for c in pending:
                v, i, j, b, strong = c
                if i in swaps or any(set(range(j, j + b)) & set(range(j2, j2 + b2)) for (_, j2, _, b2, _) in swaps.values()):
                    continue
                if not (strong or _near(c, swaps, near)):
                    continue
                trial = {**swaps, i: (i, j, 1, b, v)}
                try:
                    r2 = align.run(n, m, constrain(P, trial), links=links)
                except ValueError:
                    continue
                t2 = r2["score"] + sum(x[4] - pen for x in trial.values())
                if t2 > total:
                    swaps, res, total, grew, progress = trial, r2, t2, True, True
        if not grew:
            break
    return res, swaps


def params_of(p: dict) -> dict | None:
    """scorer.json keys -> keyword arguments of run(); None when swap detection is off (no `swap_thr`)."""
    if p.get("swap_thr") is None:
        return None
    return {"thr": float(p["swap_thr"]), "k": int(p.get("swap_k", DEFAULTS["swap_k"])),
            "near": int(p.get("swap_near", DEFAULTS["swap_near"])),
            "near_thr": float(p.get("swap_near_thr", DEFAULTS["swap_near_thr"])),
            "pen": float(p.get("swap_pen", DEFAULTS["swap_pen"])),
            "rounds": int(p.get("swap_rounds", DEFAULTS["swap_rounds"]))}


# ---------------------------------------------------------------- 05_align annotation

def annotate(rows: list[dict], sec: str, swaps: dict, zids: list[str], vids: list[str]) -> None:
    """Add the optional swap fields to one section's rows (in place)."""
    zmap = {zids[i]: [vids[q] for q in range(j, j + b)] for i, (_, j, _, b, _) in swaps.items()}
    vmap = {v: z for z, vs in zmap.items() for v in vs}
    pot = {zids[i]: round(float(x[4]), 3) for i, x in swaps.items()}
    for r in rows:
        if r["sec"] != sec:
            continue
        if r["zh"] and not r["vi"] and r["zh"][0] in zmap:
            r.update(tag="swap", swap={"vi": zmap[r["zh"][0]], "pot": pot[r["zh"][0]]}, swap_to=zmap[r["zh"][0]])
        elif r["vi"] and not r["zh"] and all(v in vmap for v in r["vi"]):
            zs = sorted({vmap[v] for v in r["vi"]})
            r.update(tag="swap", swap={"zh": zs, "pot": pot[vmap[r["vi"][0]]]}, swap_to=zs)


_QUOTE = re.compile(r"「([^」]+)」")
_EXTRA_KW = ("詳盡", "脱漏", "脫漏", "補足")


def _norm(s: str) -> str:
    return re.sub(r"[\s，。、：；！？「」『』《》（）()…,.:;!?]", "", s)


def jiaokanji_ranges(lines: list[dict], zh_units: list[dict]) -> list[tuple[str, str, str, str]]:
    """校勘記 notes saying the Việt edition (VHv.4199) is longer / fills a gap -> [(sec, zh_from, zh_to, where)].

    A note 「A……B」…詳盡 covers the Hán units from the one containing A to the one containing B; a note with
    one quote 「A」 and 補 / 脱漏 covers the unit containing A."""
    zt = [(u, _norm(u["text"])) for u in zh_units]
    out = []
    for ln in lines:
        if ln.get("reason") != "jiaokanji" or not any(kw in ln["text"] for kw in _EXTRA_KW):
            continue
        for q in _QUOTE.findall(ln["text"]):
            parts = [_norm(x) for x in re.split(r"……|\.\.\.+|…", q) if _norm(x)]
            if not parts:
                continue
            a, b = parts[0], parts[-1]
            ia = next((k for k, (_, t) in enumerate(zt) if a[:6] in t), None)
            if ia is None:
                continue
            ib = next((k for k in range(ia, len(zt)) if b[-6:] in zt[k][1] and zt[k][0]["sec"] == zt[ia][0]["sec"]),
                      ia)
            out.append((zt[ia][0]["sec"], zt[ia][0]["id"], zt[ib][0]["id"], f"p{ln['page']} idx{ln['idx']}"))
    return out


def label_extra(rows: list[dict], ranges) -> int:
    """Tag 0-1 rows (not swaps) lying inside a 校勘記 range as "vi_extra". Returns the number tagged."""
    n = 0
    for sec, za, zb, where in ranges:
        inside = False
        for r in rows:
            if r["sec"] != sec:
                continue
            if za in r["zh"]:
                inside = True
            if inside and r["vi"] and not r["zh"] and r.get("tag") is None:
                r.update(tag="vi_extra", jiaokanji=where)
                n += 1
            if zb in r["zh"]:
                inside = False
    return n
