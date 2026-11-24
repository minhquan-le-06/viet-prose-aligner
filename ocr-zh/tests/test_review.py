import json
from io import BytesIO
from PIL import Image

from ocr_zh.cli import page_rows
from ocr_zh.review.core import Review, flag_type, reading_order
from ocr_zh.review.server import image_png


def _flagged(rv):
    return [i for i in rv.items() if not i["ctx"]]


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
    items = _flagged(rv)
    assert len(items) == 1 and items[0]["type"] == "both" and items[0]["must"] and not items[0]["done"]
    assert rv.save("1:1", "大地。", True, "quan")
    assert not rv.save("9:9", "x", True, "quan")
    rv2 = Review(out, tmp_path / "work")           # reload from the sidecar
    it = _flagged(rv2)[0]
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
    it = _flagged(Review(out, tmp_path / "work"))[0]          # still listed, applied, original flags kept
    assert it["applied"] and it["done"] and it["flags"] == ["char_disagree", "marker_removed"]
    assert rv.apply()["applied"] == 0
    # a new export changes the line under the review -> conflict
    rv.save("1:1", "地地。", True, "q")
    rv.lines[1]["text"] = "別的。"
    assert rv.apply()["conflicts"] == ["1:1"]


def test_tbung_kinds_are_reviewable_and_crop_uses_crop_page(tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    lines = [
        {"page": 7, "source_page": 103, "item_id": "T001", "idx": i, "kind": kind,
         "text": text, "merged": text, "flags": ["char_disagree"], "edits": [], "para": False,
         "box": [10, 10 + i * 20, 80, 25 + i * 20]}
        for i, (kind, text) in enumerate((("title_zh", "題目"), ("ann_zh", "小注"), ("poem_zh", "詩行")))
    ]
    (out / "lines.jsonl").write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in lines), encoding="utf-8")
    rv = Review(out, tmp_path / "work")
    assert [row["kind"] for row in _flagged(rv)] == ["title_zh", "ann_zh", "poem_zh"]
    assert rv.detail("7:0")["item_id"] == "T001" and rv.detail("7:0")["source_page"] == 103
    assert page_rows(lines) == ["# 題目", "小注", "詩行"]

    pages = tmp_path / "work" / "pages"
    pages.mkdir(parents=True)
    Image.new("RGB", (120, 90), "white").save(pages / "han_0007.png")
    data = image_png(tmp_path / "work", 7, [10, 10, 80, 25], False)
    with Image.open(BytesIO(data)) as crop:
        assert crop.size == (120, 65)


def _page():
    """One page as the layout writes it: body columns right to left, then the margins."""
    def ln(idx, kind, text, box, flags=()):
        return {"page": 5, "idx": idx, "kind": kind, "text": text, "flags": list(flags), "edits": [], "para": False, "box": box}
    return [
        ln(0, "body", "甲", [900, 100, 960, 1000]),
        ln(1, "body", "乙", [800, 100, 860, 1000]),
        ln(2, "body", "丙", [700, 100, 760, 1000], ["punct_added"]),
        ln(3, "body", "丁", [600, 100, 660, 1000]),
        ln(4, "body", "戊", [500, 100, 560, 1000]),
        ln(5, "body", "己", [400, 100, 460, 1000]),
        ln(6, "header", "越南漢文小說集成", [300, 10, 700, 40]),      # horizontal, top of the page
        ln(7, "page_no", "一三", [50, 900, 80, 1000]),                 # vertical, bottom left
        ln(8, "noise", "印", [30, 500, 60, 560], ["low_conf"]),
    ]


def _setup_page(tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    (out / "lines.jsonl").write_text("\n".join(json.dumps(l, ensure_ascii=False) for l in _page()), encoding="utf-8")
    return out


def test_reading_order_right_to_left_header_first():
    assert [l["idx"] for l in reading_order(_page())] == [6, 0, 1, 2, 3, 4, 5, 7, 8]


def test_context_lines_around_a_flagged_column(tmp_path):
    rv = Review(_setup_page(tmp_path), tmp_path / "work")
    rows = rv.items()
    assert [(r["idx"], r["ctx"]) for r in rows] == [(0, True), (1, True), (2, False), (3, True), (4, True)]
    assert rows[0]["anchors"] == ["5:2"] and rows[0]["kind"] == "body"
    every = rv.items(every=True)                           # the all-lines switch: the rest of the page as well
    assert [r["key"] for r in every] == rv.order and [r["key"] for r in every if not r["ctx"]] == ["5:2"]
    d = rv.detail("5:2")
    assert [n["key"] for n in d["before"]] == ["5:0", "5:1"] and [n["key"] for n in d["after"]] == ["5:3", "5:4"]
    assert d["anchor"] and not rv.detail("5:3")["anchor"]
    d = rv.detail("5:0")                                   # first column: the running title comes before it
    assert [n["key"] for n in d["before"]] == ["5:6"]
    assert [n["key"] for n in rv.detail("5:8")["before"]] == ["5:5", "5:7"]


def test_context_line_edit_and_apply(tmp_path):
    out = _setup_page(tmp_path)
    rv = Review(out, tmp_path / "work")
    assert rv.save("5:1", "乙。", True, "quan")              # a context body line, no chips: the whole line
    assert rv.save("5:8", "", True, "quan")                  # a noise line outside the list can be cleared too
    res = rv.apply()
    assert res["applied"] == 2 and res["left"] == 1          # only the flagged column is left
    lines = {l["idx"]: l for l in map(json.loads, (out / "lines.jsonl").read_text(encoding="utf-8").splitlines())}
    assert lines[1]["text"] == "乙。" and lines[1]["flags"] == ["reviewed"] and lines[8]["text"] == ""
    rows = {r["key"]: r for r in Review(out, tmp_path / "work").items()}
    assert rows["5:1"]["ctx"] and rows["5:1"]["applied"] and not rows["5:2"]["ctx"]
    assert [r["key"] for r in rows.values() if not r["ctx"]] == ["5:2"]   # a corrected context line stays context
