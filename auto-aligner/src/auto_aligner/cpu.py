"""CPU-only bead potentials for edited text (used by the review UI; no embeddings, no MT run).

`align` saves three scorers in work/<book>/scorer.json: `full` (all signals), `noemb` (length + chrF vs MT
+ Hán-Việt + shape) and `nomt` (length + Hán-Việt + shape). After a reviewer edits atom text:
- a bead whose Hán atoms all still have valid MT is scored with `noemb` (a Việt edit keeps the MT valid);
- a bead touching a Hán atom with stale MT (its text was edited, or a new atom has no MT) uses `nomt`.
Null beads get the saved `null_pot`. Feed the result to `align.run(n, m, pot, links=...)`.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np

from . import hanviet as hv
from . import scorer, signals
from .io import read_jsonl


@lru_cache(maxsize=4)
def _book(work: str):
    units = read_jsonl(Path(work) / "02_units.jsonl")
    mt_p = Path(work) / "mt_vi.jsonl"
    mt = {r["id"]: r["mt_vi"] for r in read_jsonl(mt_p)} if mt_p.exists() else {}
    models, meta = scorer.load_models(Path(work) / "scorer.json")
    ov = hv.Overlap([u["text"] for u in units if u["side"] == "vi"])
    return units, mt, models, meta, ov


def cpu_potentials(work, sec: str, overrides: dict | None = None, atoms: dict | None = None,
                   stale_mt=None, only=None, max_d: float | None = None) -> dict:
    """Bead potentials for one section from CPU features only.

    work      -- work/<book> (needs 02_units.jsonl, mt_vi.jsonl, scorer.json)
    sec       -- section id, e.g. "1.1"
    overrides -- {atom_id: new_text}: edited text of existing atoms
    atoms     -- optional {"zh": [unit, ...], "vi": [unit, ...]}: the section's full atom lists in order,
                 replacing those of 02_units (use it when atoms were split, e.g. vi1.1-0007a/b).
                 A unit needs "id" and "text"; Việt units should carry "sent" (sentence number).
    stale_mt  -- Hán atom ids whose MT is not valid; default = Hán ids that are overridden or have no MT
    only      -- optional iterable of atom ids: return only beads that touch one of them
    Returns {"n", "m", "zids", "vids", "pot": {(i, j, a, b): float}, "model": {(i, j, a, b): "noemb"|"nomt"|"null"}}.
    max_d     -- length-pruning threshold; default = the work dir's scorer.json (`max_d`, v1: 4.0). The other grid /
                 prior parameters (max_vi, max_d_short, null_ctx_*, quote_w ...) are read from scorer.json as well;
                 a key missing there means the v1 value, so v1 work dirs behave as before.
    Grid indices i/j count atoms of this section in the given order (as in 05_align / align.run).
    """
    units, mt_all, models, meta, ov = _book(str(work))
    overrides = overrides or {}
    if atoms is None:
        atoms = {side: [u for u in units if u["side"] == side and u["sec"] == sec] for side in ("zh", "vi")}
    zh = [dict(u, text=overrides.get(u["id"], u["text"])) for u in atoms["zh"]]
    vi = [dict(u, text=overrides.get(u["id"], u["text"])) for u in atoms["vi"]]
    if stale_mt is None:
        stale_mt = {u["id"] for u in zh if u["id"] in overrides or u["id"] not in mt_all}
    stale_mt = set(stale_mt)
    mt = {u["id"]: mt_all[u["id"]] for u in zh if u["id"] in mt_all and u["id"] not in stale_mt}
    prm = scorer.params_from(meta)
    f = signals.section_features(sec, list(range(len(zh))), list(range(len(vi))), zh, vi, mt, None, ov,
                                 width=12, max_d=prm["max_d"] if max_d is None else max_d,
                                 ratio=meta.get("ratio", {}).get(sec),
                                 width_vi=(meta.get("width_vi") or {}).get(sec), max_vi=prm["max_vi"],
                                 max_d_short=prm["max_d_short"], short_zh=prm["short_zh"],
                                 max_zh=prm["max_zh"])  # same bead types as the align run (1 for Hoan Châu Ký)
    B, X = f["beads"], f["X"]
    stale_idx = np.array([u["id"] in stale_mt for u in zh] + [False], dtype=bool)
    cs = np.concatenate([[0], np.cumsum(stale_idx[:-1])])
    touches_stale = (cs[B[:, 0] + B[:, 2]] - cs[B[:, 0]]) > 0 if len(B) else np.zeros(0, bool)
    lg = np.where(touches_stale, models["nomt"].logit(X), models["noemb"].logit(X)) if len(B) else []
    pot, which = {}, {}
    for bd, v, st in zip(map(tuple, B.tolist()), lg, touches_stale):
        pot[bd] = float(v)
        which[bd] = "nomt" if st else "noemb"
    nulls = scorer.add_nulls(dict(pot), f["nulls"], len(zh), float(meta["null_pot"]), scorer.null_ctx_of(prm))
    for bd in map(tuple, f["nulls"].tolist()):
        pot[bd] = nulls[bd]
        which[bd] = "null"
    if only is not None:
        only = set(only)
        keep_z = {k for k, u in enumerate(zh) if u["id"] in only}
        keep_v = {k for k, u in enumerate(vi) if u["id"] in only}

        def hit(bd):
            i, j, a, b = bd
            return any(k in keep_z for k in range(i, i + a)) or any(k in keep_v for k in range(j, j + b))
        pot = {bd: v for bd, v in pot.items() if hit(bd)}
        which = {bd: which[bd] for bd in pot}
    return {"n": len(zh), "m": len(vi), "zids": [u["id"] for u in zh], "vids": [u["id"] for u in vi],
            "pot": pot, "model": which}
