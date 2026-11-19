"""cpu_potentials on the real work dir; skipped when align has not been run (no scorer.json)."""
from pathlib import Path

import pytest

from auto_aligner import align
from auto_aligner.cpu import cpu_potentials

WORK = Path(__file__).resolve().parents[1] / "work/hoan-chau-ky"
pytestmark = pytest.mark.skipif(not (WORK / "scorer.json").exists(), reason="run auto-aligner align first")


def test_cpu_potentials_edit_and_split():
    r = cpu_potentials(WORK, "4.4")
    res = align.run(r["n"], r["m"], r["pot"])
    assert res["path"] and set(r["model"].values()) <= {"noemb", "null"}
    z, v = r["zids"][1], r["vids"][2]
    e = cpu_potentials(WORK, "4.4", overrides={z: "天地。", v: "trời đất"}, only=[z, v])
    assert e["pot"] and all(z in e["zids"][i:i + a] or v in e["vids"][j:j + b] for i, j, a, b in e["pot"])
    assert "nomt" in e["model"].values()  # the edited Hán sentence has stale MT
    # an atom split: replace the section's Việt list
    from auto_aligner.io import read_jsonl
    vi = [u for u in read_jsonl(WORK / "02_units.jsonl") if u["side"] == "vi" and u["sec"] == "4.4"]
    a, b = dict(vi[2], id=vi[2]["id"] + "a"), dict(vi[2], id=vi[2]["id"] + "b")
    words = vi[2]["text"].split()
    a["text"], b["text"] = " ".join(words[:2]), " ".join(words[2:]) or "x"
    zh = [u for u in read_jsonl(WORK / "02_units.jsonl") if u["side"] == "zh" and u["sec"] == "4.4"]
    s = cpu_potentials(WORK, "4.4", atoms={"zh": zh, "vi": vi[:2] + [a, b] + vi[3:]})
    assert s["m"] == r["m"] + 1
    align.run(s["n"], s["m"], s["pot"])
