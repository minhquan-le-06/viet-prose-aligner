"""Local bead features (CPU), from 02_units + the Kaggle cache (mt_vi.jsonl, emb.npz).

Atoms: Hán sentences (i) × Việt clauses (j). For every section, every candidate bead (i, j, a, b) —
a ∈ 1..3 Hán sentences, b ∈ 1..8 Việt clauses — in a band around the diagonal gets one feature row.
The band half-width is given in sentences and converted to clauses per section (clauses per sentence);
beads whose length is far off (|Gale–Church d| > max_d) are pruned. Null beads (0-1, 1-0) have no
features: the scorer gives them a constant potential.
`cut_mid` counts the ends of the Việt span that fall inside a sentence; `a_gt1` = a - 1 (Hán merges).
Vi-anchor books (Hán units carry `zsent`; beads (a, 1)): `cut_mid` counts the ends of the Hán span inside a
Hán sentence, `a_gt1` is 0 (merging Hán clauses is the normal case) and the length ratio is book-wide.
`quote_agree` = +1 if the last Hán sentence ends with 」/』 and the last Việt clause with ” , -1 if exactly one does,
0 if neither (used as a fixed prior, not learnt). `b_lin`, `b_sq` = smooth functions of b (type prior "smooth").
"""
from __future__ import annotations

import json
import math
import re
import unicodedata
from collections import defaultdict
from pathlib import Path

import numpy as np

from . import hanviet as hv
from . import align
from .align import BEADS, band_beads
from .io import read_jsonl

TYPES = [t for t in BEADS if 0 not in t and t[0] <= 3]  # one-hot columns (vi-anchor uses the "smooth" prior)
BASE = ["len_d2", "len_abs", "emb", "emb_m", "mt", "mt_m", "chrf", "chrf_m", "hv", "hv_m", "hv_mass",
        "ent_hit", "ent_miss", "num_hit", "num_miss", "cut_mid", "a_gt1",
        "quote_agree", "b_lin", "b_sq"]
NAMES = BASE + [f"t{a}{b}" for a, b in TYPES]
GROUPS = {  # feature groups (ablation, and the CPU-only scorers)
    "len": ["len_d2", "len_abs"],
    "emb": ["emb", "emb_m"],          # BGE-M3 Hán <-> Việt
    "mtemb": ["mt", "mt_m"],          # BGE-M3 MT <-> Việt
    "chrf": ["chrf", "chrf_m"],       # MT <-> Việt char n-grams (CPU)
    "hv": ["hv", "hv_m", "hv_mass", "ent_hit", "ent_miss", "num_hit", "num_miss"],
    "shape": ["cut_mid", "a_gt1"],
}
ZH_CLOSEQ, VI_CLOSEQ = "」』", "”"
EMB_SPAN_VI = 8  # span length of the Kaggle cache for Việt; longer spans are approximated (see span_vi)
LETTER = re.compile(r"[^\W\d_]", re.UNICODE)


def load(work: Path):
    units = read_jsonl(work / "02_units.jsonl")
    zh = [u for u in units if u["side"] == "zh"]
    vi = [u for u in units if u["side"] == "vi"]
    mt_path = work / "mt_vi.jsonl"
    mt = {r["id"]: r["mt_vi"] for r in read_jsonl(mt_path)} if mt_path.exists() else {}
    emb = None
    if (work / "emb.npz").exists():
        z = np.load(work / "emb.npz")
        assert list(z["ids_zh"]) == [u["id"] for u in zh] and list(z["ids_vi"]) == [u["id"] for u in vi]
        emb = {k: z[k].astype(np.float32) for k in ("zh", "vi", "mt")}
    return zh, vi, mt, emb


def sections(zh, vi):
    order = list(dict.fromkeys(u["sec"] for u in zh))
    zi, vj = defaultdict(list), defaultdict(list)
    for k, u in enumerate(zh):
        zi[u["sec"]].append(k)
    for k, u in enumerate(vi):
        vj[u["sec"]].append(k)
    return [(s, zi[s], vj[s]) for s in order]


def ngram_sets(text: str) -> list[frozenset]:
    s = "".join(ch for ch in unicodedata.normalize("NFC", text.lower()) if LETTER.match(ch))
    return [frozenset(s[k:k + n] for k in range(len(s) - n + 1)) for n in (2, 3, 4)]


def chrf_sets(h: list[frozenset], r: list[frozenset], beta: float = 2.0) -> float:
    fs = []
    for a, b in zip(h, r):
        if not a or not b:
            continue
        inter = len(a & b)
        p, rc = inter / len(a), inter / len(b)
        fs.append(0.0 if inter == 0 else (1 + beta ** 2) * p * rc / (beta ** 2 * p + rc))
    return sum(fs) / len(fs) if fs else 0.0


def margin(vals: np.ndarray, beads: np.ndarray) -> np.ndarray:
    """value - mean(value over beads with the same zh start & type, and same vi start & type)."""
    out = vals.copy()
    for cols in ((0, 2, 3), (1, 2, 3)):
        _, inv = np.unique(beads[:, cols], axis=0, return_inverse=True)
        inv = inv.ravel()
        mean = np.bincount(inv, weights=vals) / np.bincount(inv)
        out -= 0.5 * mean[inv]
    return out


# Việt prints verse twice (reading + translation), so the true path runs far off the diagonal (up to 60 units)
VI_ANCHOR_WIDTH = 96


def vi_width(width: float, vi_units: list[dict]) -> int:
    """Band half-width in Việt clauses for `width` sentences (clauses per sentence of the section)."""
    sents = len({u.get("sent", k) for k, u in enumerate(vi_units)}) or 1
    return max(4, math.ceil(width * len(vi_units) / sents))


def candidate_beads(n, m, width_vi, cz, cv, c, max_d, max_vi=None, max_d_short=None, short_zh=20,
                    max_d_long=None, long_vi=8, max_zh=None):
    """Beads in the band whose length is plausible. A Hán span shorter than `short_zh` characters may be
    paraphrased at length, so it is pruned at `max_d_short` (default = max_d) instead of `max_d`; a bead
    with at least `long_vi` Việt clauses (an expanded / annotated translation) at `max_d_long`."""
    beads = []
    for bd in band_beads(n, m, width_vi, types=align.bead_types(max_zh=max_zh, max_vi=max_vi)):
        i, j, a, b = bd
        if a and b:
            Lz, Lv = cz[i + a] - cz[i], cv[j + b] - cv[j]
            lim = max(max_d, max_d_short) if (max_d_short and Lz <= short_zh) else max_d
            if max_d_long and b >= long_vi:
                lim = max(lim, max_d_long)
            if abs(Lv - c * Lz) / (c * math.sqrt(Lz)) <= lim:
                beads.append(bd)
    nulls = list(band_beads(n, m, width_vi, types=[(0, 1), (1, 0)]))
    return beads, nulls


def span_vi(vi_emb: np.ndarray, g: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Việt span vectors for global clause starts g and lengths b. The cache holds spans up to EMB_SPAN_VI;
    a longer span is approximated by the normalised sum of its first EMB_SPAN_VI clauses and the rest
    (same section, so the neighbours exist)."""
    S = int(vi_emb.shape[1])  # EMB_SPAN_VI for the v1 cache; a SPAN_VI = 12 cache needs no approximation
    out = vi_emb[g, np.minimum(b, S) - 1].astype(np.float32)
    long = b > S
    if long.any():
        v = out[long] + vi_emb[g[long] + S, b[long] - S - 1].astype(np.float32)
        out[long] = v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)
    return out


def section_features(sec, zidx, vidx, zh, vi, mt, emb, ov: hv.Overlap, width: float, max_d: float = 4.0,
                     ratio: float | None = None, width_vi: int | None = None, max_vi: int | None = None,
                     max_d_short: float | None = None, short_zh: int = 20, max_d_long: float | None = None,
                     long_vi: int = 8, extra_beads: list | None = None,
                     max_zh: int | None = None):
    """zh/vi: unit dicts (vi with `sent`); mt: {zh id: text} (a missing id = stale MT: no chrF / MT cos);
    emb: span cache or None (then the emb/mt-cos columns stay 0).
    extra_beads: grid beads scored besides the band ones, whatever their position (pass2)."""
    n, m = len(zidx), len(vidx)
    vi_anchor = "zsent" in zh[zidx[0]]
    zt = [zh[k]["text"] for k in zidx]
    vt = [vi[k]["text"] for k in vidx]
    col = {nm: c for c, nm in enumerate(NAMES)}

    # length (Gale–Church style; ratio estimated per section)
    lz = np.array([len(hv.han_chars(t)) or 1 for t in zt], dtype=np.float64)
    lv = np.array([len(LETTER.findall(t)) for t in vt], dtype=np.float64)
    c = ratio if ratio is not None else lv.sum() / lz.sum()
    cz, cv = np.concatenate([[0], np.cumsum(lz)]), np.concatenate([[0], np.cumsum(lv)])
    width_vi = width_vi or vi_width(width, [vi[k] for k in vidx])
    beads, nulls = candidate_beads(n, m, width_vi, cz, cv, c, max_d, max_vi, max_d_short, short_zh, max_d_long,
                                   long_vi, max_zh)
    if extra_beads:
        seen = set(beads)
        beads = beads + [bd for bd in extra_beads if bd not in seen]
    B = np.array(beads, dtype=np.int32).reshape(-1, 4)
    K = len(beads)
    X = np.zeros((K, len(NAMES)), dtype=np.float32)
    i, j, a, b = B.T
    Lz, Lv = cz[i + a] - cz[i], cv[j + b] - cv[j]
    d = (Lv - c * Lz) / (c * np.sqrt(Lz))
    X[:, col["len_d2"]] = np.minimum(d ** 2, 50)
    X[:, col["len_abs"]] = np.minimum(np.abs(d), 7)

    # embeddings (span vectors from the Kaggle cache are already L2-normalised)
    if emb is not None:
        gz, gv = np.array(zidx)[i], np.array(vidx)[j]
        assert a.max(initial=1) <= emb["zh"].shape[1], "emb.npz holds shorter Hán spans than the lattice uses"
        vz, vv, vm = emb["zh"][gz, a - 1], span_vi(emb["vi"], gv, b), emb["mt"][gz, a - 1]
        X[:, col["emb"]] = (vz * vv).sum(1)
        X[:, col["mt"]] = (vm * vv).sum(1)
        X[:, col["emb_m"]] = margin(X[:, col["emb"]].astype(np.float64), B)
        X[:, col["mt_m"]] = margin(X[:, col["mt"]].astype(np.float64), B)

    # chrF-like (char 2/3/4-gram sets) between MT and Việt spans
    if mt:
        mts = [mt.get(zh[k]["id"], "") for k in zidx]
        hz, rv = {}, {}
        for r, (ii, jj, aa, bb) in enumerate(beads):
            h = hz.get((ii, aa)) or hz.setdefault((ii, aa), ngram_sets(" ".join(mts[ii:ii + aa])))
            g = rv.get((jj, bb)) or rv.setdefault((jj, bb), ngram_sets(" ".join(vt[jj:jj + bb])))
            X[r, col["chrf"]] = chrf_sets(h, g)
        X[:, col["chrf_m"]] = margin(X[:, col["chrf"]].astype(np.float64), B)

    # Hán-Việt overlap: additive over zh units, syllable set = union over the Việt span
    zc = [[(hv.readings(ch), ov.weight(ch)) for ch in hv.han_chars(t)] for t in zt]
    ztot = [sum(w for _, w in cs) for cs in zc]
    vs = [set(hv.vi_syllables(t)) for t in vt]
    span_syl, hit_cache = {}, {}
    for r, (ii, jj, aa, bb) in enumerate(beads):
        S = span_syl.get((jj, bb)) or span_syl.setdefault((jj, bb), set().union(*vs[jj:jj + bb]))
        hit = 0.0
        for k in range(ii, ii + aa):
            key = (k, jj, bb)
            h = hit_cache.get(key)
            if h is None:
                h = hit_cache[key] = sum(w for rds, w in zc[k] if rds & S)
            hit += h
        tot = sum(ztot[ii:ii + aa])
        X[r, col["hv"]] = hit / tot if tot else 0.0
        X[r, col["hv_mass"]] = math.log1p(hit)
    X[:, col["hv_m"]] = margin(X[:, col["hv"]].astype(np.float64), B)

    # entities: capitalised Việt runs that spell a Hán run somewhere in this section; numbers
    ents_v = [set() for _ in vt]
    ents_z = [set() for _ in zt]
    for l, t in enumerate(vt):
        for e in hv.vi_entities(t):
            if not hv.transliterable(e):
                continue
            where = [k for k, s in enumerate(zt) if hv.find_han(e, s)]
            if where:
                ents_v[l].add(e)
                for k in where:
                    ents_z[k].add(e)
    nz = [hv.han_numbers(t) for t in zt]
    nv = [hv.vi_numbers(t) for t in vt]
    both = set().union(*nz) & set().union(*nv) if nz and nv else set()
    nz = [s & both for s in nz]
    nv = [s & both for s in nv]
    for r, (ii, jj, aa, bb) in enumerate(beads):
        Ez, Ev = set().union(*ents_z[ii:ii + aa]), set().union(*ents_v[jj:jj + bb])
        X[r, col["ent_hit"]] = min(len(Ez & Ev), 4)
        X[r, col["ent_miss"]] = min(len(Ez ^ Ev), 4)
        Nz, Nv = set().union(*nz[ii:ii + aa]), set().union(*nv[jj:jj + bb])
        X[r, col["num_hit"]] = min(len(Nz & Nv), 3)
        X[r, col["num_miss"]] = min(len(Nz ^ Nv), 3)

    # sentence shape: ends of the Việt span that fall inside a sentence; extra Hán sentences
    sent = [vi[k].get("sent", k) for k in vidx]
    at_sent = np.array([q in (0, m) or sent[q - 1] != sent[q] for q in range(m + 1)])  # grid boundary q
    X[:, col["cut_mid"]] = (~at_sent[j]).astype(np.float32) + (~at_sent[j + b]).astype(np.float32)
    X[:, col["a_gt1"]] = a - 1
    if vi_anchor:
        zs = [zh[k]["zsent"] for k in zidx]
        at_z = np.array([q in (0, n) or zs[q - 1] != zs[q] for q in range(n + 1)])
        X[:, col["cut_mid"]] = (~at_z[i]).astype(np.float32) + (~at_z[i + a]).astype(np.float32)
        X[:, col["a_gt1"]] = 0
    zq = np.array([t.rstrip().rstrip("。！？，；：、,.!?;: ").endswith(tuple(ZH_CLOSEQ)) or t.rstrip().endswith(tuple(ZH_CLOSEQ))
                   for t in zt] + [False])
    vq = np.array([t.rstrip().rstrip(".!?,;: …").endswith(VI_CLOSEQ) or t.rstrip().endswith(VI_CLOSEQ) for t in vt] + [False])
    zl, vl = zq[i + a - 1], vq[j + b - 1]
    X[:, col["quote_agree"]] = np.where(zl & vl, 1.0, np.where(zl != vl, -1.0, 0.0))
    X[:, col["b_lin"]] = b
    X[:, col["b_sq"]] = b * b / 10.0

    for t, (ta, tb) in enumerate(TYPES):
        X[:, len(BASE) + t] = (a == ta) & (b == tb)
    return {"sec": sec, "n": n, "m": m, "zids": [zh[k]["id"] for k in zidx], "vids": [vi[k]["id"] for k in vidx],
            "beads": B, "X": X, "nulls": np.array(nulls, dtype=np.int32).reshape(-1, 4), "ratio": float(c),
            "width_vi": width_vi, "vsent": sent, "anchor": "vi" if vi_anchor else "zh"}


def build(work: Path, width: float = 12, max_d: float = 4.0, max_vi: int | None = None,
          max_d_short: float | None = None, short_zh: int = 20, max_d_long: float | None = None,
          long_vi: int = 8) -> list[dict]:
    zh, vi, mt, emb = load(work)
    ov = hv.Overlap([u["text"] for u in vi])
    ratio = None
    if zh and "zsent" in zh[0]:  # vi-anchor: a section with a lacuna must not set its own ratio
        ratio = (sum(len(LETTER.findall(u["text"])) for u in vi)
                 / max(sum(len(hv.han_chars(u["text"])) for u in zh), 1))
    return [section_features(s, zi, vj, zh, vi, mt, emb, ov, width, max_d, ratio=ratio, max_vi=max_vi,
                             max_d_short=max_d_short, short_zh=short_zh, max_d_long=max_d_long, long_vi=long_vi)
            for s, zi, vj in sections(zh, vi)]


def save(secs: list[dict], path: Path, params: dict | None = None) -> None:
    arrs = {}
    for k, s in enumerate(secs):
        for key in ("beads", "X", "nulls"):
            arrs[f"{k}_{key}"] = s[key]
    meta = [{"sec": s["sec"], "n": s["n"], "m": s["m"], "zids": s["zids"], "vids": s["vids"],
             "ratio": float(s["ratio"]), "width_vi": int(s.get("width_vi", 0)), "vsent": s.get("vsent"),
             "anchor": s.get("anchor", "zh")}
            for s in secs]
    np.savez_compressed(path, meta=np.array([json.dumps(meta, ensure_ascii=False)]), names=np.array(NAMES),
                        params=np.array([json.dumps(params or {})]), **arrs)


def load_params(path: Path) -> dict:
    """Grid parameters the signals were built with (max_vi, max_zh, max_d, ...); {} for old files."""
    z = np.load(path)
    return json.loads(str(z["params"][0])) if "params" in z.files else {}


def load_saved(path: Path) -> list[dict]:
    z = np.load(path)
    meta = json.loads(str(z["meta"][0]))
    saved = [str(x) for x in z["names"]]
    if saved == NAMES:
        remap = None
    else:  # feature set grew: map columns by name; columns the file lacks stay 0
        remap = [(NAMES.index(n), k) for k, n in enumerate(saved) if n in NAMES]
        assert remap, "feature set changed; rerun signals-local"

    def cols(X):
        if remap is None:
            return X
        out = np.zeros((len(X), len(NAMES)), dtype=X.dtype)
        for dst, src in remap:
            out[:, dst] = X[:, src]
        return out
    return [{**mt, "beads": z[f"{k}_beads"], "X": cols(z[f"{k}_X"]), "nulls": z[f"{k}_nulls"]}
            for k, mt in enumerate(meta)]
