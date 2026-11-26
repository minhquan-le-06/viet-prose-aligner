"""Data, sidecar state and export of the review UI. Standard library only (no Pillow, no cli import)."""

from __future__ import annotations

import json
import os
import shutil
import tempfile
import threading
from datetime import datetime
from pathlib import Path

PUNCT_FLAGS = ("marker_removed", "marker_suspect", "punct_voted", "punct_disagree", "punct_added",
               "punct_fixed", "punct_single", "punct_sparse", "quote_unbalanced", "note_marked")
CHAR_FLAGS = ("char_", "row_", "layout_", "suspect_item")      # poem regions have no punctuation review
MUST_CHAR = ("char_disagree", "char_extra", "punct_sparse")      # char_voted / char_inserted / char_glossary: glance only
STATE_NAME = "review_state.json"
REVIEWED = "reviewed"
CONTEXT = 2          # lines shown before and after a flagged line when the context switch is on


def flag_type(flags: list[str]) -> str:
    char = any(f.startswith(CHAR_FLAGS) for f in flags)
    punct = any(not f.startswith(CHAR_FLAGS) for f in flags)
    return "both" if char and punct else "char" if char else "punct"


def key_of(page: int, idx: int) -> str:
    return f"{page}:{idx}"


def load_lines(out: Path) -> list[dict]:
    p = out / "lines.jsonl"
    if not p.exists():
        raise FileNotFoundError(f"{p} not found; run `python -X utf8 -m ocr_zh.cli export ...` first (see README)")
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def load_reviews(folder: Path) -> dict[str, dict]:
    """Finished corrections of every review/*.json, key page:idx → item. Two people on one line: the later `at` wins."""
    items: dict[str, dict] = {}
    for f in sorted(Path(folder).glob("*.json")):
        for k, s in json.loads(f.read_text(encoding="utf-8")).get("items", {}).items():
            if s.get("done") and (k not in items or s["at"] >= items[k]["at"]):
                items[k] = {**s, "file": f.name}
    return items


def apply_reviews(pages: dict[int, list[dict]], folder: Path) -> tuple[int, list[str]]:
    """Put the finished corrections of review/*.json into freshly merged pages (page → lines, idx = list index).

    A line whose machine text is not the one that was reviewed (`orig`) is left as it is and reported:
    the readers or the rules changed after the review. Returns (lines corrected, conflicts as page\\tidx\\tfile)."""
    done, conflicts = 0, []
    for k, s in load_reviews(folder).items():
        page, idx = (int(x) for x in k.split(":"))
        lines = pages.get(page)
        if lines is None or idx >= len(lines):
            continue
        ln = lines[idx]
        if ln["text"] == s["text"] and ln.get("flags") == [REVIEWED]:
            continue
        if ln["text"] not in (s["orig"], s["text"]):
            conflicts.append(f"{page}\t{idx}\t{s['file']}\t{ln['text']}\t{s['text']}")
            continue
        ln["text"], ln["flags"], ln["edits"] = s["text"], [REVIEWED], []
        done += 1
    return done, conflicts


def page_rows(lines: list[dict]) -> list[str]:
    """Same text page format as ocr_zh.cli.page_rows: `# ` headings, blank row before a paragraph start."""
    rows: list[str] = []
    for ln in lines:
        if ln["kind"] in ("heading", "title_zh"):
            rows.append("# " + ln["text"])
        elif ln["kind"] in ("body", "poem_zh"):
            if ln.get("para") and rows:
                rows.append("")
            rows.append(ln["text"])
        elif ln["kind"] == "ann_zh":
            rows.append(ln["text"])
    first = next((ln for ln in lines if ln["kind"] in ("body", "heading", "title_zh", "poem_zh")), {})
    if rows and first.get("para"):
        rows.insert(0, "")
    return rows


def reading_order(lines: list[dict]) -> list[dict]:
    """Every line of one page (any kind) in reading order: horizontal lines (the running title on top) first,
    top to bottom, then the vertical columns right to left, each column's pieces top to bottom."""
    def horiz(ln):
        x0, y0, x1, y1 = ln["box"]
        return (x1 - x0) > (y1 - y0)
    flat = sorted((l for l in lines if horiz(l)), key=lambda l: (l["box"][1], -l["box"][2]))
    cols = sorted((l for l in lines if not horiz(l)), key=lambda l: (-round((l["box"][0] + l["box"][2]) / 2), l["box"][1]))
    return flat + cols


class Review:
    def __init__(self, out: Path, work: Path, state: Path | None = None):
        """state: where the corrections are kept. Default out/review_state.json (not in git); a collaborator
        passes review/<book>/<name>.json, which is committed and applied again by `ocr-zh export --reviews review/<book>`."""
        self.out, self.work = Path(out), Path(work)
        self.lines = load_lines(self.out)
        self.by_key = {key_of(l["page"], l["idx"]): l for l in self.lines}
        self.order: list[str] = []                         # every key, page by page in reading order
        self.near: dict[str, tuple[list[str], list[str]]] = {}   # key -> (CONTEXT keys before, CONTEXT keys after)
        pages: dict[int, list[dict]] = {}
        for ln in self.lines:
            pages.setdefault(ln["page"], []).append(ln)
        for p in sorted(pages):
            keys = [key_of(l["page"], l["idx"]) for l in reading_order(pages[p])]
            for i, k in enumerate(keys):
                self.near[k] = (keys[max(0, i - CONTEXT):i], keys[i + 1:i + 1 + CONTEXT])
            self.order += keys
        self.path = Path(state) if state else self.out / STATE_NAME
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.lock = threading.Lock()
        self.state = self._load()

    # ---- state file ----
    def _load(self) -> dict:
        if self.path.exists():
            return json.loads(self.path.read_text(encoding="utf-8"))
        return {"items": {}}

    def _write(self) -> None:
        fd, tmp = tempfile.mkstemp(dir=self.path.parent, suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            json.dump(self.state, f, ensure_ascii=False, indent=1, sort_keys=True)
        os.replace(tmp, self.path)

    # ---- queries ----
    def _eff(self, ln: dict, s: dict | None) -> tuple[list[str], list[dict]]:
        """Flags and edits as they were when the line was flagged (kept in the state once applied)."""
        if s:
            return s["flags"], s["edits"]
        return [f for f in ln["flags"] if f != REVIEWED], ln["edits"]

    def _anchor(self, ln: dict) -> bool:
        """A line of the review list: a flagged (or already reviewed) body/heading line. A context line that was
        corrected keeps no flags (its state has flags []), so it stays a context line."""
        if ln["kind"] not in ("body", "heading", "title_zh", "ann_zh", "poem_zh"):
            return False
        s = self.state["items"].get(key_of(ln["page"], ln["idx"]))
        return bool(s["flags"]) if s else bool(ln["flags"])

    def _row(self, k: str, ctx: bool, anchors: list[str]) -> dict:
        ln, s = self.by_key[k], self.state["items"].get(k)
        flags, _ = self._eff(ln, s)
        applied_elsewhere = not s and REVIEWED in ln["flags"]
        return {"key": k, "page": ln["page"], "source_page": ln.get("source_page", ln["page"]),
                "item_id": ln.get("item_id"), "idx": ln["idx"], "kind": ln["kind"], "ctx": ctx, "anchors": anchors,
                "type": flag_type(flags) if flags else "reviewed",
                "flags": flags, "must": any(f in MUST_CHAR or f.startswith(("row_", "layout_", "suspect_item")) for f in flags),
                "text": ln["text"], "saved": s["text"] if s else None,
                "done": bool(s and s["done"]) or applied_elsewhere,
                "applied": bool(s and s.get("applied")) or applied_elsewhere,
                "by": s["by"] if s else "", "at": s["at"] if s else ""}

    def items(self, every: bool = False) -> list[dict]:
        """The flagged lines and, marked `ctx`, the CONTEXT lines of any kind before and after each of them on the
        same page, in reading order. `anchors` of a context line: the flagged lines it is shown for.
        every: the other lines too (`ctx` with no anchors), for a review of the whole book."""
        anchor = {k for k in self.order if self._anchor(self.by_key[k])}
        rows = []
        for k in self.order:
            if k in anchor:
                rows.append(self._row(k, False, []))
            else:
                b, a = self.near[k]
                around = [x for x in b + a if x in anchor]
                if around or every:
                    rows.append(self._row(k, True, around))
        return rows

    def detail(self, key: str) -> dict | None:
        ln = self.by_key.get(key)
        if ln is None:
            return None
        s = self.state["items"].get(key)
        flags, edits = self._eff(ln, s)
        return {"key": key, "page": ln["page"], "source_page": ln.get("source_page", ln["page"]),
                "item_id": ln.get("item_id"), "idx": ln["idx"], "kind": ln["kind"], "box": ln["box"],
                "flags": flags, "edits": edits, "merged": ln.get("merged", ""),
                "orig": s["orig"] if s else ln["text"], "text": s["text"] if s else ln["text"],
                "done": bool(s and s["done"]), "applied": bool(s and s.get("applied")),
                "by": s["by"] if s else "", "at": s["at"] if s else "",
                "anchor": self._anchor(ln),
                "before": [self._near(k) for k in self.near[key][0]],
                "after": [self._near(k) for k in self.near[key][1]]}

    def _near(self, k: str) -> dict:
        ln, s = self.by_key[k], self.state["items"].get(k)
        return {"key": k, "page": ln["page"], "source_page": ln.get("source_page", ln["page"]),
                "item_id": ln.get("item_id"), "idx": ln["idx"], "kind": ln["kind"], "box": ln["box"],
                "text": s["text"] if s else ln["text"], "flagged": self._anchor(ln),
                "done": bool(s and s["done"]) or (not s and REVIEWED in ln["flags"])}

    # ---- mutation ----
    def save(self, key: str, text: str | None, done: bool, who: str) -> bool:
        ln = self.by_key.get(key)
        if ln is None:
            return False
        with self.lock:
            old = self.state["items"].get(key)
            if text is None:                      # reset to the original reading
                if old and old.get("applied"):    # already written into lines.jsonl: keep the record, apply again to undo
                    old.update(text=old["orig"], done=False, applied=False, base=ln["text"])
                else:
                    self.state["items"].pop(key, None)
            else:
                flags, edits = self._eff(ln, old)
                self.state["items"][key] = {
                    "page": ln["page"], "idx": ln["idx"], "orig": old["orig"] if old else ln["text"],
                    "base": ln["text"], "text": text.replace("\n", ""), "flags": flags, "edits": edits,
                    "done": bool(done), "applied": False, "by": who or "?",
                    "at": datetime.now().isoformat(timespec="seconds")}
            self._write()
        return True

    def apply(self) -> dict:
        """Write the finished corrections into lines.jsonl, review_flags.tsv and text/han_NNNN.txt (like `ocr-vi` Apply).

        A corrected line loses its flags and gets `reviewed`. lines.jsonl is copied to lines.jsonl.bak first. A line
        whose text changed under the review (a new export) is a conflict and is left alone."""
        with self.lock:
            applied, conflicts, pages = 0, [], set()
            for k, s in self.state["items"].items():
                ln = self.by_key.get(k)
                if ln is None or s.get("applied") or not (s["done"] or s["text"] == s["orig"] != ln["text"]):
                    continue
                if ln["text"] != s["base"]:
                    conflicts.append(k)
                    continue
                if s["text"] != ln["text"] or ln["flags"] != [REVIEWED]:
                    ln["text"], ln["flags"] = s["text"], [REVIEWED]
                    ln["edits"] = []
                    pages.add(ln["page"])
                s["applied"], s["base"] = True, s["text"]
                applied += 1
            if applied:
                self._write_lines(pages)
            self._write()
        left = sum(1 for i in self.items() if not i["ctx"] and i["flags"] and not i["done"])
        return {"applied": applied, "conflicts": conflicts, "left": left}

    def _write_lines(self, pages: set[int]) -> None:
        src = self.out / "lines.jsonl"
        bak = self.out / "lines.jsonl.bak"
        if not bak.exists():
            shutil.copyfile(src, bak)
        fd, tmp = tempfile.mkstemp(dir=self.out, suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.writelines(json.dumps(l, ensure_ascii=False) + "\n" for l in self.lines)
        os.replace(tmp, src)
        tsv = self.out / "review_flags.tsv"
        if tsv.exists():
            rows = tsv.read_text(encoding="utf-8").splitlines()
            keep = [r for i, r in enumerate(rows) if i == 0 or not self._reviewed_row(r)]
            tsv.write_text("\n".join(keep) + "\n", encoding="utf-8")
        for p in pages:
            text_dir = self.out / "text"
            if text_dir.exists():
                lines = [l for l in self.lines if l["page"] == p]
                (text_dir / f"han_{p:04d}.txt").write_text("\n".join(page_rows(lines)) + "\n", encoding="utf-8")

    def _reviewed_row(self, row: str) -> bool:
        c = row.split("\t")
        ln = self.by_key.get(key_of(int(c[0]), int(c[1]))) if len(c) > 1 and c[0].isdigit() else None
        return bool(ln and REVIEWED in ln["flags"])

    def export(self, dest: Path | None = None) -> list[Path]:
        """Corrected page texts (lines.jsonl text overridden by review_state.json) -> out/review_text/han_NNNN.txt."""
        dest = Path(dest) if dest else self.out / "review_text"
        dest.mkdir(parents=True, exist_ok=True)
        pages: dict[int, list[dict]] = {}
        for ln in self.lines:
            s = self.state["items"].get(key_of(ln["page"], ln["idx"]))
            pages.setdefault(ln["page"], []).append({**ln, "text": s["text"]} if s else ln)
        paths = []
        for p, lines in sorted(pages.items()):
            f = dest / f"han_{p:04d}.txt"
            f.write_text("\n".join(page_rows(lines)) + "\n", encoding="utf-8")
            paths.append(f)
        return paths
