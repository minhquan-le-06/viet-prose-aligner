"""Review state + constrained re-alignment for the Han-Viet aligner.

A *lock* is a bead the reviewer fixed: (i, j, a, b) = zh[i:i+a] <-> vi[j:j+b] inside one section.
Locks are stored as hard constraints: both corners become `links` for `auto_aligner.align.run`, and every
candidate bead strictly inside a locked bead is removed, so the locked bead is the only way across its span
(it may have any shape, not only the HMM bead types). The remaining beads are re-aligned and re-scored.
"""
from __future__ import annotations

import json
import os
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from auto_aligner import align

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


def bead_key(zh, vi) -> tuple:
    return tuple(zh), tuple(vi)


class Engine:
    """State of one review session. All public methods are thread-safe."""

    def __init__(self, book: str, secs: dict[str, SecData], units: dict[str, dict], base_rows: list[dict],
                 review_dir: Path, reviewer: str, triage_rows: list[dict] | None = None, mt: dict | None = None):
        self.book, self.secs, self.units, self.mt = book, secs, units, mt or {}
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
        self.cache: dict[str, list[dict]] = {}
        self.dir.mkdir(parents=True, exist_ok=True)
        for sec in secs:
            self.state[sec] = self._load(sec)

    # ---- persistence
    def path(self, sec: str) -> Path:
        return self.dir / f"{sec}.json"

    def _load(self, sec: str) -> dict:
        p = self.path(sec)
        if p.exists():
            st = json.loads(p.read_text(encoding="utf-8"))
            st.setdefault("locks", [])
            st.setdefault("log", [])
            st.setdefault("reviewed", False)
            sd = self.secs[sec]
            for lk in st["locks"]:  # the ids are a sanity check against a re-prepped corpus
                i, j, a, b = lk["b"]
                if lk["zh"] != sd.zids[i:i + a] or lk["vi"] != sd.vids[j:j + b]:
                    raise UserError(f"{p}: saved fix {lk['b']} no longer matches the units (corpus re-prepped?)")
            return st
        return {"book": self.book, "sec": sec, "reviewer": self.reviewer, "updated": None,
                "reviewed": False, "locks": [], "log": [], "beads": []}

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
            out.append({"i": i, "j": j, "a": a, "b": b, "zh": zh, "vi": vi, "type": f"{a}-{b}",
                        "posterior": round(p, 4), "locked": lk is not None, "tag": (lk or {}).get("tag"),
                        "status": status, "region": (t or {}).get("region"), "judge": (t or {}).get("judge")})
        return out

    def beads(self, sec: str) -> list[dict]:
        with self.lock:
            if sec not in self.cache:
                sd = self.secs[sec]
                locks = [tuple(lk["b"]) for lk in self.state[sec]["locks"]]
                if locks and self._tiles(sd, locks):  # fully fixed: no scorer needed
                    path, post = locks, {}
                elif locks:
                    path, post = realign(sd.n, sd.m, sd.pot(), [tuple(lk["b"]) for lk in self.state[sec]["locks"]])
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
    def apply(self, sec: str, op: str, k: int | None = None, **kw) -> dict:
        """Apply one edit; returns {'focus': bead index to show next}. Raises UserError (state unchanged)."""
        with self.lock:
            cur = self.beads(sec)
            st = self.state[sec]
            before = json.loads(json.dumps(st["locks"]))
            if op == "undo":
                if not st["log"]:
                    raise UserError("nothing to undo")
                entry = st["log"].pop()
                new_locks, focus_at = entry["before"], tuple(entry["at"])
                reviewed = entry.get("reviewed_before", False)
            else:
                if k is None or not 0 <= k < len(cur):
                    raise UserError("no such bead")
                new, tag_for = self._new_beads(cur, k, op, **kw)
                new_locks = self._merge_locks(sec, before, new, tag_for, op)
                focus_at = (new[0][0], new[0][1])
                reviewed = False if op != "reviewed" else True
            sd = self.secs[sec]
            old_cache, old_state = self.cache.pop(sec, None), json.loads(json.dumps(st))
            try:
                st["locks"] = new_locks
                if op != "undo":
                    st["log"].append({"ts": now(), "reviewer": self.reviewer, "op": op, "k": k,
                                      "args": {a: b for a, b in kw.items()}, "before": before,
                                      "at": list(focus_at), "reviewed_before": st["reviewed"]})
                    del st["log"][:-MAX_LOG]
                st["reviewed"] = reviewed if op in ("undo", "reviewed") else False
                nb = self.beads(sec)
            except Exception:
                self.state[sec].clear()
                self.state[sec].update(old_state)
                if old_cache is not None:
                    self.cache[sec] = old_cache
                raise
            self._save(sec)
            focus = next((x for x, b in enumerate(nb) if (b["i"], b["j"]) == focus_at and (b["a"] + b["b"]) > 0), 0)
            # zero-width beads can share a start point: prefer the one that is locked
            for x, b in enumerate(nb):
                if (b["i"], b["j"]) == focus_at and b["locked"]:
                    focus = x
                    break
            return {"focus": focus}

    def _new_beads(self, cur, k, op, **kw):
        c = cur[k]
        i, j, a, b = c["i"], c["j"], c["a"], c["b"]
        tag = None
        if op == "accept":
            return [(i, j, a, b)], {(i, j, a, b): c["tag"]}
        if op == "tag":
            tag = kw.get("tag")
            if tag not in ERROR_TAGS + [None, ""]:
                raise UserError(f"unknown error type {tag!r}")
            return [(i, j, a, b)], {(i, j, a, b): tag or None}
        if op == "reviewed":
            return [(x["i"], x["j"], x["a"], x["b"]) for x in cur], {(x["i"], x["j"], x["a"], x["b"]): x["tag"] for x in cur}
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
        if op == "reviewed":  # an already-locked bead keeps its record; others become accepted
            pass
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
            u = lambda ids: [{"id": x, "text": self.units[x]["text"], "src": self.units[x].get("src", []),
                              "para": self.units[x].get("para"), "mt": self.mt.get(x)} for x in ids]
            bs = self.beads(sec)
            return {"sec": sec, "zh": u(sd.zids), "vi": u(sd.vids), "beads": bs,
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
        """gold.jsonl: final beads of every section marked fully reviewed."""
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
                        "zh_text": "".join(self.units[x]["text"] for x in b["zh"]),
                        "vi_text": " ".join(self.units[x]["text"] for x in b["vi"]),
                        "tag": b["tag"], "posterior": b["posterior"], "reviewer": st["reviewer"],
                        "ts": st["updated"]}, ensure_ascii=False))
            out.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
            return out
