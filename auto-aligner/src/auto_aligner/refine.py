"""Refine at ；: propose splitting a row whose single Hán sentence contains inner ； (unit `semi` offsets).

For a 1-b row (b ≥ 2) the Hán sentence is cut at its `semi` offsets into parts; each part has its own MT
piece when the MT was remapped from ；-units (`parts` in mt_vi.jsonl has one piece per part). The parts and
the row's Việt clauses form a small lattice scored with the CPU `noemb` scorer (length, chrF vs the MT
piece, Hán-Việt, shape); a local HMM on that row alone gives the sub-bead posteriors. The split is
accepted when the MAP path has more than one bead, no null bead, and every sub-bead posterior ≥ tau.
Accepted splits are stored on the row as `semi_split` (a proposal; ids and row boundaries do not change):
  [{"zh_span": [start, end], "vi": [vi ids], "posterior": p}, ...]   (zh_span = char offsets in the Hán sentence)
"""
from __future__ import annotations

from . import align, signals
from . import hanviet as hv


def split_row(row, units, mt_rows, model, ov, ratio, null_pot, tau):
    if len(row["zh"]) != 1 or len(row["vi"]) < 2:
        return None
    u = units[row["zh"][0]]
    cuts = u.get("semi") or []
    if not cuts:
        return None
    text = u["text"]
    bounds = [0] + cuts + [len(text)]
    parts = [(a, b) for a, b in zip(bounds, bounds[1:]) if text[a:b].strip()]
    pieces = (mt_rows.get(u["id"]) or {}).get("parts") or []
    zh = [{"id": f"p{k}", "text": text[a:b]} for k, (a, b) in enumerate(parts)]
    mt = {f"p{k}": pieces[k] for k in range(len(parts))} if len(pieces) == len(parts) else {}
    vi = [units[v] for v in row["vi"]]
    f = signals.section_features(row["sec"], list(range(len(zh))), list(range(len(vi))), zh, vi, mt, None, ov,
                                 width=99, max_d=99.0, ratio=ratio, width_vi=len(vi) + 1)
    pot = {tuple(map(int, bd)): float(v) for bd, v in zip(f["beads"], model.logit(f["X"]))}
    for bd in f["nulls"]:
        pot[tuple(map(int, bd))] = null_pot
    try:
        res = align.run(len(zh), len(vi), pot)
    except ValueError:
        return None
    path = res["path"]
    if len(path) < 2 or any(0 in bd[2:] for bd in path) or min(res["post"][bd] for bd in path) < tau:
        return None
    out = []
    for i, j, a, b in path:
        out.append({"zh_span": [parts[i][0], parts[i + a - 1][1]], "vi": row["vi"][j:j + b],
                    "posterior": round(res["post"][(i, j, a, b)], 4)})
    return out


def refine_semi(rows, units, mt_rows, model, ratio: dict, null_pot: float, tau: float = 0.9) -> dict:
    """Adds `semi_split` to the rows it accepts; returns counts."""
    ov = hv.Overlap([u["text"] for u in units.values() if u["side"] == "vi"])
    tried = accepted = 0
    for r in rows:
        if len(r["zh"]) == 1 and units[r["zh"][0]].get("semi") and len(r["vi"]) >= 2:
            tried += 1
            sp = split_row(r, units, mt_rows, model, ov, ratio.get(r["sec"]), null_pot, tau)
            if sp:
                r["semi_split"] = sp
                accepted += 1
    with_semi = sum(1 for r in rows if any(units[z].get("semi") for z in r["zh"]))
    return {"rows_with_semi": with_semi, "tried": tried, "accepted": accepted}
