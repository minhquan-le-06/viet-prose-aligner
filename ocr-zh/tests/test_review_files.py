"""review/<name>.json: kept in git per person, applied again whenever the pages are exported."""

import json
import zipfile

from ocr_zh import cli
from ocr_zh.review.core import Review, apply_reviews, load_reviews


def line(text, flags=()):
    return {"page": 1, "kind": "body", "text": text, "flags": list(flags), "edits": [], "para": False, "box": [0, 0, 1, 1]}


def item(orig, text, at, done=True):
    return {"page": 1, "idx": 1, "orig": orig, "base": orig, "text": text, "flags": ["char_disagree"], "edits": [],
            "done": done, "applied": False, "by": "q", "at": at}


def write(folder, name, items):
    folder.mkdir(exist_ok=True)
    (folder / name).write_text(json.dumps({"items": items}, ensure_ascii=False), encoding="utf-8")


def test_review_is_applied_again_on_a_fresh_export(tmp_path):
    write(tmp_path, "quan.json", {"1:1": item("天地。", "大地。", "2026-11-12T10:00:00")})
    pages = {1: [line("第一回"), line("天地。", ["char_disagree"]), line("後世。")]}
    done, conflicts = apply_reviews(pages, tmp_path)
    assert (done, conflicts) == (1, [])
    assert pages[1][1]["text"] == "大地。" and pages[1][1]["flags"] == ["reviewed"]
    assert pages[1][2]["flags"] == []
    assert apply_reviews(pages, tmp_path) == (0, [])             # nothing left to do the second time


def test_drafts_are_not_applied_and_the_later_review_wins(tmp_path):
    write(tmp_path, "a.json", {"1:1": item("天地。", "甲地。", "2026-11-12T09:00:00")})
    write(tmp_path, "b.json", {"1:1": item("天地。", "乙地。", "2026-11-12T10:00:00")})
    assert load_reviews(tmp_path)["1:1"]["file"] == "b.json"
    write(tmp_path, "c.json", {"1:1": item("天地。", "丙地。", "2026-11-12T11:00:00", done=False)})
    assert load_reviews(tmp_path)["1:1"]["text"] == "乙地。"


def test_changed_machine_text_is_a_conflict_not_an_overwrite(tmp_path):
    write(tmp_path, "quan.json", {"1:1": item("天地。", "大地。", "2026-11-12T10:00:00")})
    pages = {1: [line("第一回"), line("天下。", ["punct_added"])]}
    done, conflicts = apply_reviews(pages, tmp_path)
    assert done == 0 and pages[1][1]["text"] == "天下。" and len(conflicts) == 1
    assert conflicts[0].split("\t")[:3] == ["1", "1", "quan.json"]


def test_review_state_can_live_in_a_chosen_file(tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    (out / "lines.jsonl").write_text(json.dumps({**line("天地。", ["char_disagree"]), "idx": 1}, ensure_ascii=False), encoding="utf-8")
    state = tmp_path / "review" / "quan.json"
    rv = Review(out, tmp_path / "work", state)
    assert rv.save("1:1", "大地。", True, "quan") and state.exists() and not (out / "review_state.json").exists()
    assert load_reviews(state.parent)["1:1"]["by"] == "quan"


def test_bundle_by_pages_carries_a_review_file(tmp_path):
    work = tmp_path / "work"
    for p in (8, 9, 40):
        for r in ("cols", "hpage"):
            f = work / "ocr_alt" / r / f"han_{p:04d}.json"
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text("{}", encoding="utf-8")
    write(tmp_path / "review", "quan.json", {})
    z = tmp_path / "nop.zip"
    args =cli.argparse.Namespace(out=str(z), workdir=str(work), pages="8-9", review=[str(tmp_path / "review" / "quan.json")])
    assert cli.cmd_bundle(args) == 0
    names = sorted(zipfile.ZipFile(z).namelist())
    assert "review/quan.json" in names and not any("0040" in n for n in names) and sum("han_0008" in n for n in names) == 2
    other = tmp_path / "other"
    assert cli.cmd_import(cli.argparse.Namespace(src=str(z), workdir=str(other / "work"), review_dir=str(other / "review"))) == 0
    assert (other / "review" / "quan.json").exists() and (other / "work/ocr_alt/cols/han_0009.json").exists()


def test_bundle_round_trips_region_map(tmp_path):
    work = tmp_path / "work"
    work.mkdir()
    regions = {"regions": {"1": {"page": 103, "item_id": "T001", "kind": "zh"}}}
    (work / "tbung_regions.json").write_text(json.dumps(regions), encoding="utf-8")
    z = tmp_path / "regions.zip"
    assert cli.cmd_bundle(cli.argparse.Namespace(out=str(z), workdir=str(work), pages="", review=[])) == 0
    other = tmp_path / "other"
    assert cli.cmd_import(cli.argparse.Namespace(src=str(z), workdir=str(other / "work"), review_dir=str(other / "review"))) == 0
    assert json.loads((other / "work" / "tbung_regions.json").read_text(encoding="utf-8")) == regions
