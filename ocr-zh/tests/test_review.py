import json

from ocr_zh.cli import page_rows
from ocr_zh.review.core import Review, flag_type


def _lines():
    return [
        {"page": 1, "idx": 0, "kind": "heading", "text": "第一回", "flags": [], "edits": [], "para": False, "box": [0, 0, 1, 1]},
        {"page": 1, "idx": 1, "kind": "body", "text": "天地。", "flags": ["char_disagree", "marker_removed"],
         "edits": [{"pos": 0, "kind": "disagree", "a": "天", "text": "天", "votes": {"hpage": "大"}}],
         "para": True, "box": [0, 0, 1, 1]},
        {"page": 1, "idx": 2, "kind": "body", "text": "後世。", "flags": [], "edits": [], "para": False, "box": [0, 0, 1, 1]},
    ]


def _setup(tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    (out / "lines.jsonl").write_text("\n".join(json.dumps(l, ensure_ascii=False) for l in _lines()), encoding="utf-8")
    return out


def test_flag_type():
    assert flag_type(["char_voted"]) == "char"
    assert flag_type(["punct_added"]) == "punct"
    assert flag_type(["char_voted", "punct_added"]) == "both"


def test_save_reload_and_never_touch_lines(tmp_path):
    out = _setup(tmp_path)
    before = (out / "lines.jsonl").read_bytes()
    rv = Review(out, tmp_path / "work")
    items = rv.items()
    assert len(items) == 1 and items[0]["type"] == "both" and items[0]["must"] and not items[0]["done"]
    assert rv.save("1:1", "大地。", True, "quan")
    assert not rv.save("9:9", "x", True, "quan")
    rv2 = Review(out, tmp_path / "work")           # reload from the sidecar
    it = rv2.items()[0]
    assert it["done"] and it["saved"] == "大地。" and it["by"] == "quan"
    assert rv2.detail("1:1")["text"] == "大地。"
    assert (out / "lines.jsonl").read_bytes() == before
    rv2.save("1:1", None, False, "")               # reset
    assert Review(out, tmp_path / "work").detail("1:1")["text"] == "天地。"


def test_export_matches_page_rows(tmp_path):
    out = _setup(tmp_path)
    rv = Review(out, tmp_path / "work")
    assert rv.export()[0].read_text(encoding="utf-8").splitlines() == page_rows(_lines()) == [
        "# 第一回", "", "天地。", "後世。"]
    rv.save("1:1", "大地。", True, "q")
    txt = rv.export()[0].read_text(encoding="utf-8")
    assert txt == "# 第一回\n\n大地。\n後世。\n"


def test_apply_writes_lines_and_conflicts(tmp_path):
    out = _setup(tmp_path)
    (out / "text").mkdir()
    (out / "review_flags.tsv").write_text("page\tidx\ttype\tflags\tedits\ttext\n1\t1\tboth\tx\t\t天地。\n", encoding="utf-8")
    rv = Review(out, tmp_path / "work")
    rv.save("1:1", "大地。", False, "q")
    assert rv.apply()["applied"] == 0                      # a draft is not applied
    rv.save("1:1", "大地。", True, "q")
    res = rv.apply()
    assert res["applied"] == 1 and res["conflicts"] == []
    assert (out / "lines.jsonl.bak").exists()
    rows = [json.loads(x) for x in (out / "lines.jsonl").read_text(encoding="utf-8").splitlines()]
    assert rows[1]["text"] == "大地。" and rows[1]["flags"] == ["reviewed"]
    assert (out / "text" / "han_0001.txt").read_text(encoding="utf-8") == "# 第一回\n\n大地。\n後世。\n"
    assert (out / "review_flags.tsv").read_text(encoding="utf-8").count("\n") == 1   # header only
    it = Review(out, tmp_path / "work").items()[0]          # still listed, applied, original flags kept
    assert it["applied"] and it["done"] and it["flags"] == ["char_disagree", "marker_removed"]
    assert rv.apply()["applied"] == 0
    # a new export changes the line under the review -> conflict
    rv.save("1:1", "地地。", True, "q")
    rv.lines[1]["text"] = "別的。"
    assert rv.apply()["conflicts"] == ["1:1"]
