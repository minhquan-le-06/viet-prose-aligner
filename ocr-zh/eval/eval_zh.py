"""Punctuation-centred score of Hán OCR pages against a reference.

    python -X utf8 eval/eval_zh.py --ref eval/ref --hyp tests/data [--post]

Pages are paired by the number in the file name (ref_han8.txt ↔ tool_han8.txt). The reference is trusted for
marks, markers, notes and order, not for characters, so the character error rate is reported last and apart.
Inline small notes (（…） in the reference) are scored on their own line; the brackets are left out of the
punctuation score because a reader that does not mark notes is not wrong about punctuation.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ocr_zh.post_zh import MARKS, STOPS, balance, leftovers, post_page  # noqa: E402
from ocr_zh.split_zh import page_text, read_page, sentences  # noqa: E402
from ocr_zh.variants import fold_text  # noqa: E402

NOTE = "（）"


def skeleton(text: str, keep_notes: bool = False) -> tuple[str, list[str]]:
    """Characters without marks, and for every gap the marks standing in it (gap i is before character i)."""
    marks = MARKS if keep_notes else "".join(m for m in MARKS if m not in NOTE)
    chars, gaps = [], [""]
    for ch in text:
        if ch.isspace() or (ch in NOTE and not keep_notes):
            continue
        if ch in marks:
            gaps[-1] += ch
        else:
            chars.append(ch)
            gaps.append("")
    return "".join(chars), gaps


def gap_map(ref: str, hyp: str) -> dict[int, int]:
    """hyp gap → ref gap, through the character alignment (a gap is kept when both its sides are aligned)."""
    pos = {}
    for tag, i0, i1, j0, j1 in SequenceMatcher(None, ref, hyp, autojunk=False).get_opcodes():
        if tag == "equal" or (tag == "replace" and i1 - i0 == j1 - j0):
            for k in range(i1 - i0):
                pos[j0 + k] = i0 + k
    out = {0: 0, len(hyp): len(ref)}
    for j in range(1, len(hyp)):
        if j - 1 in pos and j in pos and pos[j] == pos[j - 1] + 1:
            out[j] = pos[j]
    return out


def score_page(ref_text: str, hyp_text: str) -> dict:
    rc, rg = skeleton(ref_text)
    hc, hg = skeleton(hyp_text)
    gmap = gap_map(rc, hc)
    tp, fp, fn = Counter(), Counter(), Counter()
    seen = set()
    for j, marks in enumerate(hg):
        want = Counter(rg[gmap[j]]) if j in gmap else Counter()
        if j in gmap:
            seen.add(gmap[j])
        got = Counter(marks)
        for m in set(want) | set(got):
            tp[m] += min(want[m], got[m])
            fp[m] += max(0, got[m] - want[m])
            fn[m] += max(0, want[m] - got[m])
    for i, marks in enumerate(rg):
        if i not in seen:
            fn.update(marks)

    def ends(gaps):
        return {i for i, g in enumerate(gaps) if any(s in g for s in STOPS)}

    r_ends = ends(rg)
    h_ends = {gmap[j] for j in ends(hg) if j in gmap}
    h_lost = sum(1 for j in ends(hg) if j not in gmap)

    # order: where does each reference sentence sit in the hypothesis?
    anchors, missing = [], 0
    for s in sentences(ref_text):
        sc, _ = skeleton(s)
        if len(sc) < 6:
            continue
        m = SequenceMatcher(None, hc, sc, autojunk=False).find_longest_match(0, len(hc), 0, len(sc))
        if m.size < max(3, 0.3 * len(sc)):
            missing += 1
        else:
            anchors.append(m.a - m.b)
    moved = sum(1 for a, b in zip(anchors, anchors[1:]) if b < a)

    def differ(a, b):
        return sum(max(i1 - i0, j1 - j0) for tag, i0, i1, j0, j1 in
                   SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if tag != "equal")

    edits, real = differ(rc, hc), differ(fold_text(rc), fold_text(hc))     # real: variant glyphs do not count

    def note_gaps(text):                  # (gap of the opening bracket, gap of the closing one)
        _, g = skeleton(text, keep_notes=True)
        opens = [i for i, m in enumerate(g) if "（" in m]
        closes = [i for i, m in enumerate(g) if "）" in m]
        return list(zip(opens, closes))

    ref_notes = note_gaps(ref_text)
    hyp_notes = {(gmap.get(a), gmap.get(b)) for a, b in note_gaps(hyp_text)}
    return {
        "tp": tp, "fp": fp, "fn": fn,
        "stops_ref": sum(rg_.count("。") for rg_ in rg), "stops_hyp": sum(g.count("。") for g in hg),
        "sent_ref": len(r_ends), "sent_hit": len(r_ends & h_ends), "sent_extra": len(h_ends - r_ends) + h_lost,
        "unbalanced": len(balance("".join(c for c in hyp_text if c not in NOTE))),
        "markers_left": len(leftovers(hyp_text)),
        "moved": moved, "missing": missing,
        "notes_ref": len(ref_notes), "notes_hit": sum(1 for n in ref_notes if n in hyp_notes),
        "chars": len(rc), "char_edits": edits, "char_errors": real,
    }


def score_edits(ref_text: str, hyp_file: Path, edits: list[dict]) -> Counter:
    """How the character edits of one page (edits.json of `ocr-zh variants`) fare against the reference.

    Counts `<kind> right` / `<kind> wrong` per edited character, and `unflagged wrong` for a wrong character that
    no edit points at. Variant glyphs count as right."""
    labels, hyp = [], []
    rows = [r for r in hyp_file.read_text(encoding="utf-8").splitlines() if r.strip()]
    for k, row in enumerate(rows):
        if row.startswith("# "):              # headings are not in the reference text
            continue
        spans = sorted(((e["pos"], e["pos"] + max(1, len(e["text"])), e["kind"]) for e in edits if e["row"] == k),
                       key=lambda s: s[2] != "glossary")           # the glossary has the last word on a character
        for o, ch in enumerate(row):
            if ch.isspace() or ch in MARKS or ch in NOTE:
                continue
            hyp.append(ch)
            labels.append(next((kind for a, b, kind in spans if a <= o < b), None))
    rc, _ = skeleton(ref_text)
    out = Counter()
    for tag, _, _, j0, j1 in SequenceMatcher(None, fold_text(rc), fold_text("".join(hyp)), autojunk=False).get_opcodes():
        for j in range(j0, j1):
            ok = tag == "equal"
            if labels[j]:
                out[f"{labels[j]} {'right' if ok else 'wrong'}"] += 1
            elif not ok:
                out["unflagged wrong"] += 1
    return out


def total(pages: list[dict]) -> dict:
    out: dict = {}
    for p in pages:
        for k, v in p.items():
            out[k] = (out.get(k) or type(v)()) + v
    return out


def f1(tp: int, fp: int, fn: int) -> tuple[float, float, float]:
    p = tp / (tp + fp) if tp + fp else 1.0
    r = tp / (tp + fn) if tp + fn else 1.0
    return p, r, (2 * p * r / (p + r) if p + r else 0.0)


def report(name: str, t: dict) -> dict:
    tp, fp, fn = sum(t["tp"].values()), sum(t["fp"].values()), sum(t["fn"].values())
    p, r, f = f1(tp, fp, fn)
    print(f"== {name}")
    print(f"  marks      P {p:.3f}  R {r:.3f}  F1 {f:.3f}   (tp {tp}, extra {fp}, missing {fn})")
    wrong = {m: (t['fp'][m], t['fn'][m]) for m in MARKS if t["fp"][m] or t["fn"][m]}
    if wrong:
        print("  per mark   " + "  ".join(f"{m} +{a}/-{b}" for m, (a, b) in wrong.items()))
    print(f"  。         {t['stops_hyp']} of {t['stops_ref']}")
    print(f"  sentences  {t['sent_hit']} of {t['sent_ref']} boundaries found, {t['sent_extra']} extra")
    print(f"  brackets   {t['unbalanced']} unbalanced      markers left  {t['markers_left']}")
    print(f"  order      {t['moved']} moved, {t['missing']} missing")
    print(f"  notes      {t['notes_hit']} of {t['notes_ref']} marked")
    print(f"  chars      {t['char_errors']} of {t['chars']} wrong ({100 * t['char_errors'] / max(1, t['chars']):.2f} %); "
          f"with variant glyphs {t['char_edits']} ({100 * t['char_edits'] / max(1, t['chars']):.2f} %)")
    return {"name": name, "marks_f1": round(f, 4), "marks_extra": fp, "marks_missing": fn,
            **{k: v for k, v in t.items() if k not in ("tp", "fp", "fn")}}


def page_no(path: Path) -> int:
    return int(re.findall(r"\d+", path.stem)[-1])


def load(folder: Path) -> dict[int, list[dict]]:
    return {page_no(f): read_page(f) for f in sorted(folder.glob("*.txt"))}


def run_post(pages: dict[int, list[dict]]) -> None:
    expected, order = 1, sorted(pages)
    for i, p in enumerate(order):
        nxt = pages[order[i + 1]] if i + 1 < len(order) and order[i + 1] == p + 1 else None
        first = next((ln for ln in nxt if ln["kind"] == "body"), None) if nxt else None
        expected = post_page(pages[p], expected, next_starts_para=bool(first and first["para"]))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--ref", type=Path, required=True)
    ap.add_argument("--hyp", type=Path, required=True)
    ap.add_argument("--post", action="store_true", help="also score the hypothesis after post_zh")
    ap.add_argument("--json", type=Path, help="write the totals here")
    args = ap.parse_args(argv)
    ref, hyp = load(args.ref), load(args.hyp)
    pages = sorted(set(ref) & set(hyp))
    if not pages:
        print("no page in common")
        return 1
    print("pages", pages)
    rows = [report(f"{args.hyp.name}", total([score_page(page_text(ref[p]), page_text(hyp[p])) for p in pages]))]
    if (args.hyp / "edits.json").exists():
        edits = json.loads((args.hyp / "edits.json").read_text(encoding="utf-8"))
        files = {page_no(f): f for f in args.hyp.glob("*.txt")}
        got = sum((score_edits(page_text(ref[p]), files[p], edits.get(str(p), [])) for p in pages), Counter())
        print("  char flags " + (", ".join(f"{k} {v}" for k, v in sorted(got.items())) or "none"))
        rows[0]["char_flags"] = dict(got)
    if args.post:
        run_post(hyp)
        rows.append(report(f"{args.hyp.name} + post_zh",
                           total([score_page(page_text(ref[p]), page_text(hyp[p])) for p in pages])))
        for p in pages:
            for ln in hyp[p]:
                if ln["flags"]:
                    print(f"  p.{p} {','.join(ln['flags'])}: …{ln['text'][-14:]}")
    if args.json:
        args.json.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
