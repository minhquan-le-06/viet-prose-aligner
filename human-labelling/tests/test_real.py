from pathlib import Path

import pytest

from human_labelling.core import UserError
from human_labelling.loader import load_engine

WORK = Path(__file__).resolve().parents[2] / "auto-aligner" / "work" / "hoan-chau-ky"
pytestmark = pytest.mark.skipif(not (WORK / "05_align.jsonl").exists(), reason="auto-aligner work dir missing")


def test_loads_real_book_without_scorer(tmp_path):
    eng, _ = load_engine("hoan-chau-ky", WORK, tmp_path / "rev", "t", fit=False)
    assert "1.1" in eng.secs
    try:
        p = eng.section_payload("1.1")
    except UserError as e:  # 02_units re-prepped but 05_align not yet re-run (aligner work in progress)
        pytest.skip(str(e))
    assert sum(len(b["zh"]) for b in p["beads"]) == len(p["zh"])
    assert sum(len(b["vi"]) for b in p["beads"]) == len(p["vi"])
    q = eng.queue()
    assert q and q == sorted(q, key=lambda r: (r["min_post"], r["sec"], r["start"]))
