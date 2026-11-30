"""Second, position-free pass for vi-anchor books: pair the units the monotone DP left unmatched.

Candidates are (a Hán units, 1 Việt unit) where every Hán unit sits on a 1-0 row (a consecutive run) and
the Việt unit on a 0-1 row of the same section, at any distance. They are scored with the first-pass model;
pairs with logit >= THR are taken best first, without reuse. 05_align stays a monotone tiling, so a pair is
only recorded as a link on its null rows (same fields as swap.annotate: tag "swap", swap, swap_to)."""
from __future__ import annotations

from pathlib import Path

from . import align, hanviet as hv, signals

THR = 2.0


def _runs(ids: list[str], free: set, max_len: int) -> list[tuple[int, int]]:
    """(start, length) of every run of consecutive free units."""
    out = []
    for i in range(len(ids)):
        for n in range(1, max_len + 1):
            if i + n > len(ids) or ids[i + n - 1] not in free:
                break
            out.append((i, n))
    return out


def leftover_beads(zids: list[str], vids: list[str], rows: list[dict], max_a: int, max_b: int = 1) -> list[tuple]:
    """-> grid beads (i, j, a, b) made only of units on null rows. Vi-anchor: b = 1; Hán-first: b <= max_b."""
    free_z = {r["zh"][0] for r in rows if r["zh"] and not r["vi"]}
    free_v = {r["vi"][0] for r in rows if r["vi"] and not r["zh"] and len(r["vi"]) == 1}
    return [(i, j, a, b) for i, a in _runs(zids, free_z, max_a) for j, b in _runs(vids, free_v, max_b)]


def pick(scored: list[tuple], thr: float = THR) -> list[tuple]:
    """scored: [(logit, (i, j, a, b))] -> the pairs taken, best first, no unit used twice."""
    used_z, used_v, out = set(), set(), []
    for v, (i, j, a, b) in sorted(scored, reverse=True):
        zs, vs = set(range(i, i + a)), set(range(j, j + b))
        if v >= thr and not zs & used_z and not vs & used_v:
            used_z |= zs
            used_v |= vs
            out.append((v, (i, j, a, b)))
    return out


def annotate(rows: list[dict], zids: list[str], vids: list[str], pot: float) -> None:
    """rows: this section's rows; zids / vids: one accepted pair."""
    for r in rows:
        if not r["vi"] and r["zh"] and r["zh"][0] in zids:
            r.update(tag="swap", swap={"vi": vids, "pot": pot}, swap_to=vids)
        elif not r["zh"] and r["vi"] and r["vi"][0] in vids:
            r.update(tag="swap", swap={"zh": zids, "pot": pot}, swap_to=zids)


def run(work: Path, rows: list[dict], model, ratios: dict, max_a: int = align.MAX_ZH, thr: float = THR,
        max_b: int = 1, width: float = signals.VI_ANCHOR_WIDTH) -> int:
    """Annotate `rows` in place -> number of pairs linked."""
    zh, vi, mt, emb = signals.load(work)
    ov = hv.Overlap([u["text"] for u in vi])
    by_sec: dict = {}
    for r in rows:
        by_sec.setdefault(r["sec"], []).append(r)
    n = 0
    for sec, zidx, vidx in signals.sections(zh, vi):
        sr = by_sec.get(sec, [])
        zids, vids = [zh[k]["id"] for k in zidx], [vi[k]["id"] for k in vidx]
        extra = leftover_beads(zids, vids, sr, max_a, max_b)
        if not extra:
            continue
        f = signals.section_features(sec, zidx, vidx, zh, vi, mt, emb, ov, width=width, ratio=ratios.get(sec),
                                     max_vi=max_b, extra_beads=extra)
        want = set(extra)
        keep = [k for k, bd in enumerate(map(tuple, f["beads"].tolist())) if bd in want]
        logits = model.logit(f["X"][keep])
        for v, (i, j, a, b) in pick([(float(v), tuple(f["beads"][k].tolist())) for k, v in zip(keep, logits)], thr):
            annotate(sr, zids[i:i + a], vids[j:j + b], round(v, 3))
            n += 1
    return n
