import itertools
import math
import random

import pytest

from auto_aligner.align import BEADS, band_beads, run


def all_paths(n, m, pot):
    """Brute force: every monotone bead path from (0,0) to (n,m)."""
    def rec(i, j):
        if (i, j) == (n, m):
            yield []
            return
        for a, b in BEADS:
            if (i, j, a, b) in pot:
                for rest in rec(i + a, j + b):
                    yield [(i, j, a, b)] + rest
    return list(rec(0, 0))


def toy(n=4, m=5, seed=0):
    rng = random.Random(seed)
    return {bd: rng.uniform(-3, 3) for bd in band_beads(n, m, width=10)}


def test_posteriors_match_brute_force():
    n, m = 4, 5
    pot = toy(n, m)
    res = run(n, m, pot)
    paths = all_paths(n, m, pot)
    scores = [sum(pot[b] for b in p) for p in paths]
    z = math.log(sum(math.exp(s) for s in scores))
    assert res["logz"] == pytest.approx(z)
    for bd in list(pot)[:40]:
        p = sum(math.exp(s - z) for path, s in zip(paths, scores) if bd in path)
        assert res["post"][bd] == pytest.approx(p, abs=1e-9)
    best = max(range(len(paths)), key=lambda k: scores[k])
    assert res["path"] == paths[best]
    assert res["score"] == pytest.approx(scores[best])


def test_each_unit_covered_once_in_expectation():
    n, m = 6, 7
    res = run(n, m, toy(n, m, seed=1))
    for k in range(n):
        assert sum(p for (i, j, a, b), p in res["post"].items() if i <= k < i + a) == pytest.approx(1.0)
    for k in range(m):
        assert sum(p for (i, j, a, b), p in res["post"].items() if j <= k < j + b) == pytest.approx(1.0)


def test_strong_diagonal_is_map_and_confident():
    n = m = 5
    pot = {bd: (5.0 if bd[2:] == (1, 1) and bd[0] == bd[1] else -5.0) for bd in band_beads(n, m, 10)}
    res = run(n, m, pot)
    assert res["path"] == [(k, k, 1, 1) for k in range(n)]
    assert all(res["post"][(k, k, 1, 1)] > 0.99 for k in range(n))


def test_links_are_respected():
    n = m = 5
    pot = {bd: (5.0 if bd[2:] == (1, 1) and bd[0] == bd[1] else -1.0) for bd in band_beads(n, m, 10)}
    links = [(2, 3)]  # forces e.g. a 1-2 or a 0-1 before grid point (2,3)
    res = run(n, m, pot, links=links)
    ends = {(0, 0)} | {(i + a, j + b) for i, j, a, b in res["path"]}
    assert (2, 3) in ends
    for (i, j, a, b), p in res["post"].items():
        straddles = not ((i + a <= 2 and j + b <= 3) or (i >= 2 and j >= 3))
        assert not straddles or p == 0
    # posterior of grid point (2,3) being on the path is 1
    assert sum(p for (i, j, a, b), p in res["post"].items() if (i + a, j + b) == (2, 3)) == pytest.approx(1.0)


def test_inconsistent_links_raise():
    pot = {bd: 0.0 for bd in band_beads(3, 3, 10)}
    with pytest.raises(ValueError):
        run(3, 3, pot, links=[(1, 2), (2, 1)])
