"""Review page, no server and no models: reader lookup by box, page-text spans, Apply on a temp workdir."""

import json

from ocr_vi import cli, review


def test_vietocr_text_picks_the_overlapping_line():
    alt = {"lines": [{"x0": 0, "y0": 0, "x1": 100, "y1": 40, "vt": "a"},
                     {"x0": 0, "y0": 50, "x1": 100, "y1": 90, "vt": "b"}]}
    assert review.vietocr_text(alt, [2, 52, 98, 88]) == "b"
    assert review.vietocr_text(alt, [500, 500, 600, 540]) == ""
    assert review.vietocr_text(None, [0, 0, 1, 1]) == ""


def test_span_text_widens_over_a_word_the_reader_changed():
    page = "Mở đầu câu chuyện. tới eo Chó Đẻ ngược thấy rừng cây um tùm, đường sá hoang vắng. Hết."
    line = "tới eo Chó Đẻ, ngược thấy rừng cây um tùm, đường sá hoang vắng."
    got = review.span_text(line, page)
    assert got.startswith("tới eo") and got.endswith("hoang vắng.")
    assert review.span_text(line, "") == ""


def make_workdir(tmp_path, text="tới eo Chó Đẻ"):
    ocr = tmp_path / "ocr"
    ocr.mkdir()
    box = [100.0, 200.0, 900.0, 260.0]
    line = {"x0": box[0], "y0": box[1], "x1": box[2], "y1": box[3], "text": text, "conf": 0.9, "vertical": False,
            "engine": "e", "kind": "body", "flags": ["ocr_disagree"]}
    other = dict(line, y0=300.0, y1=360.0, text="khác", flags=[])
    (ocr / "vi_0008.json").write_text(json.dumps({"dpi": 300, "lines": [other, line]}), encoding="utf-8")
    return box


def test_apply_writes_by_box_and_removes_the_flag(tmp_path):
    box = make_workdir(tmp_path)
    cache = {"pdf": None, "items": {"8:0": {"page": 8, "idx": 0, "box": box, "merged": "tới eo Chó Đẻ",
                                            "text": "tới eo Chó Đẻ,", "status": "fixed", "applied": False}}}
    res = review.apply_reviews(tmp_path, cache)
    assert res == {"applied": 1, "conflicts": []}
    lines = json.loads((tmp_path / "ocr" / "vi_0008.json").read_text(encoding="utf-8"))["lines"]
    assert lines[1]["text"] == "tới eo Chó Đẻ," and lines[1]["flags"] == ["reviewed"]
    assert lines[0]["text"] == "khác"
    assert cache["items"]["8:0"]["applied"] is True
    assert review.apply_reviews(tmp_path, cache)["applied"] == 0      # already applied: nothing to do


def test_apply_reports_a_conflict_when_the_line_changed(tmp_path):
    box = make_workdir(tmp_path, text="văn bản mới")
    cache = {"pdf": None, "items": {"8:0": {"page": 8, "idx": 0, "box": box, "merged": "tới eo Chó Đẻ",
                                            "text": "x", "status": "ok", "applied": False}}}
    assert review.apply_reviews(tmp_path, cache) == {"applied": 0, "conflicts": ["8:0"]}
    assert not cache["items"]["8:0"]["applied"]


def test_review_cache_can_live_in_named_book_state(tmp_path):
    state = tmp_path / "review" / "tbung" / "alice.json"
    cache = {"pdf": "shared.pdf", "items": {"1:2": {"status": "ok"}}}
    review.write_cache(tmp_path, cache, state)
    assert review.read_cache(tmp_path, state) == cache


def test_bundle_round_trips_region_map(tmp_path):
    from ocr_vi import cli
    import zipfile

    work = tmp_path / "work"
    work.mkdir()
    regions = {"regions": {"1": {"page": 103, "item_id": "T001", "kind": "vi"}}}
    (work / "tbung_regions.json").write_text(json.dumps(regions), encoding="utf-8")
    bundle = tmp_path / "bundle.zip"
    args = cli.argparse.Namespace(out=str(bundle), workdir=str(work), pages="")
    assert cli.cmd_bundle(args) == 0
    with zipfile.ZipFile(bundle) as z:
        assert json.loads(z.read("tbung_regions.json")) == regions
    imported = tmp_path / "imported"
    cli.cmd_import(cli.argparse.Namespace(src=str(bundle), workdir=str(imported)))
    assert json.loads((imported / "tbung_regions.json").read_text(encoding="utf-8")) == regions
