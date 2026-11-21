import json
from pathlib import Path

import pytest

from auto_aligner import export
from auto_aligner.io import write_jsonl

WORK = Path(__file__).resolve().parents[1] / "work" / "hoan-chau-ky"


def mk(tmp_path, reviewed=True):
    U = [{"id": "zh1.1-0001", "side": "zh", "sec": "1.1", "text": "甲。"}, {"id": "zh1.1-0002", "side": "zh", "sec": "1.1", "text": "乙。"},
         {"id": "vi1.1-0001", "side": "vi", "sec": "1.1", "text": "Giáp,"}, {"id": "vi1.1-0002", "side": "vi", "sec": "1.1", "text": "ất\tbính."},
         {"id": "zh1.2-0001", "side": "zh", "sec": "1.2", "text": "丙。"}, {"id": "vi1.2-0001", "side": "vi", "sec": "1.2", "text": "Đinh."}]
    work = tmp_path / "work"
    write_jsonl(work / "02_units.jsonl", U)
    write_jsonl(work / "06_triage.jsonl", [
        {"sec": "1.1", "zh": ["zh1.1-0001"], "vi": ["vi1.1-0001", "vi1.1-0002"], "posterior": 0.5, "status": "human"},
        {"sec": "1.1", "zh": ["zh1.1-0002"], "vi": [], "posterior": 0.99, "status": "auto"},
        {"sec": "1.2", "zh": ["zh1.2-0001"], "vi": ["vi1.2-0001"], "posterior": 0.99, "status": "llm"}])
    rev = tmp_path / "rev"
    rev.mkdir()
    if reviewed:
        (rev / "1.1.json").write_text(json.dumps({
            "reviewed": True, "edits": {"vi1.1-0002": "ất bính.", "vi1.1-0002a": "ất", "vi1.1-0002b": "bính."},
            "splits": [{"id": "vi1.1-0002", "parts": ["vi1.1-0002a", "vi1.1-0002b"]}],
            "locks": [{"b": [0, 0, 1, 2], "tag": "ADDITION"}],
            "beads": [{"zh": ["zh1.1-0001"], "vi": ["vi1.1-0001", "vi1.1-0002a"], "type": "1-2", "posterior": 1, "locked": True, "tag": "ADDITION"},
                      {"zh": ["zh1.1-0002"], "vi": ["vi1.1-0002b"], "type": "1-1", "posterior": 1, "locked": True, "tag": None}]}),
            encoding="utf-8")
    return work, rev


def test_export_synthetic(tmp_path):
    work, rev = mk(tmp_path)
    out, fails = export.run("bk", work, rev, tmp_path / "out")
    assert fails == []
    lines = (out / "bk_parallel.tsv").read_text(encoding="utf-8").splitlines()
    assert lines == ["甲。\tGiáp, ất", "乙。\tbính.", "丙。\tĐinh."]
    x = export.read_xlsx(out / "bk_parallel.xlsx")
    assert set(x) == {"DONG_HANG", "THONG_KE"} and x["DONG_HANG"][0] == ["Hán", "Việt"] and len(x["DONG_HANG"]) == 4
    rep = (out / "REPORT.md").read_text(encoding="utf-8")
    assert "Chưa có gold" in rep and "ADDITION: 1" in rep and "1.1" in rep
    assert (out / "03_text_sach" / "viet.txt").read_text(encoding="utf-8").splitlines()[:2] == ["Giáp,", "ất"]


def test_unreviewed_uses_triage_and_tab_cleaned(tmp_path):
    work, rev = mk(tmp_path, reviewed=False)
    rows, info = export.collect(work, rev)
    assert [r["source"] for r in rows] == ["human", "auto", "llm"]
    assert rows[0]["vi_text"] == "Giáp, ất bính."  # tab inside a unit became a space
    assert rows[1]["type"] == "1-0" and info["unreviewed"] == ["1.1", "1.2"]


def test_checks_fail_loudly(tmp_path):
    work, rev = mk(tmp_path)
    out, _ = export.run("bk", work, rev, tmp_path / "out")
    rows, info = export.collect(work, rev)
    (out / "bk_parallel.tsv").write_text("甲。\tGiáp\textra\n", encoding="utf-8")
    bad = export.check(rows, info, out / "bk_parallel.tsv", out / "bk_parallel.xlsx")
    assert any("tabs" in b for b in bad) and any("TSV" in b for b in bad)
    rows.pop()  # a uncovered unit
    assert any("not covered" in b for b in export.check(rows, info, out / "bk_parallel.tsv", out / "bk_parallel.xlsx"))


@pytest.mark.skipif(not (WORK / "06_triage.jsonl").exists(), reason="no real work dir")
def test_export_real(tmp_path):
    out, fails = export.run("hoan-chau-ky", WORK, None, tmp_path)
    assert fails == []
    n = len((out / "hoan-chau-ky_parallel.tsv").read_text(encoding="utf-8").splitlines())
    assert n > 2000


def test_junk_rows_left_out_but_covered(tmp_path):
    work, rev = mk(tmp_path)
    st = json.loads((rev / "1.1.json").read_text(encoding="utf-8"))
    st["beads"][1]["junk"] = True
    (rev / "1.1.json").write_text(json.dumps(st), encoding="utf-8")
    out, fails = export.run("bk", work, rev, tmp_path / "out")
    assert fails == []
    assert (out / "bk_parallel.tsv").read_text(encoding="utf-8").splitlines() == ["甲。\tGiáp, ất", "丙。\tĐinh."]
    assert "Hàng đánh dấu rác (bỏ khỏi TSV/XLSX): 1" in (out / "REPORT.md").read_text(encoding="utf-8")


def test_summary_rows_are_valid_and_counted(tmp_path):
    work, rev = mk(tmp_path)
    st = json.loads((rev / "1.1.json").read_text(encoding="utf-8"))
    st["beads"][1]["summary"] = True
    (rev / "1.1.json").write_text(json.dumps(st), encoding="utf-8")
    out, fails = export.run("bk", work, rev, tmp_path / "out")
    assert fails == []
    assert len((out / "bk_parallel.tsv").read_text(encoding="utf-8").splitlines()) == 3  # kept, not dropped
    assert "Việt tóm lược\" (bản Việt gộp nhiều câu Hán; hợp lệ, giữ nguyên trong TSV/XLSX): 1" in (out / "REPORT.md").read_text(encoding="utf-8")
