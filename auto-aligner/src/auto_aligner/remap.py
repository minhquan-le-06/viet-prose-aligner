"""remap-mt: carry the Hy-MT2 output over to new Hán units without re-running the model.

The MT was made for the old Hán units (cut at 。！？；). A new unit (cut at 。！？ only) is a run of
consecutive old units, so its MT is the old MT parts joined in order. Old units are matched to new ones
through `src` (the first OCR character of each old unit lies inside exactly one new unit).
Each row of the new mt_vi.jsonl is {id, mt_vi, parts, zh}; `parts` are the old MT pieces (one per old unit,
i.e. per ；-clause), used by the ；-refine step; `zh` is the Hán text the MT was made for (a different
current text means the MT is stale, see `mt-refresh`). Re-running prep is safe: new→new is the identity.
"""
from __future__ import annotations

from collections import defaultdict


def _chars(src):
    for page, idx, a, b in src:
        for k in range(a, b):
            yield (page, idx, k)


def remap_mt(old_zh: list[dict], new_zh: list[dict], mt_rows: list[dict]) -> tuple[list[dict], dict]:
    owner = {}
    for u in new_zh:
        for c in _chars(u["src"]):
            owner[c] = u["id"]
    mt = {r["id"]: r for r in mt_rows}
    parts, srcs, missing = defaultdict(list), defaultdict(list), []
    for u in old_zh:
        first = next(_chars(u["src"]), None)
        nid = owner.get(first)
        r = mt.get(u["id"])
        if nid is None or r is None:
            missing.append(u["id"])
            continue
        parts[nid].extend(r.get("parts") or [r["mt_vi"]])
        srcs[nid].append(r.get("zh") or u["text"])
    out = []
    for u in new_zh:
        ps = parts.get(u["id"], [])
        out.append({"id": u["id"], "mt_vi": " ".join(p.strip() for p in ps if p.strip()), "parts": ps,
                    "zh": "".join(srcs.get(u["id"], []))})
    stats = {"old": len(old_zh), "new": len(new_zh), "missing_old": missing,
             "empty_new": [u["id"] for u in new_zh if not parts.get(u["id"])]}
    return out, stats
