"""End-to-end checks on the real export; skipped when ocr-*/out/ has not been exported."""
from pathlib import Path

import pytest

from auto_aligner import clean, segment
from auto_aligner.books import book_config
from auto_aligner.io import read_jsonl

ROOT = Path(__file__).resolve().parents[2]
VI = ROOT / "ocr-vi/out/hoan-chau-ky/lines.jsonl"
ZH = ROOT / "ocr-zh/out/hoan-chau-ky/lines.jsonl"
pytestmark = pytest.mark.skipif(not (VI.exists() and ZH.exists()), reason="run the ocr-vi / ocr-zh export first")


@pytest.fixture(scope="module")
def data():
    cfg = book_config("hoan-chau-ky")
    vi, vrep = clean.clean_vi(read_jsonl(VI), cfg["vi_pages"])
    zh, zrep = clean.clean_zh(read_jsonl(ZH), cfg["zh_pages"])
    return vi, vrep, zh, zrep, segment.units(vi, "vi"), segment.units(zh, "zh")


def test_sixteen_sections_in_same_order(data):
    _, vrep, _, zrep, _, _ = data
    expected = [f"{h}.{t}" for h in range(1, 5) for t in range(1, 5)]
    assert vrep["sections"] == zrep["sections"] == expected


def test_every_tiet_has_a_title_and_no_warnings(data):
    _, vrep, _, zrep, _, _ = data
    assert len(vrep["titles"]) == 16
    assert vrep["warnings"] == zrep["warnings"] == []


def test_no_notes_or_apparatus_left(data):
    *_, vu, zu = data
    assert not [u for u in zu if "校勘記" in u["text"] or "原作" in u["text"] or "(" in u["text"]]
    assert not [u for u in vu if u["text"].startswith("Nghĩa là")]
    assert len([ln for ln in data[0] if ln["role"] == "phien_am"]) >= 90


def test_length_ratio_stable_across_sections(data):
    *_, vu, zu = data
    for sec in {u["sec"] for u in zu}:
        z = sum(len(u["text"]) for u in zu if u["sec"] == sec)
        v = sum(len(u["text"]) for u in vu if u["sec"] == sec)
        assert 4.0 < v / z < 5.3, sec
