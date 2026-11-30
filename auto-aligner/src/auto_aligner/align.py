"""Monotone bead lattice per section: forward–backward posteriors + MAP (Viterbi) path.

A path goes from grid point (0, 0) to (n, m); a bead (i, j, a, b) covers zh[i:i+a] and vi[j:j+b].
Path score = sum of bead potentials (log-odds from the scorer + per-type prior), so
P(path) ∝ exp(score) and the posterior of a bead is the mass of all paths that use it.
Hard links (p, q) — "the path passes through grid point (p, q)" — remove every bead that straddles them.
"""
from __future__ import annotations

import math
from collections import defaultdict

MAX_ZH, MAX_VI = 8, 16  # Hán atoms / Việt atoms per bead (8 Hán: vi-anchor books); the one-hot feature layout stops at 3 Hán (the lattice may use fewer). Old caches (12) load via signals.load name remap
DEFAULT_MAX_VI = 8      # Việt clauses per bead offered to the lattice unless a caller / scorer.json says otherwise (v1 grid)
BEADS = [(a, b) for a in range(1, MAX_ZH + 1) for b in range(1, MAX_VI + 1)] + [(0, 1), (1, 0)]
ACTIVE_MAX_ZH = 1  # Hán sentences per bead actually offered to the lattice (--max-zh); BEADS keeps the feature layout


def bead_types(max_zh: int | None = None, max_vi: int | None = None) -> list[tuple[int, int]]:
    mz = ACTIVE_MAX_ZH if max_zh is None else max_zh
    mv = DEFAULT_MAX_VI if max_vi is None else max_vi
    if mv > MAX_VI or mz > MAX_ZH:
        raise SystemExit(f"max_vi={mv} / max_zh={mz} exceed the feature layout ({MAX_VI} / {MAX_ZH}); raise align.MAX_VI")
    return [t for t in BEADS if t[0] <= mz and t[1] <= mv]


SENT_BEADS = [(1, 1), (1, 2), (2, 1), (1, 3), (3, 1), (2, 2), (0, 1), (1, 0)]  # the old sentence×sentence set
NEG = -math.inf


def lse(xs) -> float:
    xs = list(xs)
    m = max(xs, default=NEG)
    if m == NEG:
        return NEG
    return m + math.log(sum(math.exp(x - m) for x in xs))


def respects(bead, links) -> bool:
    i, j, a, b = bead
    for p, q in links:
        if not ((i + a <= p and j + b <= q) or (i >= p and j >= q)):
            return False
    return True


def run(n: int, m: int, pot: dict[tuple, float], links=()) -> dict:
    """pot: {(i, j, a, b): potential}. Returns logZ, post {bead: p}, path [beads], viterbi score."""
    beads = [bd for bd in pot if respects(bd, links)] if links else list(pot)
    by_end, by_start = defaultdict(list), defaultdict(list)
    for bd in beads:
        i, j, a, b = bd
        by_end[(i + a, j + b)].append(bd)
        by_start[(i, j)].append(bd)
    cells = sorted({(0, 0), (n, m)} | {(i + a, j + b) for i, j, a, b in beads} | {(i, j) for i, j, _, _ in beads})

    alpha = {(0, 0): 0.0}
    vit = {(0, 0): (0.0, None)}
    for c in cells:
        if c == (0, 0):
            continue
        ins = [(alpha.get((bd[0], bd[1]), NEG) + pot[bd], bd) for bd in by_end.get(c, ())]
        alpha[c] = lse(x for x, _ in ins)
        best = max(((vit[(bd[0], bd[1])][0] + pot[bd], bd) for bd in by_end.get(c, ())
                    if (bd[0], bd[1]) in vit and vit[(bd[0], bd[1])][0] > NEG), default=(NEG, None))
        vit[c] = best
    beta = {(n, m): 0.0}
    for c in reversed(cells):
        if c == (n, m):
            continue
        beta[c] = lse(pot[bd] + beta.get((bd[0] + bd[2], bd[1] + bd[3]), NEG) for bd in by_start.get(c, ()))
    logz = alpha.get((n, m), NEG)
    if logz == NEG:
        raise ValueError("no path through the lattice (band too narrow or links inconsistent)")
    post = {}
    for bd in beads:
        i, j, a, b = bd
        x = alpha.get((i, j), NEG) + pot[bd] + beta.get((i + a, j + b), NEG) - logz
        post[bd] = math.exp(x) if x > NEG else 0.0
    path, c = [], (n, m)
    while c != (0, 0):
        bd = vit[c][1]
        path.append(bd)
        c = (bd[0], bd[1])
    return {"logz": logz, "post": post, "path": path[::-1], "score": vit[(n, m)][0]}


def band_beads(n: int, m: int, width: int, types=None):
    """All beads whose start lies within `width` units of the diagonal j = i*m/n."""
    types = bead_types() if types is None else types
    for i in range(n + 1):
        centre = i * m / max(n, 1)
        for j in range(max(0, int(centre - width)), min(m, int(centre + width)) + 1):
            for a, b in types:
                if i + a <= n and j + b <= m:
                    yield (i, j, a, b)
