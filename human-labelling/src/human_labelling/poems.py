"""Review engine for poetry books: one poem per section, a grid of rows (the heading, then one per Hán verse) ×
(phiên âm, dịch nghĩa, dịch thơ) plus `other` (labels, signatures, stray rows). Reads auto-aligner's `02_units.jsonl` + `06_poem_rows.jsonl`.

Nothing is realigned: the reviewer moves, splits, joins and retypes lines. Every Vietnamese line stays somewhere
(a cell or `other`). A split or an added blank row inserts a whole grid row, so every column below moves down. Review state is `<review>/<sec>.json` (read by `auto-aligner export`), written only on
save; `gold.jsonl` holds the poems marked reviewed.
"""
from __future__ import annotations

import copy
import json
import os
import threading
from pathlib import Path

from .core import UserError, now

try:  # reading hints need auto-aligner (its Hán-Việt table); without it the grid works, just unmarked
    from . import poem_hints
except ImportError:
    poem_hints = None

LANES = ("pa", "dn", "dt")
OTHER = "khac"
FLAGS = ("", "MISSING", "OTHER")
MAX_LOG = 200
BODY = ("rows", "other", "edits", "made", "reviewed")  # what an operation can change (and undo restores)
HTML = Path(__file__).with_name("poems.html")


def _jsonl(path: Path) -> list[dict]:
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


class PoemEngine:
    html = HTML
    has_triage = False

    def __init__(self, book: str, work: Path, review: Path, reviewer: str):
        self.book, self.dir, self.reviewer = book, Path(review), reviewer
        self.units = {u["id"]: u for u in _jsonl(Path(work) / "02_units.jsonl")}
        self.base = {p["sec"]: p for p in _jsonl(Path(work) / "06_poem_rows.jsonl")}
        self.of_sec: dict[str, list[str]] = {sec: [] for sec in self.base}
        for uid, u in self.units.items():
            self.of_sec.setdefault(u["sec"], []).append(uid)
        # region pages of each poem, for the full images (01_lines covers rows that are not units too)
        found: dict[str, dict[str, set]] = {}
        lines = Path(work) / "01_lines.jsonl"
        for r in _jsonl(lines) if lines.exists() else []:
            found.setdefault(r["sec"], {"zh": set(), "vi": set()})[r["side"]].add(r["page"])
        self.pages = {sec: {s: sorted(v) for s, v in d.items()} for sec, d in found.items()}
        self.common = poem_hints.common_syllables(
            [u["text"] for u in self.units.values() if u.get("lane") in ("dn", "dt")]) if poem_hints else set()
        self.lock = threading.RLock()
        self.dirty: set[str] = set()
        self.state: dict[str, dict] = {}
        for sec in self.base:
            self.state[sec] = self._load(sec)

    # ---- persistence
    def path(self, sec: str) -> Path:
        return self.dir / f"{sec}.json"

    def _fresh(self, sec: str) -> dict:
        p = self.base[sec]
        rows = [{**copy.deepcopy(r), "flag": "", "note": ""} for r in p["rows"]]
        return {"book": self.book, "sec": sec, "reviewer": self.reviewer, "updated": None, "reviewed": False,
                "rows": rows, "other": list(p["other"]), "edits": {}, "made": {}, "log": []}

    def _load(self, sec: str) -> dict:
        p = self.path(sec)
        if not p.exists():
            return self._fresh(sec)
        st = json.loads(p.read_text(encoding="utf-8"))
        # the ids are only meaningful for the same prep run
        if st.get("units") != {u: self.units[u]["text"] for u in self.of_sec[sec]}:
            raise UserError(f"{p}: bài đã duyệt không còn khớp đơn vị (dữ liệu đã prep lại?)")
        st.setdefault("log", [])
        return st

    def save(self) -> list[str]:
        with self.lock:
            done = sorted(self.dirty)
            for sec in done:
                st = self.state[sec]
                st["updated"], st["reviewer"] = now(), self.reviewer
                st["units"] = {u: self.units[u]["text"] for u in self.of_sec[sec]}
                _write(self.path(sec), json.dumps(st, ensure_ascii=False, indent=1))
            self.dirty.clear()
            if done:
                self.export_gold()
            return done

    def reset(self) -> list[str]:
        with self.lock:
            done = sorted(self.dirty)
            for sec in done:
                self.state[sec] = self._load(sec)
            self.dirty.clear()
            return done

    def export_gold(self) -> Path:
        out = []
        for sec in sorted(self.state):
            st = self.state[sec]
            if not st["reviewed"]:
                continue
            for n, r in enumerate(st["rows"]):
                ids = r["zh"] + [x for k in LANES for x in r[k]]
                if not any(self._text(st, x) for x in ids) and not r["flag"] and not r["note"]:
                    continue
                out.append({"sec": sec, "row": n, "head": bool(r.get("head")), "dan": bool(r.get("dan")), **{k: r[k] for k in ("zh", *LANES)},
                            **{f"{k}_text": " ".join(filter(None, (self._text(st, x) for x in r[k]))) for k in ("zh", *LANES)},
                            "edited": any(x in st["edits"] for x in ids), "flag": r["flag"], "note": r["note"],
                            "reviewer": st["reviewer"], "ts": st["updated"]})
        path = self.dir / "gold.jsonl"
        _write(path, "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out))
        return path

    # ---- lines
    def _base_text(self, st: dict, uid: str) -> str:
        return st["made"][uid]["text"] if uid in st["made"] else self.units[uid]["text"]

    def _text(self, st: dict, uid: str) -> str:
        return st["edits"].get(uid, self._base_text(st, uid))

    def _origin(self, st: dict, uid: str) -> list[str]:
        return st["made"][uid]["from"] if uid in st["made"] else [uid]

    def _order(self, st: dict, uid: str) -> list[int]:
        """Reading order: the unit's position; the parts of a split line sort inside it."""
        return st["made"][uid]["order"] if uid in st["made"] else [self.units[uid]["sent"]]

    def _find(self, st: dict, uid: str) -> tuple[list[str], int | None, str]:
        """(the list holding the line, its row or None, its lane)."""
        if uid in st["other"]:
            return st["other"], None, OTHER
        for n, r in enumerate(st["rows"]):
            for lane in ("zh", *LANES):
                if uid in r[lane]:
                    return r[lane], n, lane
        raise UserError(f"không có dòng {uid}")

    def _insert(self, st: dict, cell: list[str], uid: str) -> None:
        at = next((k for k, x in enumerate(cell) if self._order(st, x) > self._order(st, uid)), len(cell))
        cell.insert(at, uid)

    # ---- operations
    def apply(self, sec: str, op: str, k=None, **args) -> dict:
        with self.lock:
            st = self.state[sec]
            if op == "undo":
                if not st["log"]:
                    raise UserError("không còn gì để hoàn tác")
                st.update(st["log"].pop()["before"])
                self.dirty.add(sec)
                return {"focus_id": None}
            fn = getattr(self, f"_op_{op}", None)
            if fn is None:
                raise UserError(f"thao tác không hợp lệ: {op}")
            work = copy.deepcopy({key: st[key] for key in BODY}) | {"sec": sec}
            focus = fn(work, k=k, **args)  # raises before anything is changed
            for r in work["rows"]:  # a blank line goes away once real text shares its cell
                for lane in ("zh", *LANES):
                    r[lane] = [x for x in r[lane] if self._text(work, x)] or r[lane]
            before = {key: st[key] for key in BODY}
            if all(work[key] == st[key] for key in BODY):
                return {"focus_id": focus}
            work["reviewed"] = False  # any change needs a new sign-off
            st["log"] = (st["log"] + [{"op": op, "ts": now(), "before": copy.deepcopy(before)}])[-MAX_LOG:]
            st.update({key: work[key] for key in BODY})
            self.dirty.add(sec)
            return {"focus_id": focus}

    def _op_move_row(self, st: dict, k=None, id: str = "", dir: int = 1) -> str:
        """Move a line one row up (with the lines above it in its cell) or down (with those below): the reading
        order of the lane is kept."""
        cell, row, lane = self._find(st, id)
        if lane not in LANES:
            raise UserError("chỉ chuyển hàng được dòng ở cột phiên âm / dịch nghĩa / dịch thơ")
        to = row + (1 if int(dir) > 0 else -1)
        if not 0 <= to < len(st["rows"]):
            raise UserError("đã ở hàng đầu / cuối bài")
        at = cell.index(id)
        target = st["rows"][to][lane]
        if int(dir) > 0:
            target[:0] = cell[at:]
            del cell[at:]
        else:
            target.extend(cell[:at + 1])
            del cell[:at + 1]
        return id

    def _op_move_lane(self, st: dict, k=None, id: str = "", lane: str = "", row: int | None = None) -> str:
        """Move a line to another column (same row) or to `other`. A line coming out of `other` goes to `row`,
        else next to the line of that column that precedes it in reading order."""
        if lane not in (*LANES, OTHER):
            raise UserError(f"cột không hợp lệ: {lane}")
        cell, at_row, old = self._find(st, id)
        if old == "zh":
            raise UserError("dòng chữ Hán không đổi cột được")
        if old == lane:
            return id
        cell.remove(id)
        if lane == OTHER:
            self._insert(st, st["other"], id)
            return id
        if row is None:
            row = at_row
        if row is None:
            before = [n for n, r in enumerate(st["rows"]) for x in r[lane] if self._order(st, x) < self._order(st, id)]
            row = max(before, default=0)
        if not 0 <= int(row) < len(st["rows"]):
            raise UserError("hàng không hợp lệ")
        self._insert(st, st["rows"][int(row)][lane], id)
        return id

    def _op_edit(self, st: dict, k=None, id: str = "", text: str = "") -> str:
        self._find(st, id)
        text = " ".join(str(text).split())
        if not text:
            raise UserError("dòng không được rỗng (muốn bỏ thì chuyển sang 'khác')")
        if text == self._base_text(st, id):
            st["edits"].pop(id, None)
        else:
            st["edits"][id] = text
        return id

    def _make(self, st: dict, uid: str, text: str, origin: list[str], order: list[int]) -> str:
        st["made"][uid] = {"text": text, "from": origin, "order": order}
        return uid

    def _op_split(self, st: dict, k=None, id: str = "", texts: list | None = None) -> str:
        cell, _, lane = self._find(st, id)
        parts = [" ".join(str(t).split()) for t in texts or []]
        if len(parts) != 2 or not all(parts):
            raise UserError("tách cần hai phần khác rỗng (đặt con trỏ giữa dòng)")
        changed = "".join("".join(parts).split()) != "".join(self._text(st, id).split())
        order, origin = self._order(st, id), self._origin(st, id)
        new = [self._make(st, id + s, t, origin, order + [n]) for n, (s, t) in enumerate(zip("ab", parts))]
        _, row, _ = self._find(st, id)
        at = cell.index(id)
        if changed or id in st["edits"]:  # text typed before the cut is kept and stays marked as edited
            st["edits"].update({x: st["made"][x]["text"] for x in new})
        st["edits"].pop(id, None)
        if row is None:  # `other` has no rows
            cell[at:at + 1] = new
        else:  # a new row under this one: the second part (and what followed it) opens it, other columns blank
            tail = new[1:] + cell[at + 1:]
            cell[at:] = new[:1]
            self._insert_row(st, row + 1)[lane] = tail
        return new[1]

    def _op_add_row(self, st: dict, k=None) -> str:
        """A whole blank row under row `k`; every column below moves down. Each cell gets a blank line to type into."""
        if k is None or not 0 <= int(k) < len(st["rows"]):
            raise UserError("chưa chọn hàng")
        row = self._insert_row(st, int(k) + 1)
        return next(iter(row["pa"] + row["zh"]), None)

    def _insert_row(self, st: dict, at: int) -> dict:
        """A new grid row at `at`, each cell holding a blank line to type into."""
        row = {"zh": [], "pa": [], "dn": [], "dt": [], "score": 1, "posterior": 0, "flag": "", "note": ""}
        if at < len(st["rows"]) and st["rows"][at].get("dan"):
            row["dan"] = True
        n = 1
        while any(x.endswith(f"r{n}") for x in st["made"]):
            n += 1
        for lane in ("zh", *LANES):
            side = "zh" if lane == "zh" else "vi"
            origin = next((u for u in self.of_sec[st["sec"]] if self.units[u]["side"] == side), None)
            if origin:
                row[lane] = [self._make(st, f"{origin}{lane}r{n}", "", [origin], self._order(st, origin) + [2, n])]
        st["rows"].insert(at, row)
        return row

    def _op_join(self, st: dict, k=None, id: str = "") -> str:
        """Join a line with the next one of the same cell (or of `other`)."""
        cell, _, _ = self._find(st, id)
        at = cell.index(id)
        if at + 1 >= len(cell):
            raise UserError("không có dòng sau trong cùng ô để nối")
        nxt = cell[at + 1]
        new = self._make(st, id + "j", f"{self._text(st, id)} {self._text(st, nxt)}".strip(),
                         self._origin(st, id) + [x for x in self._origin(st, nxt) if x not in self._origin(st, id)],
                         self._order(st, id))
        edited = id in st["edits"] or nxt in st["edits"]
        cell[at:at + 2] = [new]
        for x in (id, nxt):
            st["edits"].pop(x, None)
        if edited:  # keep the "edited by hand" mark
            st["edits"][new] = st["made"][new]["text"]
        return new

    def _op_flag(self, st: dict, k=None, flag: str = "", note: str = "") -> None:
        if flag not in FLAGS:
            raise UserError(f"nhãn không hợp lệ: {flag}")
        if k is None or not 0 <= int(k) < len(st["rows"]):
            raise UserError("chưa chọn hàng")
        st["rows"][int(k)].update(flag=flag, note=" ".join(str(note).split()))

    def set_reviewed(self, sec: str, value: bool) -> None:
        with self.lock:
            st = self.state[sec]
            if st["reviewed"] != value:
                st["reviewed"] = value
                self.dirty.add(sec)

    # ---- views
    def overview(self) -> list[dict]:
        return [{"sec": sec, "flags": self.base[sec]["flags"], "reviewed": st["reviewed"], "saved": self.path(sec).exists(),
                 "codes": self.base[sec]["src_items"], "n": len(st["rows"])} for sec, st in sorted(self.state.items())]

    def queue(self) -> list:
        return []

    def section_payload(self, sec: str) -> dict:
        with self.lock:
            st = self.state[sec]
            ids = st["other"] + [x for r in st["rows"] for k in ("zh", *LANES) for x in r[k]]
            lines = {}
            for uid in ids:
                srcs = [self.units[o] for o in self._origin(st, uid)]
                lines[uid] = {"text": self._text(st, uid), "orig": self._base_text(st, uid),
                              "edited": uid in st["edits"], "made": uid in st["made"], "side": srcs[0]["side"],
                              "lane_auto": "; ".join(u.get("lane_auto", "") for u in srcs if u.get("lane_auto")),
                              "kind": srcs[0].get("kind_ocr", ""), "code": srcs[0].get("code", ""),
                              "src": [s[:2] for u in srcs for s in u["src"]]}
            return {"sec": sec, "flags": self.base[sec]["flags"], "codes": self.base[sec]["src_items"],
                    "reviewed": st["reviewed"], "rows": st["rows"], "other": st["other"], "lines": lines,
                    "pages": self.pages.get(sec, {"zh": [], "vi": []}), "dirty": sorted(self.dirty),
                    "can_undo": bool(st["log"]),
                    "hints": poem_hints.row_hints(st["rows"], lambda uid: lines[uid]["text"], self.common)
                    if poem_hints else []}
