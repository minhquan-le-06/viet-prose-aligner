"""Review state + constrained re-alignment for the Han-Viet aligner.

A *lock* is a bead the reviewer fixed: (i, j, a, b) = zh[i:i+a] <-> vi[j:j+b] inside one section.
Locks are stored as hard constraints: both corners become `links` for `auto_aligner.align.run`, and every
candidate bead strictly inside a locked bead is removed, so the locked bead is the only way across its span
(it may have any shape, not only the HMM bead types). The remaining beads are re-aligned and re-scored.
"""
from __future__ import annotations

import difflib
import json
import math
import os
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from auto_aligner import align

from . import local

HUMAN_POST = 0.9
ERROR_TAGS = ["OMISSION", "ADDITION", "MISSING", "MISALIGN", "OTHER"]
MAX_LOG = 200


class UserError(Exception):
    """An edit that cannot be applied; message is shown to the reviewer."""


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# ---------------------------------------------------------------- pure alignment helpers

def _inside(bd, lk) -> bool:
    i, j, a, b = bd
    p, q, c, d = lk
    return i >= p and j >= q and i + a <= p + c and j + b <= q + d


def constrain(pot: dict, locks: list[tuple]) -> tuple[dict, list[tuple]]:
    """Potentials + links implied by the locks. Raises UserError when locks overlap or run backwards."""
    locks = sorted(locks)
    for x, y in zip(locks, locks[1:]):
        if x[0] + x[2] > y[0] or x[1] + x[3] > y[1]:
            raise UserError(f"locked beads overlap or cross: {x} / {y}")
    P = dict(pot)
    links = []
    for lk in locks:
        for bd in [bd for bd in P if _inside(bd, lk)]:
            del P[bd]
        P[lk] = 0.0
        links += [(lk[0], lk[1]), (lk[0] + lk[2], lk[1] + lk[3])]
    return P, sorted(set(links))


def realign(n: int, m: int, pot: dict, locks=()) -> tuple[list[tuple], dict]:
    """Path and posteriors with the locked beads forced. -> (beads, {bead: posterior})."""
    P, links = constrain(pot, list(locks))
    try:
        res = align.run(n, m, P, links=links)
    except ValueError as e:
        raise UserError("no alignment is consistent with these fixes (a fixed bead is too far "
                        "from the diagonal band or leaves a gap no bead type can cover)") from e
    return list(res["path"]), res["post"]


def lock_overlaps(old, new) -> bool:
    """True when the two (non-empty) beads share any part of the path."""
    return not (old[0] + old[2] <= new[0] and old[1] + old[3] <= new[1]
                or new[0] + new[2] <= old[0] and new[1] + new[3] <= old[1])


# ---------------------------------------------------------------- section data

class SecData:
    def __init__(self, sec: str, zids: list[str], vids: list[str], pot_fn: Callable[[], dict] | None):
        self.sec, self.zids, self.vids, self.pot_fn = sec, zids, vids, pot_fn
        self.n, self.m = len(zids), len(vids)
        self.zidx = {z: k for k, z in enumerate(zids)}
        self.vidx = {v: k for k, v in enumerate(vids)}

    def pot(self) -> dict:
        if self.pot_fn is None:
            raise UserError("scorer not available: re-aligning needs 04_signals.npz")
        return self.pot_fn()


def apply_splits(sd: SecData, splits: list[dict]) -> tuple[SecData, dict]:
    """Effective section after atom splits. Returns (section, maps) where maps = {'z': [...], 'v': [...]}
    give, for every ORIGINAL boundary index p, the effective index of the same boundary."""
    if not splits:
        return sd, {"z": list(range(sd.n + 1)), "v": list(range(sd.m + 1))}
    parts = {x["id"]: x["parts"] for x in splits}

    def leaves(i):
        return [y for p in parts[i] for y in leaves(p)] if i in parts else [i]

    def expand(ids):
        out, bm = [], []
        for i in ids:
            bm.append(len(out))
            out += leaves(i)
        bm.append(len(out))
        return out, bm

    z, bz = expand(sd.zids)
    v, bv = expand(sd.vids)

    def pot():
        P = sd.pot()
        out = {}
        for (i, j, a, b), x in P.items():
            out[(bz[i], bv[j], bz[i + a] - bz[i], bv[j + b] - bv[j])] = x
        return out
    return SecData(sd.sec, z, v, pot if sd.pot_fn else None), {"z": bz, "v": bv}


def bead_key(zh, vi) -> tuple:
    return tuple(zh), tuple(vi)


def _norm_join(side: str, texts: list[str]) -> str:
    return ("" if side == "zh" else " ").join(t for t in texts if t)


class Engine:
    """State of one review session. All public methods are thread-safe.

    Per-section review state: locks (fixed beads), edits {atom id: text}, splits (atom -> two parts),
    log (undo), reviewed. `edits`/`splits` are an overlay: 02_units is never rewritten.
    """

    def __init__(self, book: str, secs: dict[str, SecData], units: dict[str, dict], base_rows: list[dict],
                 review_dir: Path, reviewer: str, triage_rows: list[dict] | None = None, mt: dict | None = None, cpu=None):
        self.book, self.orig, self.units, self.mt = book, secs, units, mt or {}
        self.dir = Path(review_dir)
        self.reviewer = reviewer
        self.lock = threading.RLock()
        self.base: dict[str, list[dict]] = {}
        for r in base_rows:
            self.base.setdefault(r["sec"], []).append(r)
        self.triage: dict[str, dict[tuple, dict]] = {}
        self.has_triage = triage_rows is not None
        for r in triage_rows or []:
            self.triage.setdefault(r["sec"], {})[bead_key(r["zh"], r["vi"])] = r
        self.state: dict[str, dict] = {}
        self.secs: dict[str, SecData] = {}  # effective sections (after atom splits)
        self.cache: dict[str, list[dict]] = {}
        self._ov = None
        self.cpu = cpu  # callable(sec, overrides, atoms, stale_mt) -> {"pot", "model"} or None (fallback: local.py)
        self._cpu_cache: dict[str, tuple] = {}
        self.dir.mkdir(parents=True, exist_ok=True)
        for sec in secs:
            self.state[sec] = self._load(sec)
            self._rebuild(sec)
            self._check_locks(sec)

    # ---- texts
    def text(self, sec: str, uid: str) -> str:
        e = self.state[sec]["edits"]
        return e[uid] if uid in e else self.units[uid]["text"]

    def _root(self, sec: str, uid: str) -> str:
        parent = {p: sp["id"] for sp in self.state[sec]["splits"] for p in sp["parts"]}
        while uid in parent:
            uid = parent[uid]
        return uid

    def _unit(self, sec: str, uid: str) -> dict:
        return self.units[self._root(sec, uid)]

    def stale_zh(self, sec: str) -> set[str]:
        """Han atoms whose text changed (or that were split): their MT no longer matches."""
        st, out = self.state[sec], set()
        for uid, t in st["edits"].items():
            if uid.startswith("zh") and (uid not in self.units or self.units[uid]["text"] != t):
                out.add(uid)
        for sp in st["splits"]:
            if sp["id"].startswith("zh"):
                out.update(sp["parts"])
        return out

    def mt_of(self, sec: str, uid: str) -> str | None:
        return self.mt.get(self._root(sec, uid))

    def overlap(self):
        if self._ov is None:
            from auto_aligner import hanviet as hv
            self._ov = hv.Overlap([u["text"] for k, u in self.units.items() if u.get("side", k[:2]) == "vi"])
        return self._ov

    # ---- persistence
    def path(self, sec: str) -> Path:
        return self.dir / f"{sec}.json"

    def _load(self, sec: str) -> dict:
        p = self.path(sec)
        if p.exists():
            st = json.loads(p.read_text(encoding="utf-8"))
            for k, v in (("locks", []), ("log", []), ("reviewed", False), ("edits", {}), ("splits", [])):
                st.setdefault(k, v)
            return st
        return {"book": self.book, "sec": sec, "reviewer": self.reviewer, "updated": None, "reviewed": False,
                "locks": [], "edits": {}, "splits": [], "log": [], "beads": []}

    def _check_locks(self, sec: str) -> None:
        sd = self.secs[sec]
        for lk in self.state[sec]["locks"]:  # the ids are a sanity check against a re-prepped corpus
            i, j, a, b = lk["b"]
            if lk["zh"] != sd.zids[i:i + a] or lk["vi"] != sd.vids[j:j + b]:
                raise UserError(f"{self.path(sec)}: saved fix {lk['b']} no longer matches the units (corpus re-prepped?)")

    def _rebuild(self, sec: str) -> None:
        sd, _ = apply_splits(self.orig[sec], self.state[sec]["splits"])
        st = self.state[sec]
        if self.cpu and (st["edits"] or st["splits"]):
            sd = SecData(sec, sd.zids, sd.vids, lambda sec=sec: self._cpu_pot(sec)["pot"])
        self.secs[sec] = sd
        self.cache.pop(sec, None)

    def _cpu_pot(self, sec: str) -> dict:
        """auto_aligner.cpu potentials for the effective (edited/split) section, cached per overlay state."""
        st, sd = self.state[sec], self.secs[sec]
        key = json.dumps([st["edits"], st["splits"]], sort_keys=True, ensure_ascii=False)
        hit = self._cpu_cache.get(sec)
        if hit and hit[0] == key:
            return hit[1]
        def atoms(side, ids):
            out = []
            for x in ids:
                u = self._unit(sec, x)
                out.append({k: v for k, v in u.items() if k not in ("text",)} | {"id": x, "text": self.text(sec, x)})
            return out
        r = self.cpu(sec, dict(st["edits"]), {"zh": atoms("zh", sd.zids), "vi": atoms("vi", sd.vids)},
                     sorted(self.stale_zh(sec)))
        self._cpu_cache[sec] = (key, r)
        return r

    def _save(self, sec: str) -> None:
        st = self.state[sec]
        st["updated"] = now()
        st["reviewer"] = self.reviewer
        st["beads"] = [{k: b[k] for k in ("zh", "vi", "type", "posterior", "locked", "tag")} for b in self.cache[sec]]
        tmp = self.path(sec).with_suffix(".tmp")
        tmp.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")
        os.replace(tmp, self.path(sec))

    # ---- current beads
    def _decorate(self, sd: SecData, path, post) -> list[dict]:
        st = self.state[sd.sec]
        locked = {tuple(lk["b"]): lk for lk in st["locks"]}
        tri = self.triage.get(sd.sec, {}) if not st["locks"] else {}
        touched = set(st["edits"]) | {p for sp in st["splits"] for p in sp["parts"]}
        stale = self.stale_zh(sd.sec)
        ratio = None
        out = []
        for bd in path:
            i, j, a, b = bd
            zh, vi = sd.zids[i:i + a], sd.vids[j:j + b]
            p = float(post.get(bd, 1.0))
            lk = locked.get(bd)
            t = tri.get(bead_key(zh, vi))
            if lk:
                status = "done"
            elif t:
                status = t["status"]
            else:
                status = "auto" if p >= HUMAN_POST else "human"
            row = {"i": i, "j": j, "a": a, "b": b, "zh": zh, "vi": vi, "type": f"{a}-{b}",
                   "posterior": round(p, 4), "locked": lk is not None, "tag": (lk or {}).get("tag"),
                   "status": status, "region": (t or {}).get("region"), "judge": (t or {}).get("judge"), "semi_split": (t or {}).get("semi_split"),
                   "edited": bool(touched & set(zh + vi)), "mt_stale": bool(stale & set(zh)), "local": None}
            if row["edited"] and self.cpu:
                try:
                    r = self._cpu_pot(sd.sec)
                    lg = r["pot"].get(bd)
                    if lg is not None:
                        row["local"] = {"logit": round(lg, 3), "p": round(1 / (1 + math.exp(-lg)), 3),
                                        "model": r["model"].get(bd), "mt": not row["mt_stale"]}
                except UserError:
                    raise
                except Exception:
                    row["local"] = None
            if row["edited"] and row["local"] is None:
                if ratio is None:
                    ratio = local.section_ratio([self.text(sd.sec, x) for x in sd.zids],
                                                [self.text(sd.sec, x) for x in sd.vids])
                mts = None if row["mt_stale"] else [self.mt_of(sd.sec, x) or "" for x in zh]
                row["local"] = local.score([self.text(sd.sec, x) for x in zh], [self.text(sd.sec, x) for x in vi],
                                           mts, self.overlap(), ratio)
            out.append(row)
        return out

    def beads(self, sec: str) -> list[dict]:
        with self.lock:
            if sec not in self.cache:
                sd = self.secs[sec]
                locks = [tuple(lk["b"]) for lk in self.state[sec]["locks"]]
                if locks and self._tiles(sd, locks):  # fully fixed: no scorer needed
                    path, post = locks, {}
                elif locks:
                    path, post = realign(sd.n, sd.m, sd.pot(), locks)
                else:
                    path, post = self._base_path(sd)
                self.cache[sec] = self._decorate(sd, path, post)
            return self.cache[sec]

    @staticmethod
    def _tiles(sd: SecData, locks: list[tuple]) -> bool:
        i = j = 0
        for p, q, a, b in sorted(locks):
            if (p, q) != (i, j):
                return False
            i, j = p + a, q + b
        return (i, j) == (sd.n, sd.m)

    def _base_path(self, sd: SecData):
        path, post = [], {}
        i = j = 0
        for r in self.base.get(sd.sec, []):
            a, b = len(r["zh"]), len(r["vi"])
            bd = (i, j, a, b)
            if r["zh"] != sd.zids[i:i + a] or r["vi"] != sd.vids[j:j + b]:
                raise UserError(f"05_align rows of {sd.sec} do not tile the units")
            path.append(bd)
            post[bd] = r["posterior"]
            i, j = i + a, j + b
        if (i, j) != (sd.n, sd.m):
            raise UserError(f"05_align rows of {sd.sec} do not cover all units")
        return path, post

    # ---- edits
    def _snap(self, sec: str) -> dict:
        st = self.state[sec]
        return json.loads(json.dumps({k: st[k] for k in ("locks", "edits", "splits", "log", "reviewed")}))

    def _restore(self, sec: str, snap: dict) -> None:
        self.state[sec].update(json.loads(json.dumps(snap)))
        self._rebuild(sec)

    def apply(self, sec: str, op: str, k: int | None = None, **kw) -> dict:
        """Apply one edit; returns {'focus': bead index to show next}. Raises UserError (state unchanged)."""
        with self.lock:
            cur = self.beads(sec)
            st = self.state[sec]
            snap = self._snap(sec)
            try:
                if op == "undo":
                    if not st["log"]:
                        raise UserError("nothing to undo")
                    entry = st["log"].pop()
                    for x in ("locks", "edits", "splits"):
                        st[x] = entry["before"][x]
                    focus_at, reviewed = tuple(entry["at"]), entry.get("reviewed_before", False)
                    self._rebuild(sec)
                else:
                    if k is None or not 0 <= k < len(cur):
                        raise UserError("no such bead")
                    old_splits = json.loads(json.dumps(st["splits"]))
                    new, tag_for = self._new_beads(sec, cur, k, op, **kw)
                    self._reindex_locks(sec, old_splits)
                    st["locks"] = self._merge_locks(sec, st["locks"], new, tag_for, op)
                    focus_at, reviewed = (new[0][0], new[0][1]), op == "reviewed"
                    st["log"].append({"ts": now(), "reviewer": self.reviewer, "op": op, "k": k,
                                      "args": dict(kw), "at": list(focus_at), "reviewed_before": snap["reviewed"],
                                      "before": {x: snap[x] for x in ("locks", "edits", "splits")}})
                    del st["log"][:-MAX_LOG]
                st["reviewed"] = reviewed if op in ("undo", "reviewed") else False
                self.cache.pop(sec, None)
                nb = self.beads(sec)
            except Exception:
                self._restore(sec, snap)
                raise
            self._save(sec)
            focus = 0
            for x, b in enumerate(nb):
                if (b["i"], b["j"]) == focus_at and (b["a"] + b["b"]) > 0:
                    focus = x
                    if b["locked"]:
                        break
            return {"focus": focus}

    def _reindex_locks(self, sec: str, old_splits: list[dict]) -> None:
        """Atom splits shift boundary indices: recompute existing locks from their stored ids."""
        st = self.state[sec]
        if old_splits == st["splits"]:
            return
        old, _ = apply_splits(self.orig[sec], old_splits)
        new = self.secs[sec]
        parts = {sp["id"]: sp["parts"] for sp in st["splits"]}

        def first_leaf(uid):
            while uid in parts:
                uid = parts[uid][0]
            return uid

        zpos = {z: x for x, z in enumerate(new.zids)}
        vpos = {v: x for x, v in enumerate(new.vids)}
        oz = [zpos[first_leaf(u)] for u in old.zids] + [new.n]
        ov_ = [vpos[first_leaf(u)] for u in old.vids] + [new.m]
        for lk in st["locks"]:
            i, j, a, b = lk["b"]
            ni, nj, ne, nf = oz[i], ov_[j], oz[i + a], ov_[j + b]
            lk["b"] = [ni, nj, ne - ni, nf - nj]
            lk["zh"], lk["vi"] = new.zids[ni:ne], new.vids[nj:nf]

    def _new_beads(self, sec, cur, k, op, **kw):
        c = cur[k]
        i, j, a, b = c["i"], c["j"], c["a"], c["b"]
        if op == "accept":
            return [(i, j, a, b)], {(i, j, a, b): c["tag"]}
        if op == "tag":
            tag = kw.get("tag")
            if tag not in ERROR_TAGS + [None, ""]:
                raise UserError(f"unknown error type {tag!r}")
            return [(i, j, a, b)], {(i, j, a, b): tag or None}
        if op == "reviewed":
            rect = [(x["i"], x["j"], x["a"], x["b"]) for x in cur]
            return rect, {r: x["tag"] for r, x in zip(rect, cur)}
        if op == "edit":
            return self._edit(sec, cur, k, kw.get("zh"), kw.get("vi")), {}
        if op in ("merge", "shift"):
            if k + 1 >= len(cur):
                raise UserError("no next bead")
            n = cur[k + 1]
            i2, j2, a2, b2 = n["i"], n["j"], n["a"], n["b"]
            if op == "merge":
                return [(i, j, a + a2, b + b2)], {}
            side, d = kw.get("side"), int(kw.get("d", 0))
            if side not in ("zh", "vi") or d == 0:
                raise UserError("shift needs side zh|vi and d != 0")
            if kw.get("unit") == "sent":
                d = self._sentence_step(sec, c, n, side, d)
            da, db = (d, 0) if side == "zh" else (0, d)
            x, y = (i, j, a + da, b + db), (i2 + da, j2 + db, a2 - da, b2 - db)
            for bd in (x, y):
                if bd[2] < 0 or bd[3] < 0 or bd[2] + bd[3] == 0:
                    raise UserError(f"cannot move the {side} boundary: a bead would become empty")
            return [x, y], {}
        if op == "split":
            s, t = int(kw.get("s", -1)), int(kw.get("t", -1))
            if not (0 <= s <= a and 0 <= t <= b) or s + t == 0 or (a - s) + (b - t) == 0:
                raise UserError(f"split needs 0<=s<={a}, 0<=t<={b} with two non-empty parts")
            return [(i, j, s, t), (i + s, j + t, a - s, b - t)], {}
        raise UserError(f"unknown op {op!r}")

    def _sentence_step(self, sec, c, n, side, d) -> int:
        """Signed atom count covering one whole sentence by `sent` (one atom when units carry no `sent`)."""
        sent = lambda uid: self._unit(sec, uid).get("sent")
        ids = n[side] if d > 0 else c[side][::-1]
        if not ids:
            return d
        s0, cnt = sent(ids[0]), 1
        while s0 is not None and cnt < len(ids) and sent(ids[cnt]) == s0:
            cnt += 1
        return cnt if d > 0 else -cnt

    # ---- typing box
    def _edit(self, sec, cur, k, zh_new, vi_new):
        """Free-text edit of row k, plus boundary moves into/out of row k+1. Updates edits/splits; returns new beads."""
        c = cur[k]
        n = cur[k + 1] if k + 1 < len(cur) else None
        counts = {}
        for side, T in (("zh", zh_new), ("vi", vi_new)):
            A, B = list(c[side]), (list(n[side]) if n else [])
            counts[side] = (len(A), len(B), False) if T is None else self._edit_side(sec, side, A, B, T)
        (za, zb, zm), (va, vb, vm) = counts["zh"], counts["vi"]
        i, j = c["i"], c["j"]
        first = (i, j, za, va)
        if za + va == 0:
            raise UserError("the edit would leave the row empty")
        if not (zm or vm) or n is None:
            return [first]
        second = (i + za, j + va, zb, vb)
        if zb + vb == 0:
            raise UserError("the edit would leave the next row empty")
        return [first, second]

    def _edit_side(self, sec, side, A, B, T):
        """-> (atoms in row k, atoms in row k+1, boundary_moved). Mutates edits/splits (caller rolls back on error)."""
        st = self.state[sec]
        sep = "" if side == "zh" else " "
        T = T.strip()
        atoms = A + B
        texts = [self.text(sec, x) for x in atoms]
        old_a = sep.join(t for t in texts[:len(A)] if t)
        if T == old_a:
            return len(A), len(B), False
        P = sep.join(texts)
        if B and P.startswith(T):  # T is a prefix of both rows' text: the boundary moves to len(T)
            cut = len(T)
            row_a, row_b, pos = [], [], 0
            for uid, t in zip(atoms, texts):
                s0, e0 = pos, pos + len(t)
                pos = e0 + len(sep)
                if s0 >= cut:
                    row_b.append(uid)
                elif e0 <= cut:
                    row_a.append(uid)
                else:  # the cut falls inside this atom: split it
                    left, right = t[:cut - s0].rstrip(), t[cut - s0:].lstrip()
                    if left and right:
                        ida, idb = uid + "a", uid + "b"
                        st["splits"].append({"id": uid, "parts": [ida, idb]})
                        st["edits"][ida], st["edits"][idb] = left, right
                        row_a.append(ida)
                        row_b.append(idb)
                    elif left:
                        row_a.append(uid)
                    else:
                        row_b.append(uid)
            self._rebuild(sec)
            return len(row_a), len(row_b), True
        if not A:
            if not T:
                return 0, len(B), False
            raise UserError(f"this row has no {'Han' if side == 'zh' else 'Viet'} atom to type into")
        if len(A) == 1:
            st["edits"][A[0]] = T
            return 1, len(B), False
        ops = difflib.SequenceMatcher(None, old_a, T, autojunk=False).get_opcodes()

        def mp(p):  # position in the old row text -> position in T
            for tag, i1, i2, j1, j2 in ops:
                if i1 <= p <= i2:
                    if tag == "equal":
                        return j1 + (p - i1)
                    return j1 if p == i1 else j2 if p == i2 else j1 + round((p - i1) / (i2 - i1) * (j2 - j1))
            return len(T)
        pos = 0
        for uid, t in zip(A, texts[:len(A)]):
            s0, e0 = pos, pos + len(t)
            st["edits"][uid] = T[mp(s0):mp(e0)].strip()
            pos = e0 + len(sep)
        return len(A), len(B), False

    def _merge_locks(self, sec, old, new, tag_for, op):
        keep = [lk for lk in old if not any(lock_overlaps(tuple(lk["b"]), n) for n in new)]
        carry = {tuple(lk["b"]): lk for lk in old}
        sd = self.secs[sec]
        for n in new:
            i, j, a, b = n
            prev = carry.get(n)
            tag = tag_for[n] if n in tag_for else (prev or {}).get("tag")
            if op == "reviewed" and prev:
                keep.append(prev)
                continue
            keep.append({"b": list(n), "zh": sd.zids[i:i + a], "vi": sd.vids[j:j + b], "tag": tag,
                         "op": op, "by": self.reviewer, "ts": now()})
        keep.sort(key=lambda lk: tuple(lk["b"]))
        return keep

    def set_reviewed(self, sec: str, value: bool) -> None:
        with self.lock:
            if value:
                self.apply(sec, "reviewed", 0)
            else:
                self.state[sec]["reviewed"] = False
                self.beads(sec)
                self._save(sec)
            self.export_gold()

    # ---- views
    def section_payload(self, sec: str) -> dict:
        with self.lock:
            sd = self.secs[sec]
            stale = self.stale_zh(sec)
            edits = self.state[sec]["edits"]

            def u(ids, zh):
                out = []
                for x in ids:
                    o = self._unit(sec, x)
                    out.append({"id": x, "text": self.text(sec, x), "src": o.get("src", []), "para": o.get("para"),
                                "sent": o.get("sent"), "edited": x in edits,
                                "mt": self.mt_of(sec, x) if zh else None, "mt_stale": zh and x in stale})
                return out
            return {"sec": sec, "zh": u(sd.zids, True), "vi": u(sd.vids, False), "beads": self.beads(sec),
                    "reviewed": self.state[sec]["reviewed"], "undo": len(self.state[sec]["log"]),
                    "reviewer": self.reviewer}

    def overview(self) -> list[dict]:
        with self.lock:
            out = []
            for sec in self.secs:
                bs = self.beads(sec)
                out.append({"sec": sec, "beads": len(bs), "locked": sum(b["locked"] for b in bs),
                            "human": sum(b["status"] == "human" for b in bs),
                            "reviewed": self.state[sec]["reviewed"]})
            return out

    def queue(self) -> list[dict]:
        """Uncertain regions (runs of consecutive human beads), lowest posterior first."""
        with self.lock:
            regs = []
            for sec in self.secs:
                bs = self.beads(sec)
                run: list[int] = []

                def flush():
                    if run:
                        part = [bs[x] for x in run]
                        regs.append({"sec": sec, "start": run[0], "end": run[-1], "n": len(run),
                                     "min_post": min(p["posterior"] for p in part),
                                     "reasons": sorted({p["judge"]["label"] + ": " + p["judge"].get("reason", "")
                                                        for p in part if p["judge"] and p["judge"]["label"] != "ok"})[:2]})
                    run.clear()

                for x, b in enumerate(bs):
                    if b["status"] == "human" and not b["locked"]:
                        if run and (bs[run[-1]]["region"] != b["region"] or run[-1] != x - 1):
                            flush()
                        run.append(x)
                    else:
                        flush()
                flush()
            regs.sort(key=lambda r: (r["min_post"], r["sec"], r["start"]))
            return regs

    # ---- gold
    def export_gold(self) -> Path:
        """gold.jsonl: final beads (edit overlay applied) of every section marked fully reviewed."""
        with self.lock:
            out = self.dir / "gold.jsonl"
            lines = []
            for sec in self.secs:
                st = self.state[sec]
                if not st["reviewed"]:
                    continue
                for b in self.beads(sec):
                    lines.append(json.dumps({
                        "sec": sec, "type": b["type"], "zh": b["zh"], "vi": b["vi"],
                        "zh_text": _norm_join("zh", [self.text(sec, x) for x in b["zh"]]),
                        "vi_text": _norm_join("vi", [self.text(sec, x) for x in b["vi"]]),
                        "tag": b["tag"], "edited": b["edited"], "mt_stale": b["mt_stale"],
                        "posterior": b["posterior"], "reviewer": st["reviewer"], "ts": st["updated"]},
                        ensure_ascii=False))
            out.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
            return out
