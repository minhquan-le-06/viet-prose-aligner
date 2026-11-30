"""Review state + constrained re-alignment for the Han-Viet aligner.

A *lock* is a bead the reviewer fixed: (i, j, a, b) = zh[i:i+a] <-> vi[j:j+b] inside one section.
Locks are stored as hard constraints: both corners become `links` for `auto_aligner.align.run`, and every
candidate bead strictly inside a locked bead is removed, so the locked bead is the only way across its span
(it may have any shape, not only the HMM bead types). The remaining beads are re-aligned and re-scored.
"""
from __future__ import annotations

import difflib
import hashlib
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
# books where a pipeline row that triage re-grouped (no matching triage row) is shown as `human`, not by posterior
FLAG_REGROUPED = {"tam-to-thuc-luc", "khoa-hu-luc"}
REGROUPED = {"label": "nhóm khác", "reason": "LLM đề xuất cách nhóm khác cho đoạn này"}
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
            raise UserError(f"các hàng đã khoá chồng lên nhau: {x} / {y}")
    P = dict(pot)
    links = []
    for lk in locks:
        if lk[2] or lk[3]:  # a blank row (0-0) is only a boundary: as a bead it would loop on one cell
            for bd in [bd for bd in P if _inside(bd, lk)]:
                del P[bd]
            P[lk] = 0.0
        links += [(lk[0], lk[1]), (lk[0] + lk[2], lk[1] + lk[3])]
    return P, sorted(set(links))


def realign(n: int, m: int, pot: dict, locks=(), **kw) -> tuple[list[tuple], dict]:
    """Path and posteriors with the locked beads forced. -> (beads, {bead: posterior})."""
    P, links = constrain(pot, list(locks))
    try:
        res = align.run(n, m, P, links=links, **kw)
    except ValueError as e:
        raise UserError("không gióng được với các sửa này (một hàng đã khoá lệch quá xa "
                        "đường chéo, hoặc để lại khoảng trống không kiểu hàng nào phủ được)") from e
    return list(res["path"]), res["post"]


def _box(P: dict, i0, j0, i1, j1) -> dict:
    return {(i - i0, j - j0, a, b): v for (i, j, a, b), v in P.items()
            if i >= i0 and j >= j0 and i + a <= i1 and j + b <= j1}


def local_realign(base: list[tuple], bpost: dict, locks: list[tuple], pot_fn, fixed=frozenset(), **kw):
    """Keep the `base` path (the pipeline's 05_align) and re-align only the smallest windows around the beads
    that conflict with a lock, anchored on base beads that do not. A window that cannot be aligned is widened
    (1, 2, 4 ... beads each side, finally the whole section). Null rows next to a conflict join its window
    (except `fixed` beads, e.g. the pipeline's swap rows). -> (path, posteriors, [window corner boxes])."""
    locks = sorted(locks)
    constrain({}, locks)  # overlapping / backwards locks raise UserError
    N = len(base)
    ivs = []
    for lk in locks:
        hit = [x for x, b in enumerate(base) if b != lk and lock_overlaps(b, lk)]
        if hit:
            ivs.append([hit[0], hit[-1]])
    absorb = lambda b: not (b[2] and b[3]) and b not in fixed  # noqa: E731
    for iv in ivs:  # a lock that shortens a bead leaves clauses a neighbouring 1-0 row (or 0-1 run) should get
        while iv[0] > 0 and absorb(base[iv[0] - 1]):
            iv[0] -= 1
        while iv[1] < N - 1 and absorb(base[iv[1] + 1]):
            iv[1] += 1
    ivs.sort()
    wins = []
    for s, e in ivs:
        if wins and s <= wins[-1][1]:
            wins[-1][1] = max(wins[-1][1], e)
        else:
            wins.append([s, e])
    if not wins:
        return list(base), dict(bpost), []
    end = lambda b: (b[0] + b[2], b[1] + b[3])  # noqa: E731
    done: list[tuple] = []  # (s, e, path, post) in base coordinates
    P = None
    x = 0
    while x < len(wins):
        s, e = wins[x]
        last_err = None
        for mg in (0, 1, 2, 4, 8, 16, None):
            S, E = (0, N - 1) if mg is None else (max(0, s - mg), min(N - 1, e + mg))
            y = x
            while y + 1 < len(wins) and wins[y + 1][0] <= E:
                E = max(E, wins[y + 1][1])
                y += 1
            prev = []
            while done and done[-1][1] >= S - (1 if mg else 0) and done[-1][0] <= E:
                S = min(S, done[-1][0])
                prev.append(done.pop())
            i0, j0 = base[S][0], base[S][1]
            i1, j1 = end(base[E])
            sub = [(p - i0, q - j0, c, d) for p, q, c, d in locks if p >= i0 and q >= j0 and p + c <= i1 and q + d <= j1]
            if P is None:
                P = pot_fn()
            try:
                Pc, links = constrain(_box(P, i0, j0, i1, j1), sub)
                res = align.run(i1 - i0, j1 - j0, Pc, links=links, **kw)
                done.append((S, E, [(p + i0, q + j0, c, d) for p, q, c, d in res["path"]],
                             {(p + i0, q + j0, c, d): v for (p, q, c, d), v in res["post"].items()}))
                x = y
                break
            except (ValueError, UserError) as ex:
                last_err = ex
                done.extend(prev[::-1])
                if mg is None:
                    raise UserError("không gióng được với các sửa này (một hàng đã khoá lệch quá xa "
                                    "đường chéo, hoặc để lại khoảng trống không kiểu hàng nào phủ được)") from ex
        x += 1
    path, post = [], dict(bpost)
    pos = 0
    for S, E, wp, wpost in sorted(done, key=lambda d: d[0]):
        path += base[pos:S] + wp
        post.update(wpost)
        pos = E + 1
    path += base[pos:]
    boxes = [(base[S][0], base[S][1], *end(base[E])) for S, E, *_ in sorted(done, key=lambda d: d[0])]
    return path, post, boxes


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
            raise UserError("chưa có bộ chấm điểm: gióng lại cần 04_signals.npz")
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


def _posmap(ops):
    """difflib opcodes (a -> b) as a position map: a position in a -> the matching position in b."""
    def mp(p):
        for tag, i1, i2, j1, j2 in ops:
            if i1 <= p <= i2:
                if tag == "equal":
                    return j1 + (p - i1)
                return j1 if p == i1 else j2 if p == i2 else j1 + round((p - i1) / (i2 - i1) * (j2 - j1))
        return ops[-1][4] if ops else 0
    return mp


def units_hash(units) -> str:
    """Fingerprint of the prepared corpus: review files only apply to the units they were made on."""
    rows = sorted((u["id"], u["text"]) for u in units)
    return hashlib.sha1(json.dumps(rows, ensure_ascii=False).encode()).hexdigest()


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
                 review_dir: Path, reviewer: str, triage_rows: list[dict] | None = None, mt: dict | None = None, cpu=None,
                 align_kw: dict | None = None):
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
        self.regrouped: set[tuple] = set()
        if book in FLAG_REGROUPED and self.has_triage:
            self.regrouped = {(r["sec"], bead_key(r["zh"], r["vi"])) for r in base_rows
                              if bead_key(r["zh"], r["vi"]) not in self.triage.get(r["sec"], {})}
        self.kind: dict[str, dict[tuple, dict]] = {}  # pipeline tags of 05_align rows (swap, vi_extra)
        for r in base_rows:
            if r.get("tag"):
                self.kind.setdefault(r["sec"], {})[bead_key(r["zh"], r["vi"])] = {
                    k: r[k] for k in ("tag", "swap", "swap_to", "jiaokanji") if r.get(k) is not None}
        self.state: dict[str, dict] = {}
        self.secs: dict[str, SecData] = {}  # effective sections (after atom splits)
        self.cache: dict[str, list[dict]] = {}
        self.maps: dict[str, dict] = {}
        self._ov = None
        self.align_kw = dict(align_kw or {})  # from <work>/scorer.json, only keys align.run accepts
        self.cpu = cpu  # callable(sec, overrides, atoms, stale_mt) -> {"pot", "model"} or None (fallback: local.py)
        self._cpu_cache: dict[str, tuple] = {}
        self.dirty: set[str] = set()  # sections changed since the last save (nothing is written until save())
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
                raise UserError(f"{self.path(sec)}: hàng đã sửa {lk['b']} không còn khớp đơn vị (dữ liệu đã prep lại?)")

    def _rebuild(self, sec: str) -> None:
        # Every edited/split atom lies inside a locked bead (edit, shift, merge, split, junk and resplit all
        # lock what they touch), and the hard links drop every other bead that touches such an atom. So the
        # fitted full-signal potentials (remapped through the splits) stay valid: no CPU re-scoring here.
        sd, maps = apply_splits(self.orig[sec], self.state[sec]["splits"])
        self.secs[sec] = sd
        self.maps[sec] = maps
        self.cache.pop(sec, None)

    def _cpu_local(self, sec: str, zh: list[str], vi: list[str]) -> tuple[float, str] | None:
        """auto_aligner.cpu logit of one edited bead, scored on the bead's own atoms (a tiny grid: fast).
        vi-anchor books are scored with the rows around it instead (CTX units each side): their model leans on the
        margin features, which are all 0 on a one-bead grid.
        -> (logit, model) or None when the bead falls outside the scorer's band."""
        stale = self.stale_zh(sec)
        key = (sec, tuple(zh), tuple(vi), tuple(self.text(sec, x) for x in zh + vi), tuple(sorted(stale & set(zh))))
        if key in self._cpu_cache:
            return self._cpu_cache[key]

        def atoms(ids):
            return [{k: v for k, v in self._unit(sec, x).items() if k != "text"} | {"id": x, "text": self.text(sec, x)}
                    for x in ids]
        if "zsent" in self._unit(sec, zh[0]):
            sd, CTX = self.secs[sec], 20
            i, j = sd.zids.index(zh[0]), sd.vids.index(vi[0])
            i0, j0 = max(0, i - CTX), max(0, j - CTX)
            zw, vw = sd.zids[i0:i + len(zh) + CTX], sd.vids[j0:j + len(vi) + CTX]
            key = key + (tuple(zw), tuple(vw), tuple(self.text(sec, x) for x in zw + vw))
            if key in self._cpu_cache:
                return self._cpu_cache[key]
            r = self.cpu(sec, {}, {"zh": atoms(zw), "vi": atoms(vw)}, sorted(stale & set(zw)))
            bd = (i - i0, j - j0, len(zh), len(vi))
        else:
            r = self.cpu(sec, {}, {"zh": atoms(zh), "vi": atoms(vi)}, sorted(stale & set(zh)))
            bd = (0, 0, len(zh), len(vi))
        out = (r["pot"][bd], r["model"].get(bd)) if bd in r["pot"] else None
        if len(self._cpu_cache) > 2000:
            self._cpu_cache.clear()
        self._cpu_cache[key] = out
        return out

    def _save(self, sec: str) -> None:
        st = self.state[sec]
        st["updated"] = now()
        st["reviewer"] = self.reviewer
        st["beads"] = [{k: b[k] for k in ("zh", "vi", "type", "posterior", "locked", "tag", "junk", "summary")} for b in self.cache[sec] if b["a"] + b["b"]]
        tmp = self.path(sec).with_suffix(".tmp")
        tmp.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")
        os.replace(tmp, self.path(sec))

    # ---- current beads
    def _decorate(self, sd: SecData, path, post) -> list[dict]:
        st = self.state[sd.sec]
        locked = {tuple(lk["b"]): lk for lk in st["locks"]}
        tri = self.triage.get(sd.sec, {})  # keyed by atom ids: only beads untouched by the review still match
        kinds = self.kind.get(sd.sec, {})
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
            elif (sd.sec, bead_key(zh, vi)) in self.regrouped:
                status, t = "human", {"judge": REGROUPED}
            else:
                status = "auto" if p >= HUMAN_POST else "human"
            row = {"i": i, "j": j, "a": a, "b": b, "zh": zh, "vi": vi, "type": f"{a}-{b}",
                   "posterior": round(p, 4), "locked": lk is not None, "tag": (lk or {}).get("tag"),
                   "status": status, "region": (t or {}).get("region"), "judge": (t or {}).get("judge"), "semi_split": (t or {}).get("semi_split"),
                   "edited": bool(touched & set(zh + vi)), "mt_stale": bool(stale & set(zh)), "local": None}
            row["junk"] = bool(lk and lk.get("junk"))
            kd = kinds.get(bead_key(zh, vi))
            row["kind"] = kd["tag"] if kd else None
            row["swap"] = kd.get("swap") if kd else None
            row["jiaokanji"] = kd.get("jiaokanji") if kd else None
            row["summary"] = bool(lk and lk.get("summary"))
            if row["edited"] and self.cpu and a and b:
                try:
                    hit = self._cpu_local(sd.sec, zh, vi)
                    if hit is not None:
                        lg, model = hit
                        row["local"] = {"logit": round(lg, 3), "p": round(1 / (1 + math.exp(-lg)), 3),
                                        "model": model, "mt": not row["mt_stale"]}
                except Exception:
                    row["local"] = None
            if row["edited"] and row["local"] is None and a and b:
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
                    bpath, bpost = self._base_eff(sec)
                    kinds = self.kind.get(sec, {})
                    fixed = {b for b in bpath if (kinds.get(bead_key(sd.zids[b[0]:b[0] + b[2]], sd.vids[b[1]:b[1] + b[3]]))
                                                  or {}).get("tag") == "swap"}
                    path, post, _ = local_realign(bpath, bpost, locks, sd.pot, fixed=fixed, **self.align_kw)
                else:
                    path, post = self._base_path(sd)
                blanks = [b for b in locks if not b[2] + b[3]]
                if blanks:  # a blank row sits before the row that starts where it does
                    path = sorted({*(b for b in path if b[2] + b[3]), *blanks},
                                  key=lambda b: (b[0], b[1], bool(b[2] + b[3])))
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

    def _base_eff(self, sec: str):
        """The 05_align path mapped onto the effective (atom-split) section."""
        path, post = self._base_path(self.orig[sec])
        mp = self.maps[sec]
        bz, bv = mp["z"], mp["v"]
        out, op = [], {}
        for (i, j, a, b) in path:
            nb = (bz[i], bv[j], bz[i + a] - bz[i], bv[j + b] - bv[j])
            out.append(nb)
            op[nb] = post[(i, j, a, b)]
        return out, op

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
                        raise UserError("không còn gì để hoàn tác")
                    entry = st["log"].pop()
                    for x in ("locks", "edits", "splits"):
                        st[x] = entry["before"][x]
                    focus_at, reviewed = tuple(entry["at"]), entry.get("reviewed_before", False)
                    self._rebuild(sec)
                else:
                    if k is None or not 0 <= k < len(cur):
                        raise UserError("không có hàng này")
                    old_splits = json.loads(json.dumps(st["splits"]))
                    empty = lambda x: not cur[x]["a"] + cur[x]["b"]  # noqa: E731
                    used = self._rows_used(cur, k, op, **kw)  # rows whose blank-ness this op consumes
                    gone = {(cur[x]["i"], cur[x]["j"]) for x in used if empty(x)}
                    if gone and (op in ("merge", "junk") and (empty(k) or op == "merge")):
                        # merging with / deleting a blank row only removes it
                        other = next((x for x in (*used, k - 1, k + 1) if 0 <= x < len(cur) and not empty(x)), k)
                        new, tag_for, fb = [], {}, (cur[other]["i"], cur[other]["j"], cur[other]["a"], cur[other]["b"])
                    else:
                        if op in ("accept", "tag", "junk", "split", "summary") and empty(k):
                            raise UserError("dòng trống: gõ chữ (e), đẩy câu vào, hoặc Backspace để bỏ")
                        if op == "reviewed":  # empty rows are not part of the result
                            cur = [r for r in cur if r["a"] + r["b"]]
                            gone = {(b[0], b[1]) for b in (lk["b"] for lk in st["locks"]) if not b[2] + b[3]}
                        new, tag_for = self._new_beads(sec, cur, k, op, **kw)
                        fb = tag_for.pop("_focus", None) or new[0]
                    self._reindex_locks(sec, old_splits)
                    if gone:  # positions are those before any new atom split
                        mp = self.maps[sec]
                        old_z, old_v = apply_splits(self.orig[sec], old_splits)[1].values()
                        gone = {(mp["z"][old_z.index(i)], mp["v"][old_v.index(j)]) for i, j in gone}
                        st["locks"] = [lk for lk in st["locks"]
                                       if lk["b"][2] + lk["b"][3] or (lk["b"][0], lk["b"][1]) not in gone]
                    st["locks"] = self._merge_locks(sec, st["locks"], new, tag_for, op)
                    focus_at, reviewed = (fb[0], fb[1]), op == "reviewed"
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
            self.dirty.add(sec)
            focus = 0
            if op != "undo" and not fb[2] + fb[3]:  # the new blank row itself
                return {"focus": next((x for x, b in enumerate(nb) if (b["i"], b["j"], b["a"] + b["b"]) == (*fb[:2], 0)), 0)}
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

    @staticmethod
    def _rows_used(cur, k, op, **kw) -> list[int]:
        if op in ("edit", "junk", "newrow"):
            rows = [k]
        elif op == "merge":
            rows = [k, k + 1]
        elif op == "move":
            rows = [k, k + int(kw.get("d", 0))]
        elif op == "resplit":
            rows = range(k, int(kw.get("k1", k)) + 1)
        elif op == "shift":
            rows = range(k, len(cur))
            rows = rows[:next((n for n, x in enumerate(rows) if n and cur[x]["a"] + cur[x]["b"]), len(rows)) + 1]
        else:
            rows = []
        return [x for x in rows if 0 <= x < len(cur)]

    def _newrow(self, sec, cur, k, side, texts, pos):
        """A new row under row k. side=None: an empty one. Otherwise row k is cut at character `pos` of the typed
        `side` text: what follows goes to the new row, the other side stays on row k."""
        c = cur[k]
        i, j, a, b = c["i"], c["j"], c["a"], c["b"]
        below = (i + a, j + b, 0, 0)
        if side is not None and side not in ("zh", "vi"):
            raise UserError("side phải là zh|vi")
        text = (texts.get(side) or "") if side else ""
        pos = max(0, min(len(text), pos))
        head, tail = text[:pos].strip(), text[pos:].strip()
        changed = [s for s in ("zh", "vi") if c[s] and texts.get(s) is not None]
        if not a + b:
            raise UserError("đã có dòng trống ở đây")
        per = {}
        for s in ("zh", "vi"):
            if s in changed:
                lines = [head, tail] if s == side else [texts[s], ""]
                per[s] = self._resplit_side(sec, s, list(c[s]), lines)
            else:
                if s == side and text.strip():
                    raise UserError("ô này chưa có đơn vị: gõ xong bấm Enter trước, rồi mới tách")
                per[s] = [list(c[s]), []]
        self._rebuild(sec)
        (z1, z2), (v1, v2) = per["zh"], per["vi"]
        first = (i, j, len(z1), len(v1))
        second = (i + len(z1), j + len(v1), len(z2), len(v2))
        if not second[2] + second[3]:  # nothing after the cursor: an empty row below
            below = (*second[:2], 0, 0)
            edited = self.state[sec]["edits"] and any(u in self.state[sec]["edits"] for u in z1 + v1)
            return ([first, below] if edited else [below]), {"_focus": below}
        # cursor at the very start of the only filled side: first is blank, i.e. the row is pushed down
        return [first, second], {"_focus": second}

    def _new_beads(self, sec, cur, k, op, **kw):
        c = cur[k]
        i, j, a, b = c["i"], c["j"], c["a"], c["b"]
        if op == "accept":
            return [(i, j, a, b)], {(i, j, a, b): c["tag"]}
        if op == "tag":
            tag = kw.get("tag")
            if tag not in ERROR_TAGS + [None, ""]:
                raise UserError(f"loại lỗi không hợp lệ {tag!r}")
            return [(i, j, a, b)], {(i, j, a, b): tag or None}
        if op == "reviewed":
            rect = [(x["i"], x["j"], x["a"], x["b"]) for x in cur]
            return rect, {r: x["tag"] for r, x in zip(rect, cur)}
        if op == "summary":  # "Việt tóm lược": toggles the label on rows k..k1 (the flag is set in _merge_locks)
            k1 = int(kw.get("k1", k))
            if not k <= k1 < len(cur):
                raise UserError("dải hàng không hợp lệ")
            rows = [(x["i"], x["j"], x["a"], x["b"]) for x in cur[k:k1 + 1]]
            return rows, {r: x["tag"] for r, x in zip(rows, cur[k:k1 + 1])}
        if op == "junk":  # toggles; the flag itself is set in _merge_locks
            return [(i, j, a, b)], {(i, j, a, b): c["tag"]}
        if op == "edit":
            return self._edit(sec, cur, k, kw.get("zh"), kw.get("vi"), bool(kw.get("flow", False))), {}
        if op == "newrow":
            return self._newrow(sec, cur, k, kw.get("side"), {"zh": kw.get("zh"), "vi": kw.get("vi")},
                                int(kw.get("pos", 0)))
        if op == "resplit":
            return self._resplit(sec, cur, k, int(kw.get("k1", k)), kw.get("zh_lines"), kw.get("vi_lines")), {}
        if op == "move":
            return self._move(sec, cur, k, kw.get("side"), int(kw.get("d", 0)), kw.get("unit") == "sent")
        if op in ("merge", "shift"):
            if k + 1 >= len(cur):
                raise UserError("không có hàng dưới")
            n = cur[k + 1]
            i2, j2, a2, b2 = n["i"], n["j"], n["a"], n["b"]
            if op == "merge":
                return [(i, j, a + a2, b + b2)], {}
            side, d = kw.get("side"), int(kw.get("d", 0))
            if side not in ("zh", "vi") or d == 0:
                raise UserError("shift needs side zh|vi and d != 0")
            key = "a" if side == "zh" else "b"
            m = k + 1
            if d > 0:  # pulling up: skip rows with nothing on this side (e.g. Việt-only rows) to the next unit
                while m + 1 < len(cur) and cur[m][key] == 0:
                    m += 1
                n = cur[m]
                i2, j2, a2, b2 = n["i"], n["j"], n["a"], n["b"]
            if kw.get("unit") == "sent":
                d = self._sentence_step(sec, c, n, side, d)
            da, db = (d, 0) if side == "zh" else (0, d)
            x, y = (i, j, a + da, b + db), (i2 + da, j2 + db, a2 - da, b2 - db)
            mids = [(r["i"] + da, r["j"] + db, r["a"], r["b"]) for r in cur[k + 1:m]]  # they hold none of the moved units
            if min(x[2], x[3], y[2], y[3]) < 0:
                where = "hàng này" if d < 0 else "các hàng dưới"
                raise UserError(f"không còn {'câu Hán' if side == 'zh' else 'vế Việt'} nào ở {where} để dời")
            # a row emptied by the move just disappears (its last unit went to the neighbour)
            return [bd for bd in (x, *mids, y) if bd[2] + bd[3]], {}
        if op == "split":
            s, t = int(kw.get("s", -1)), int(kw.get("t", -1))
            if not (0 <= s <= a and 0 <= t <= b) or s + t == 0 or (a - s) + (b - t) == 0:
                raise UserError(f"tách cần 0<=Hán<={a}, 0<=Việt<={b} và hai phần đều có chữ")
            return [(i, j, s, t), (i + s, j + t, a - s, b - t)], {}
        raise UserError(f"thao tác không hợp lệ {op!r}")

    def _move(self, sec, cur, k, side, d, sent):
        """Move the current row's first unit (d<0: up into row k-1) or last unit (d>0: down into row k+1) on one
        side; with sent=True the whole Việt sentence. A row left empty disappears; focus follows the moved unit."""
        if side not in ("zh", "vi") or d not in (-1, 1):
            raise UserError("move needs side zh|vi and d = -1|1")
        c, name = cur[k], "câu Hán" if side == "zh" else "vế Việt"
        if not c[side]:
            raise UserError(f"hàng này không có {name} nào để đẩy")
        t = k + d
        if not 0 <= t < len(cur):
            raise UserError("không có hàng " + ("trên" if d < 0 else "dưới"))
        cnt = abs(self._sentence_step(sec, c, c, side, -d)) if sent else 1
        da, db = (cnt, 0) if side == "zh" else (0, cnt)
        o = cur[t]
        if d < 0:
            x, y = (o["i"], o["j"], o["a"] + da, o["b"] + db), (c["i"] + da, c["j"] + db, c["a"] - da, c["b"] - db)
            fb = x
        else:
            x, y = (c["i"], c["j"], c["a"] - da, c["b"] - db), (o["i"] - da, o["j"] - db, o["a"] + da, o["b"] + db)
            fb = y
        return [bd for bd in (x, y) if bd[2] + bd[3]], {"_focus": fb}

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
    def _edit(self, sec, cur, k, zh_new, vi_new, flow=False):
        """Free-text edit of row k. With flow=True, text cut from the end of the row moves to row k+1 (and text
        typed from the start of row k+1 moves up): a boundary move. Updates edits/splits; returns new beads."""
        c = cur[k]
        n = cur[k + 1] if k + 1 < len(cur) else None
        typed = {"zh": zh_new, "vi": vi_new}
        for side in ("zh", "vi"):
            if typed[side] is not None and typed[side].strip() and not c[side]:
                other = "vi" if side == "zh" else "zh"
                return self._fill(sec, cur, k, side, typed[side], typed[other])
        counts = {}
        for side, T in (("zh", zh_new), ("vi", vi_new)):
            A, B = list(c[side]), (list(n[side]) if n else [])
            counts[side] = (len(A), len(B), False) if T is None else self._edit_side(sec, side, A, B, T, flow)
        (za, zb, zm), (va, vb, vm) = counts["zh"], counts["vi"]
        i, j = c["i"], c["j"]
        first = (i, j, za, va)
        if za + va == 0:
            raise UserError("sửa như vậy sẽ làm hàng này rỗng")
        if not (zm or vm) or n is None:
            return [first]
        second = (i + za, j + va, zb, vb)
        if zb + vb == 0:
            raise UserError("sửa như vậy sẽ làm hàng dưới rỗng")
        return [first, second]

    def _fill(self, sec, cur, k, side, T, T_other):
        """Text typed into a side that row k has no units on. If it is the tail of the row above or the head of
        the row below (same side), that text moves here; otherwise it is added as a new unit, split off the
        neighbouring unit (the source text has a gap there). Returns the new beads (rows k-1..k or k..k+1)."""
        c, other = cur[k], ("vi" if side == "zh" else "zh")
        if T_other is not None and c[other]:
            self._edit_side(sec, other, list(c[other]), [], T_other, flow=False)
        sep = "" if side == "zh" else " "
        norm = (lambda t: "".join(t.split())) if side == "zh" else (lambda t: " ".join(t.split()))
        T = norm(T)
        p = cur[k - 1] if k > 0 else None
        n = cur[k + 1] if k + 1 < len(cur) else None
        txt = lambda row: norm(sep.join(self.text(sec, x) for x in row[side]))  # noqa: E731

        def bead(row, ids_side, ids_other, start):  # start = (i, j) of the row
            cnt = {side: len(ids_side), other: len(ids_other)}
            return (start[0], start[1], cnt["zh"], cnt["vi"])

        def nxt(bd):
            return (bd[0] + bd[2], bd[1] + bd[3])
        st = self.state[sec]
        if p and p[side] and txt(p).endswith(T) and (side == "zh" or txt(p) == T or txt(p)[-len(T) - 1] == " "):
            keep, got = self._resplit_side(sec, side, list(p[side]), [txt(p)[:-len(T)].strip(), T])
            x = bead(p, keep, p[other], (p["i"], p["j"]))
            y = bead(c, got, c[other], nxt(x))
        elif n and n[side] and txt(n).startswith(T) and (side == "zh" or txt(n) == T or txt(n)[len(T)] == " "):
            got, rest = self._resplit_side(sec, side, list(n[side]), [T, txt(n)[len(T):].strip()])
            x = bead(c, got, c[other], (c["i"], c["j"]))
            y = bead(n, rest, n[other], nxt(x))
        elif p and p[side]:  # new unit after the row above's last one
            u = p[side][-1]
            st["splits"].append({"id": u, "parts": [u + "a", u + "b"]})
            st["edits"][u + "a"], st["edits"][u + "b"] = self.text(sec, u), T
            x = bead(p, p[side], p[other], (p["i"], p["j"]))
            y = bead(c, [u + "b"], c[other], nxt(x))
        elif n and n[side]:  # new unit before the row below's first one
            u = n[side][0]
            st["splits"].append({"id": u, "parts": [u + "a", u + "b"]})
            st["edits"][u + "a"], st["edits"][u + "b"] = T, self.text(sec, u)
            x = bead(c, [u + "a"], c[other], (c["i"], c["j"]))
            y = bead(n, n[side], n[other], nxt(x))
        else:
            raise UserError(f"không có đơn vị {'Hán' if side == 'zh' else 'Việt'} nào gần đó để gắn chữ mới vào")
        self._rebuild(sec)
        return [bd for bd in (x, y) if bd[2] + bd[3]]

    def _edit_side(self, sec, side, A, B, T, flow=True):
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
        if flow and B and P.startswith(T):  # T is a prefix of both rows' text: the boundary moves to len(T)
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
            raise UserError(f"hàng này không có đơn vị {'Hán' if side == 'zh' else 'Việt'} để gõ vào")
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
        pos, n = 0, len(A)
        for q, (uid, t) in enumerate(zip(A, texts[:n])):
            s0, e0 = pos, pos + len(t)
            # text typed before the first / after the last atom belongs to that atom
            st["edits"][uid] = T[0 if q == 0 else mp(s0):len(T) if q == n - 1 else mp(e0)].strip()
            pos = e0 + len(sep)
        return len(A), len(B), False

    # ---- multi-row editor
    def _resplit(self, sec, cur, k0, k1, zh_lines, vi_lines):
        """Rows k0..k1 retyped as lines (one line = one row). Line breaks become the new row boundaries
        (an atom cut by a break is split); changed text goes to the overlay. Returns the new beads."""
        if not 0 <= k0 <= k1 < len(cur):
            raise UserError("dải hàng không hợp lệ")
        if zh_lines is None and vi_lines is None:
            raise UserError("không có gì thay đổi")
        rows = cur[k0:k1 + 1]
        r = max(len(zh_lines or []), len(vi_lines or []))
        if zh_lines is None or vi_lines is None:
            r = max(r, len(rows))  # the untouched side keeps its rows; the other is padded with empty lines
        per = {}
        for side, lines in (("zh", zh_lines), ("vi", vi_lines)):
            atoms = [x for row in rows for x in row[side]]
            if lines is None:  # side not edited: keep the old rows, then empty rows
                old = [list(row[side]) for row in rows]
                per[side] = old + [[] for _ in range(r - len(old))]
                continue
            lines = [str(t) for t in lines] + [""] * (r - len(lines))
            per[side] = self._resplit_side(sec, side, atoms, lines)
        self._rebuild(sec)
        i, j = rows[0]["i"], rows[0]["j"]
        out = []
        for zs, vs in zip(per["zh"], per["vi"]):
            if not zs and not vs:
                continue  # a line left empty on both sides: no row
            out.append((i, j, len(zs), len(vs)))
            i, j = i + len(zs), j + len(vs)
        if not out:
            raise UserError("sửa như vậy sẽ không còn hàng nào")
        return out

    def _resplit_side(self, sec, side, atoms, lines):
        """-> one atom-id list per line. Mutates edits/splits (caller rolls back on error)."""
        st = self.state[sec]
        sep = "" if side == "zh" else " "
        lines = [" ".join(t.split()) if side == "vi" else "".join(t.split()) for t in lines]
        texts = [self.text(sec, x) for x in atoms]
        P = sep.join(texts)
        N = sep.join(lines)
        if not atoms:
            if N.strip():
                raise UserError(f"các hàng này không có đơn vị {'Hán' if side == 'zh' else 'Việt'} để gõ vào")
            return [[] for _ in lines]
        fwd = difflib.SequenceMatcher(None, P, N, autojunk=False).get_opcodes()
        bwd = difflib.SequenceMatcher(None, N, P, autojunk=False).get_opcodes()
        to_new, to_old = _posmap(fwd), _posmap(bwd)
        # line t covers N[ls[t]:le[t]]; its break maps to old position cut[t]
        ls, le, pos = [], [], 0
        for t in lines:
            ls.append(pos)
            le.append(pos + len(t))
            pos += len(t) + len(sep)
        cuts = [to_old(le[t]) for t in range(len(lines) - 1)]
        cuts = [max(0, min(len(P), c)) for c in cuts]
        for a, b in zip(cuts, cuts[1:]):
            if b < a:
                raise UserError("các chỗ xuống dòng bị đảo thứ tự so với chữ cũ")
        bounds = [0] + cuts + [len(P)]
        out = [[] for _ in lines]
        pos = 0
        for uid, t in zip(atoms, texts):
            s0, e0 = pos, pos + len(t)
            pos = e0 + len(sep)
            inner = [c for c in cuts if s0 < c < e0]
            edges = [s0] + inner + [e0]
            pieces = list(zip(edges, edges[1:]))
            ids = [uid] if len(pieces) == 1 else [uid + chr(ord("a") + n) for n in range(len(pieces))]
            if len(pieces) > 1:
                st["splits"].append({"id": uid, "parts": ids})
            for pid, (x, y) in zip(ids, pieces):
                mid = (x + y) / 2 if y > x else x
                ln = next((q for q in range(len(lines)) if bounds[q] <= mid < bounds[q + 1] or
                           (q == len(lines) - 1 and mid >= bounds[q])), len(lines) - 1)
                if y == x and t == "":  # empty atom: keep it with the line its position falls in
                    ln = next((q for q in range(len(lines)) if bounds[q] <= x <= bounds[q + 1]), len(lines) - 1)
                a2, b2 = to_new(x), to_new(y)
                a2, b2 = max(ls[ln], min(a2, le[ln])), max(ls[ln], min(b2, le[ln]))
                new_t = N[a2:b2].strip()
                if len(pieces) > 1 or new_t != t:
                    st["edits"][pid] = new_t
                out[ln].append(pid)
        for q, t in enumerate(lines):
            if t.strip() and not out[q]:
                raise UserError(f"dòng {q + 1} ({'Hán' if side == 'zh' else 'Việt'}) không khớp chữ cũ nào: "
                                "hãy dời chữ giữa các dòng, đừng gõ cả dòng mới")
        return out

    def _merge_locks(self, sec, old, new, tag_for, op):
        """New lock list: `old` minus the locks that overlap `new`, plus `new`. The junk flag survives only
        on an unchanged bead; op "junk" toggles it."""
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
            junk = bool((prev or {}).get("junk"))
            lk = {"b": list(n), "zh": sd.zids[i:i + a], "vi": sd.vids[j:j + b], "tag": tag,
                  "op": op, "by": self.reviewer, "ts": now()}
            if junk != (op == "junk"):
                lk["junk"] = True
            summ = (not all((carry.get(x) or {}).get("summary") for x in new)) if op == "summary"                 else bool((prev or {}).get("summary"))
            if summ:
                lk["summary"] = True
            keep.append(lk)
        keep = list({tuple(lk["b"]): lk for lk in keep}.values())
        keep.sort(key=lambda lk: tuple(lk["b"]))
        return keep

    def set_reviewed(self, sec: str, value: bool) -> None:
        with self.lock:
            if value:
                self.apply(sec, "reviewed", 0)
            else:
                self.state[sec]["reviewed"] = False
                self.dirty.add(sec)

    # ---- explicit save / reset to the last save
    def save(self) -> list[str]:
        """Write every changed section and re-export gold.jsonl; returns the sections written."""
        with self.lock:
            done = sorted(self.dirty)
            for sec in done:
                self.beads(sec)
                self._save(sec)
            self.dirty.clear()
            self.export_gold()
            return done

    def reset(self) -> list[str]:
        """Drop every unsaved change: reload the changed sections from their review files."""
        with self.lock:
            done = sorted(self.dirty)
            for sec in done:
                self.state[sec] = self._load(sec)
                self._rebuild(sec)
            self.dirty.clear()
            return done

    def export_result(self, path: Path, part: str | None = None) -> dict:
        """Save, then write the one file a reviewer sends back: every saved section state of this session."""
        with self.lock:
            self.save()
            files = {s: json.loads(self.path(s).read_text(encoding="utf-8")) for s in self.secs if self.path(s).exists()}
            out = {"format": "human-labelling-result", "book": self.book, "part": part, "reviewer": self.reviewer,
                   "exported": now(), "units_sha1": units_hash(self.units.values()), "assigned": list(self.secs),
                   "reviewed": [s for s in self.secs if self.state[s]["reviewed"]], "sections": files}
            path = Path(path)
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
            os.replace(tmp, path)
            return {"path": str(path.resolve()), "reviewed": len(out["reviewed"]), "assigned": len(out["assigned"]),
                    "todo": [s for s in self.secs if not self.state[s]["reviewed"]]}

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
                                "mt": self.mt_of(sec, x) if zh else None, "mt_stale": zh and x in stale, "pa": o.get("pa")})
                return out
            anchor = "vi" if sd.zids and "zsent" in self._unit(sec, sd.zids[0]) else "zh"  # which side leads a row
            return {"sec": sec, "anchor": anchor, "zh": u(sd.zids, True), "vi": u(sd.vids, False), "beads": self.beads(sec),
                    "reviewed": self.state[sec]["reviewed"], "undo": len(self.state[sec]["log"]),
                    "dirty": sorted(self.dirty),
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
                    if not b["a"] + b["b"]:
                        continue
                    lines.append(json.dumps({
                        "sec": sec, "type": b["type"], "zh": b["zh"], "vi": b["vi"],
                        "zh_text": _norm_join("zh", [self.text(sec, x) for x in b["zh"]]),
                        "vi_text": _norm_join("vi", [self.text(sec, x) for x in b["vi"]]),
                        "tag": b["tag"], "junk": b["junk"], "summary": b["summary"], "edited": b["edited"], "mt_stale": b["mt_stale"],
                        "posterior": b["posterior"], "reviewer": st["reviewer"], "ts": st["updated"]},
                        ensure_ascii=False))
            out.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
            return out
