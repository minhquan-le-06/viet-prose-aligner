"""Carry one section's review overlay (locks/edits/splits/tag/junk/summary/reviewed) from an old align run to a
new one. Units are matched by their TEXT (ids may change; a Viet unit may have been cut into smaller ones).

A lock is carried only when every unit it touches maps unambiguously. Nothing else is guessed: whatever cannot
be carried is listed in the report. The destination file is never overwritten unless `force`.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

from auto_aligner.io import read_jsonl


def norm(t: str) -> str:
    return "".join(t.split())


def group_units(O: list[tuple[str, str]], N: list[tuple[str, str]]):
    """Monotone text matching of old units O to new units N (both [(id, text)]).
    -> (groups [(old_ids, new_ids)], unmatched old ids, unmatched new ids); each group has equal joined text."""
    O = [(i, norm(t)) for i, t in O]
    N = [(i, norm(t)) for i, t in N]
    groups, lo, ln = [], [], []
    p = q = 0
    while p < len(O) and q < len(N):
        if not O[p][1] or not N[q][1]:
            (lo if not O[p][1] else ln).append((O[p] if not O[p][1] else N[q])[0])
            p, q = (p + 1, q) if not O[p][1] else (p, q + 1)
            continue
        if O[p][1] == N[q][1]:
            groups.append(([O[p][0]], [N[q][0]]))
            p, q = p + 1, q + 1
            continue
        hit = None
        acc = ""
        for r in range(q, len(N)):  # one old unit = several new ones
            acc += N[r][1]
            if acc == O[p][1]:
                hit = ([O[p][0]], [x[0] for x in N[q:r + 1]], 1, r + 1 - q)
                break
            if not O[p][1].startswith(acc):
                break
        if hit is None:
            acc = ""
            for r in range(p, len(O)):  # several old units = one new one
                acc += O[r][1]
                if acc == N[q][1]:
                    hit = ([x[0] for x in O[p:r + 1]], [N[q][0]], r + 1 - p, 1)
                    break
                if not N[q][1].startswith(acc):
                    break
        if hit:
            groups.append(hit[:2])
            p, q = p + hit[2], q + hit[3]
            continue
        for d in range(1, 60):  # resync on the next unit whose text equals one on the other side
            f = next(((dp, d - dp) for dp in range(d + 1) if p + dp < len(O) and q + d - dp < len(N)
                      and O[p + dp][1] and O[p + dp][1] == N[q + d - dp][1]), None)
            if f:
                lo += [x[0] for x in O[p:p + f[0]]]
                ln += [x[0] for x in N[q:q + f[1]]]
                p, q = p + f[0], q + f[1]
                break
        else:
            break
    lo += [x[0] for x in O[p:]]
    ln += [x[0] for x in N[q:]]
    return groups, lo, ln


def _leaves(ids: list[str], parts: dict[str, list[str]]) -> list[str]:
    def lv(i):
        return [y for p in parts[i] for y in lv(p)] if i in parts else [i]
    return [y for i in ids for y in lv(i)]


def migrate_section(old_units: dict, old_st: dict, new_units: dict, sec: str) -> tuple[dict, dict]:
    """-> (new review state, report dict). old_units/new_units: id -> unit (with side, text, sec)."""
    def order(units, side):
        return [u["id"] for u in units.values() if u["sec"] == sec and u["side"] == side]
    oroots = {s: order(old_units, s) for s in ("zh", "vi")}
    nroots = {s: order(new_units, s) for s in ("zh", "vi")}
    splits = old_st.get("splits", [])
    sparts = {x["id"]: x["parts"] for x in splits}
    parent = {p: x["id"] for x in splits for p in x["parts"]}

    def root_of(u):
        while u in parent:
            u = parent[u]
        return u
    edits = old_st.get("edits", {})
    grp: dict[str, tuple[list, list]] = {}  # old root -> (old ids of its group, new ids)
    lost_units = {}
    for s in ("zh", "vi"):
        g, lo, ln = group_units([(i, old_units[i]["text"]) for i in oroots[s]],
                                [(i, new_units[i]["text"]) for i in nroots[s]])
        for og, ng in g:
            for i in og:
                grp[i] = (og, ng)
        lost_units[s] = (lo, ln)
    old_eff = {s: _leaves(oroots[s], sparts) for s in ("zh", "vi")}
    locks = old_st.get("locks", [])
    reasons: dict[int, str] = {}

    def attempt(inc: set[str]):
        """Map every lock given the set of split roots that are kept. -> {lock index: (new leaves zh, vi, pos)}"""
        nroot = {}  # old root -> new root id when 1:1 (needed for split carrying)
        for r, (og, ng) in grp.items():
            if len(og) == 1 and len(ng) == 1:
                nroot[r] = ng[0]

        def ren(leaf):
            r = root_of(leaf)
            return nroot[r] + leaf[len(r):] if r in nroot and leaf.startswith(r) else None
        parts_new = {}
        for r in inc:
            for sp in splits:
                if root_of(sp["id"]) == r:
                    ids = [ren(sp["id"]), [ren(x) for x in sp["parts"]]]
                    if ids[0] and all(ids[1]):
                        parts_new[ids[0]] = ids[1]
        neff = {s: _leaves(nroots[s], parts_new) for s in ("zh", "vi")}
        nidx = {s: {x: k for k, x in enumerate(neff[s])} for s in neff}

        def leaf_new(leaf, s, present):
            r = root_of(leaf)
            if r not in grp:
                return None
            og, ng = grp[r]
            if r in inc or r in sparts:
                if r not in inc:
                    return None
                x = ren(leaf)
                return [x] if x in nidx[s] else None
            if len(og) == 1:
                return list(ng)
            if len(ng) == 1:  # several old units = one new: all of them must be in the lock
                return list(ng) if all(o in present for o in og) else None
            return None

        out = {}
        for n, lk in enumerate(locks):
            i, j, a, b = lk["b"]
            res = {}
            why = None
            for s, p, c in (("zh", i, a), ("vi", j, b)):
                ids = lk[s]
                present = {root_of(x) for x in ids}
                new, seen = [], set()
                for x in ids:
                    r = root_of(x)
                    og, ng = grp.get(r, ([], []))
                    if r not in grp:
                        why = f"đơn vị {s} {x} không có chữ tương ứng ở bản mới"
                        break
                    if (len(og) != 1 or len(ng) != 1) and any(y in edits or any(z in edits for z in _leaves([y], sparts))
                                                               for y in og):
                        why = f"đơn vị {s} {r} đã sửa nhưng bản mới tách/gộp đơn vị"
                        break
                    ln = leaf_new(x, s, present)
                    if ln is None:
                        why = f"đơn vị {s} {x} không map rõ ràng (tách/gộp)"
                        break
                    for y in ln:
                        if y not in seen:
                            seen.add(y)
                            new.append(y)
                if why:
                    break
                if new:
                    ks = [nidx[s][y] for y in new]
                    if ks != list(range(ks[0], ks[0] + len(ks))):
                        why = f"các đơn vị {s} không liền nhau ở bản mới"
                        break
                    res[s] = (ks[0], new)
                else:  # empty side: anchor on the neighbouring old unit
                    pos = None
                    if p == 0:
                        pos = 0
                    elif p >= len(old_eff[s]):
                        pos = len(neff[s])
                    else:
                        for q, last in ((p - 1, True), (p, False)):
                            ln = leaf_new(old_eff[s][q], s, {root_of(old_eff[s][q])})
                            if ln:
                                pos = nidx[s][ln[-1]] + 1 if last else nidx[s][ln[0]]
                                break
                    if pos is None:
                        why = f"không định được vị trí vế {s} rỗng"
                        break
                    res[s] = (pos, [])
            if why:
                reasons[n] = why
                continue
            reasons.pop(n, None)
            out[n] = (res["zh"][1], res["vi"][1], (res["zh"][0], res["vi"][0]))
        return out, parts_new, nidx

    inc = {root_of(x["id"]) for x in splits}
    for _ in range(3):
        reasons.clear()
        out, parts_new, nidx = attempt(inc)
        # keep only the split roots that a carried lock touches
        used = {root_of(x) for n in out for s in ("zh", "vi") for x in locks[n][s]}
        want = {r for r in inc if r in used}
        if want == inc:
            break
        inc = want
    # drop locks that overlap/cross after mapping
    order_ = sorted(out, key=lambda n: out[n][2])
    keep, endz, endv = [], 0, 0
    for n in order_:
        z, v, (pi, pj) = out[n]
        if pi < endz or pj < endv:
            reasons[n] = "chồng/đảo thứ tự với hàng đã khoá khác sau khi map"
            continue
        keep.append(n)
        endz, endv = pi + len(z), pj + len(v)
    new_locks = []
    for n in keep:
        z, v, (pi, pj) = out[n]
        lk = dict(locks[n])
        lk["b"], lk["zh"], lk["vi"] = [pi, pj, len(z), len(v)], z, v
        new_locks.append(lk)
    # edits: every leaf of a kept split, plus root edits inside a kept lock
    new_edits, lost_edits = {}, []
    ren_root = {r: ng[0] for r, (og, ng) in grp.items() if len(og) == 1 and len(ng) == 1}
    kept_roots = {root_of(x) for n in keep for s in ("zh", "vi") for x in locks[n][s]}
    for uid, txt in edits.items():
        r = root_of(uid)
        if r in ren_root and r in kept_roots and (r in inc or uid == r) and uid.startswith(r):
            new_edits[ren_root[r] + uid[len(r):]] = txt
        else:
            lost_edits.append(uid)
    new_splits = [{"id": a, "parts": b} for a, b in parts_new.items()]
    all_kept = len(keep) == len(locks) and not lost_edits
    st = {"book": old_st.get("book"), "sec": sec, "reviewer": old_st.get("reviewer"), "updated": old_st.get("updated"),
          "reviewed": bool(old_st.get("reviewed")) and all_kept, "locks": new_locks, "edits": new_edits,
          "splits": new_splits, "log": [], "beads": []}
    neff = {s: _leaves(nroots[s], parts_new) for s in ("zh", "vi")}
    tiled = _tiles(new_locks, len(neff["zh"]), len(neff["vi"]))
    if tiled:  # the file is complete (export reads `beads`); otherwise a save in the UI fills it in
        st["beads"] = [{"zh": lk["zh"], "vi": lk["vi"], "type": f"{len(lk['zh'])}-{len(lk['vi'])}", "posterior": 1.0,
                        "locked": True, "tag": lk.get("tag"), "junk": bool(lk.get("junk"))} for lk in new_locks]
    rep = {"sec": sec, "locks_total": len(locks), "locks_kept": len(new_locks),
           "dropped": [{"lock": locks[n]["b"], "reason": reasons.get(n, "?"),
                        "zh": locks[n]["zh"], "vi": locks[n]["vi"], "tag": locks[n].get("tag"),
                        "junk": bool(locks[n].get("junk"))} for n in range(len(locks)) if n not in keep],
           "edits_total": len(edits), "edits_kept": len(new_edits), "edits_lost": lost_edits,
           "splits_total": len(splits), "splits_kept": len(new_splits),
           "tags_kept": sum(1 for lk in new_locks if lk.get("tag")), "tags_total": sum(1 for lk in locks if lk.get("tag")),
           "junk_kept": sum(1 for lk in new_locks if lk.get("junk")), "junk_total": sum(1 for lk in locks if lk.get("junk")),
           "summary_kept": sum(1 for lk in new_locks if lk.get("summary")),
           "summary_total": sum(1 for lk in locks if lk.get("summary")),
           "reviewed_old": bool(old_st.get("reviewed")), "reviewed_new": st["reviewed"], "tiled": tiled,
           "units_unmatched_old": {s: lost_units[s][0] for s in lost_units},
           "units_unmatched_new": {s: lost_units[s][1] for s in lost_units},
           "units_split_in_new": sum(1 for r, (og, ng) in grp.items() if len(og) == 1 and len(ng) > 1)}
    return st, rep


def _tiles(locks: list[dict], n: int, m: int) -> bool:
    i = j = 0
    for lk in sorted(locks, key=lambda x: tuple(x["b"])):
        p, q, a, b = lk["b"]
        if (p, q) != (i, j):
            return False
        i, j = p + a, q + b
    return (i, j) == (n, m) and bool(locks)


def format_report(rep: dict, old_review: Path, out: Path) -> str:
    pc = lambda a, b: f"{a}/{b}" + (f" ({100 * a / b:.0f}%)" if b else "")  # noqa: E731
    L = [f"migrate tiết {rep['sec']}: {old_review} -> {out}",
         f"- locks mang được: {pc(rep['locks_kept'], rep['locks_total'])}",
         f"- sửa chữ (edits): {pc(rep['edits_kept'], rep['edits_total'])}; tách đơn vị: {pc(rep['splits_kept'], rep['splits_total'])}",
         f"- loại lỗi: {pc(rep['tags_kept'], rep['tags_total'])}; rác: {pc(rep['junk_kept'], rep['junk_total'])}; "
         f"tóm lược: {pc(rep['summary_kept'], rep['summary_total'])}",
         f"- reviewed: cũ {rep['reviewed_old']} -> mới {rep['reviewed_new']}"
         + ("" if rep["tiled"] else "; các lock chưa phủ hết tiết: mở trong UI rồi Lưu để sinh `beads`"),
         f"- đơn vị Việt cũ bị tách nhỏ ở bản mới: {rep['units_split_in_new']}"]
    for s in ("zh", "vi"):
        o, n = rep["units_unmatched_old"][s], rep["units_unmatched_new"][s]
        if o or n:
            L.append(f"- đơn vị {s} không khớp chữ: cũ {len(o)}, mới {len(n)}")
    if rep["dropped"]:
        L += ["", "Không mang được:"]
        L += [f"  - lock {d['lock']} {d['zh']} ↔ {d['vi']}: {d['reason']}" for d in rep["dropped"]]
    if rep["edits_lost"]:
        L += ["", "Sửa chữ không mang được: " + ", ".join(rep["edits_lost"])]
    return "\n".join(L)


def migrate(old_work: Path, old_review: Path, new_work: Path, out: Path, force: bool = False,
            report: Path | None = None) -> dict:
    old_review, out = Path(old_review), Path(out)
    if out.resolve() == old_review.resolve():
        raise SystemExit("lỗi: --out trùng file review cũ; không ghi đè bản cũ")
    if out.exists() and not force:
        raise SystemExit(f"lỗi: {out} đã tồn tại; dùng --force để ghi đè")
    old_st = json.loads(old_review.read_text(encoding="utf-8"))
    sec = old_st["sec"]
    ou = {u["id"]: u for u in read_jsonl(Path(old_work) / "02_units.jsonl")}
    nu = {u["id"]: u for u in read_jsonl(Path(new_work) / "02_units.jsonl")}
    st, rep = migrate_section(ou, old_st, nu, sec)
    st["migrated_from"] = str(old_review)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, out)
    text = format_report(rep, old_review, out)
    if report:
        Path(report).write_text(text + "\n", encoding="utf-8")
    print(text)
    return rep
