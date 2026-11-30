"""Build an Engine from the auto-aligner work directory (read-only)."""
from __future__ import annotations

import hashlib
import inspect
import json
import pickle
import sys
import threading
from pathlib import Path

from auto_aligner import align
from auto_aligner.io import read_jsonl

from .core import Engine, SecData

NULL_POT = -5.0  # same default as `auto-aligner align --null-pot`
MAX_ZH = 1  # Han-first rule: one Han sentence per row (locked beads may still hold more)
PARAM_KEYS = ("null_pot", "cut_relief", "merge_pen", "max_vi", "max_zh", "max_d", "quote_w", "type_prior",
              "null_ctx_pot", "null_ctx_thr", "extra_pot", "null_cut")


def load_params(work: Path) -> dict:
    """Scorer/align parameters from <work>/scorer.json (only the keys present); defaults elsewhere."""
    p = Path(work) / "scorer.json"
    out = {"null_pot": NULL_POT, "max_zh": MAX_ZH}
    if p.exists():
        d = json.loads(p.read_text(encoding="utf-8"))
        out.update({k: d[k] for k in PARAM_KEYS if d.get(k) is not None})
    return out


def accepted(fn, params: dict, keys=PARAM_KEYS) -> dict:
    """The params that `fn` accepts by name (the pipeline's signatures may grow; never pass what it lacks)."""
    sig = inspect.signature(fn).parameters
    if any(x.kind == x.VAR_KEYWORD for x in sig.values()):
        return {k: params[k] for k in keys if k in params}
    return {k: params[k] for k in keys if k in params and k in sig}


class Fitter:
    """Refits the self-supervised scorer in a background thread (same call as `auto-aligner align`)."""

    def __init__(self, sig: Path, rounds: int = 2, params: dict | None = None, cache: Path | None = None):
        self.sig, self.rounds, self.cache = Path(sig), rounds, cache
        self.params = {**load_params(self.sig.parent), **(params or {})}
        self.null_pot = float(self.params["null_pot"])
        self.max_zh = int(self.params["max_zh"])
        self.done = threading.Event()
        self.error: Exception | None = None
        self.pots: dict[str, dict] = {}
        threading.Thread(target=self._run, daemon=True).start()

    def _key(self) -> str:
        st = self.sig.stat()
        prm = tuple((k, self.params.get(k)) for k in PARAM_KEYS)
        return hashlib.sha1(repr((str(self.sig.resolve()), st.st_size, st.st_mtime_ns, self.rounds, prm, 4)
                                  ).encode()).hexdigest()[:16]

    def _run(self) -> None:
        try:
            cp = self.cache / f"pots-{self._key()}.pkl" if self.cache else None
            if cp and cp.exists():
                self.pots = pickle.loads(cp.read_bytes())
                print("scorer: cached potentials", file=sys.stderr)
                return
            from auto_aligner import report, scorer, signals
            print("fitting scorer in the background ...", file=sys.stderr)
            secs = signals.load_saved(self.sig)
            if hasattr(report, "lock_tails"):  # untranslated trailing comments are 1-0 (see report.lock_tails)
                report.lock_tails(self.sig.parent, secs)
            kw = accepted(scorer.fit_align, self.params)
            null_ctx = scorer.null_ctx_of(self.params) if hasattr(scorer, "null_ctx_of") else None
            extra = {}
            if self.params.get("extra_pot") is not None and hasattr(report, "extra_ranges"):
                for sec, lo, hi, *_ in report.extra_ranges(self.sig.parent, secs):
                    extra.setdefault(sec, []).append(((lo, hi), float(self.params["extra_pot"])))
            kw.update(accepted(scorer.fit_align, {"null_ctx": null_ctx, "extra": extra or None}, ("null_ctx", "extra")))
            kw.update(accepted(scorer.fit_align, self.params, ("null_cut",)))
            pkw = accepted(scorer.section_P, self.params, ("null_cut",)) if hasattr(scorer, "section_P") else {}
            model, _, _ = scorer.fit_align(secs, report.FULL, rounds=self.rounds, **kw)
            for s in secs:
                if hasattr(scorer, "section_P"):  # the pipeline's own potentials: nulls, null_ctx, extra Viet
                    P = scorer.section_P(s, model.logit(s["X"]), self.null_pot, null_ctx, extra or None, **pkw)
                    P = {bd: v for bd, v in P.items() if bd[2] <= self.max_zh}
                else:
                    P = {bd: float(v) for bd, v in zip(map(tuple, s["beads"].tolist()), model.logit(s["X"]))
                         if bd[2] <= self.max_zh}
                    for bd in s["nulls"]:
                        P[tuple(map(int, bd))] = self.null_pot
                self.pots[s["sec"]] = P
            if cp:
                cp.parent.mkdir(parents=True, exist_ok=True)
                tmp = cp.with_suffix(".tmp")
                tmp.write_bytes(pickle.dumps(self.pots, protocol=pickle.HIGHEST_PROTOCOL))
                tmp.replace(cp)
            print("scorer ready", file=sys.stderr)
        except Exception as e:  # reported on the first re-align
            self.error = e
        finally:
            self.done.set()

    def pot(self, sec: str) -> dict:
        self.done.wait()
        if self.error:
            raise self.error
        return self.pots[sec]


def load_engine(book: str, work: Path, review: Path, reviewer: str, fit: bool = True, cache: Path | None = None,
                sections: list[str] | None = None):
    work = Path(work)
    units_l = read_jsonl(work / "02_units.jsonl")
    units = {u["id"]: u for u in units_l}
    order: dict[str, dict[str, list[str]]] = {}
    for u in units_l:
        order.setdefault(u["sec"], {"zh": [], "vi": []})[u["side"]].append(u["id"])
    base = read_jsonl(work / "05_align.jsonl")
    tri_p = work / "06_triage.jsonl"
    triage = read_jsonl(tri_p) if tri_p.exists() else None
    mt_p = work / "mt_vi.jsonl"
    mt = {r["id"]: r["mt_vi"] for r in read_jsonl(mt_p)} if mt_p.exists() else {}

    params = load_params(work)
    fitter = None
    sig = work / "04_signals.npz"
    pk = work / "pots.pkl"  # potentials shipped with a review package instead of 04_signals.npz
    shipped = pickle.loads(pk.read_bytes()) if fit and pk.exists() else None
    if shipped is None and fit and sig.exists():
        fitter = Fitter(sig, params=params, cache=cache)
    cpu = None
    try:
        from auto_aligner.cpu import cpu_potentials
        ckw = accepted(cpu_potentials, params)
        cpu = lambda sec, ov, atoms, stale: cpu_potentials(work, sec, overrides=ov, atoms=atoms, stale_mt=stale, **ckw)
    except ImportError:
        print("auto_aligner.cpu not found: using the local fallback scorer", file=sys.stderr)
    secs = {}
    for sec in sorted(order, key=lambda s: [int(x) for x in s.split(".")]):
        if sections is not None and sec not in sections:  # a reviewer's part of the book
            continue
        o = order[sec]
        fn = (lambda sec=sec: fitter.pot(sec)) if fitter else None
        if shipped is not None:
            fn = lambda sec=sec: shipped[sec]
        secs[sec] = SecData(sec, o["zh"], o["vi"], fn)
    return Engine(book, secs, units, base, Path(review), reviewer, triage, mt, cpu,
                  align_kw=accepted(align.run, params)), fitter
