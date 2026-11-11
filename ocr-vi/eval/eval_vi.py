"""Score Việt OCR body text of pp.7-9 against the reference transcription.
usage: eval_vi.py <hyp_dir> [-v]   (hyp_dir has hyp_vi7.txt, hyp_vi8.txt, hyp_vi9.txt)
"""
import difflib
import io
import re
import sys
import unicodedata
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).parent
import os
PAGES = [int(x) for x in os.environ.get("PAGES", "7,8,9").split(",")]


def skel(w):
    w = w.lower().replace("đ", "d")
    return "".join(c for c in unicodedata.normalize("NFD", w) if unicodedata.category(c) != "Mn")


def words(t):
    out = []
    for tok in unicodedata.normalize("NFC", t).split():
        tok = re.sub(r"^[^\w]+|[^\w]+$", "", tok)
        if any(c.isalpha() for c in tok):
            out.append(tok)
    return out


def endmarks(t):
    """(skeleton, punctuation after the word) per word; punctuation-only tokens count for the word before."""
    out = []
    for tok in unicodedata.normalize("NFC", t).split():
        core = re.sub(r"^[^\w]+|[^\w]+$", "", tok)
        if any(c.isalpha() for c in core):
            out.append([skel(core), tok[tok.rfind(core[-1]) + 1:], core])
        elif out:
            out[-1][1] += tok
    return out


def align(r, h):
    n, m = len(r), len(h)
    D = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        D[i][0] = i
    for j in range(1, m + 1):
        D[0][j] = j

    def sub(a, b):
        if a == b:
            return 0
        if a.lower() == b.lower():
            return 0.5
        if skel(a) == skel(b):
            return 0.6
        return 1

    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i][j] = min(D[i - 1][j] + 1, D[i][j - 1] + 1, D[i - 1][j - 1] + sub(r[i - 1], h[j - 1]))
    i, j, ops = n, m, []
    while i or j:
        if i and j and abs(D[i][j] - (D[i - 1][j - 1] + sub(r[i - 1], h[j - 1]))) < 1e-9:
            ops.append((r[i - 1], h[j - 1])); i -= 1; j -= 1
        elif i and abs(D[i][j] - (D[i - 1][j] + 1)) < 1e-9:
            ops.append((r[i - 1], None)); i -= 1
        else:
            ops.append((None, h[j - 1])); j -= 1
    return ops[::-1]


def score(hyp_dir, verbose=False):
    tot = dict(n=0, case=0, dia=0, both=0, other=0, ins=0, dele=0, q_ref=0, q_ok=0, q_straight=0, sent=0, comma=0, nsent=0, mark=0)
    perr = []
    errs = []
    for p in PAGES:
        ref = io.open(HERE / "ref" / f"ref_vi{p}.txt", encoding="utf8").read()
        hyp = io.open(Path(hyp_dir) / f"hyp_vi{p}.txt", encoding="utf8").read()
        ref = re.sub(r"“\s+", "“", ref)
        for a, b in align(words(ref), words(hyp)):
            if a is not None:
                tot["n"] += 1
            if a == b:
                continue
            if a is None:
                k = "ins"
            elif b is None:
                k = "dele"
            elif a.lower() == b.lower():
                k = "case"
            elif skel(a) == skel(b):
                k = "dia" if (a[0].isupper() == b[0].isupper()) else "both"
            else:
                k = "other"
            tot[k] += 1
            errs.append((p, k, a, b))
        sm = difflib.SequenceMatcher(None, [x[0] for x in endmarks(ref)], [x[0] for x in endmarks(hyp)], autojunk=False)
        er, eh = endmarks(ref), endmarks(hyp)
        for a, b, size in sm.get_matching_blocks():
            for k in range(size):
                tr, th = er[a + k][1], eh[b + k][1]
                br, bh = bool(re.search(r"[.?!]", tr)), bool(re.search(r"[.?!]", th))
                mr, mh = "".join(c for c in tr if c in ".?!;:"), "".join(c for c in th if c in ".?!;:")
                tot["nsent"] += br
                if br != bh:
                    tot["sent"] += 1
                    perr.append(f"  p{p} boundary {er[a+k][2]}[{tr}] -> [{th}]")
                elif mr != mh:
                    tot["mark"] += 1
                    perr.append(f"  p{p} mark     {er[a+k][2]}[{tr}] -> [{th}]")
                tot["comma"] += ("," in tr) != ("," in th)
        rq = re.sub(r"\s+", " ", ref)
        hq = re.sub(r"\s+", " ", hyp)
        sm = difflib.SequenceMatcher(None, rq, hq, autojunk=False)
        ok = set()
        for a, b, size in sm.get_matching_blocks():
            ok.update(range(a, a + size))
        for i, c in enumerate(rq):
            if c in "“”":
                tot["q_ref"] += 1
                tot["q_ok"] += i in ok
        tot["q_straight"] += hq.count('"')
    e = tot["case"] + tot["dia"] + tot["both"] + tot["other"] + tot["ins"] + tot["dele"]
    print(f"{Path(hyp_dir).name:28s} words={tot['n']} WER={100*e/tot['n']:.2f}% (no-case {100*(e-tot['case'])/tot['n']:.2f}%) "
          f"case={tot['case']} dia={tot['dia']} case+dia={tot['both']} other={tot['other']} ins={tot['ins']} del={tot['dele']} "
          f"| curly ok {tot['q_ok']}/{tot['q_ref']}, straight left {tot['q_straight']} "
          f"| boundary err {tot['sent']}/{tot['nsent']}, mark err {tot['mark']}, comma err {tot['comma']}")
    if verbose:
        for p, k, a, b in errs:
            print(f"  p{p} {k:5s} {a} -> {b}")
        print(chr(10).join(perr))
    return tot


if __name__ == "__main__":
    for d in sys.argv[1:]:
        if d != "-v":
            score(d, "-v" in sys.argv)
