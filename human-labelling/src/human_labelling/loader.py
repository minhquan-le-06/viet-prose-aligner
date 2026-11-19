"""Build an Engine from the auto-aligner work directory (read-only)."""
from __future__ import annotations

import sys
import threading
from pathlib import Path

from auto_aligner.io import read_jsonl

from .core import Engine, SecData

NULL_POT = -5.0  # same default as `auto-aligner align --null-pot`


class Fitter:
    """Refits the self-supervised scorer in a background thread (same call as `auto-aligner align`)."""

    def __init__(self, secs: list[dict], rounds: int = 2, null_pot: float = NULL_POT):
        self.secs, self.rounds, self.null_pot = secs, rounds, null_pot
        self.done = threading.Event()
        self.error: Exception | None = None
        self.pots: dict[str, dict] = {}
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self) -> None:
        try:
            from auto_aligner import report, scorer
            print("fitting scorer in the background ...", file=sys.stderr)
            model, _, _ = scorer.fit_align(self.secs, report.FULL, rounds=self.rounds, null_pot=self.null_pot)
            for s in self.secs:
                P = {tuple(map(int, bd)): float(v) for bd, v in zip(s["beads"], model.logit(s["X"]))}
                for bd in s["nulls"]:
                    P[tuple(map(int, bd))] = self.null_pot
                self.pots[s["sec"]] = P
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


def load_engine(book: str, work: Path, review: Path, reviewer: str, fit: bool = True):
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

    fitter = None
    sig = work / "04_signals.npz"
    if fit and sig.exists():
        from auto_aligner import signals
        fitter = Fitter(signals.load_saved(sig))
    cpu = None
    try:
        from auto_aligner.cpu import cpu_potentials
        cpu = lambda sec, ov, atoms, stale: cpu_potentials(work, sec, overrides=ov, atoms=atoms, stale_mt=stale)
    except ImportError:
        print("auto_aligner.cpu not found: using the local fallback scorer", file=sys.stderr)
    secs = {}
    for sec in sorted(order, key=lambda s: [int(x) for x in s.split(".")]):
        o = order[sec]
        fn = (lambda sec=sec: fitter.pot(sec)) if fitter else None
        secs[sec] = SecData(sec, o["zh"], o["vi"], fn)
    return Engine(book, secs, units, base, Path(review), reviewer, triage, mt, cpu), fitter
