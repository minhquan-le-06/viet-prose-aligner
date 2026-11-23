import importlib.util
import json
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "tools" / "tbung_regions.py"
spec = importlib.util.spec_from_file_location("tbung_regions", SCRIPT)
tbung_regions = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tbung_regions)


def test_region_map_keeps_han_and_phonetic_and_ignores_skip(tmp_path):
    path = tmp_path / "regions.json"
    path.write_text(json.dumps({"pages": {"18": [
        {"kind": "zh", "item_id": "T001", "box": [0, 0, 10, 10]},
        {"kind": "vi", "item_id": "T001", "box": [10, 0, 20, 10]},
        {"kind": "skip", "item_id": "T001", "box": [0, 10, 20, 20]},
    ]}}), encoding="utf-8")
    got = tbung_regions.load_regions(path)
    assert [r["kind"] for r in got[18]] == ["zh", "vi"]
    assert [r["item_id"] for r in got[18]] == ["T001", "T001"]


def test_item_list_can_span_pages_and_fuzzy_labels_are_detected(tmp_path):
    path = tmp_path / "items.json"
    path.write_text(json.dumps([{
        "item_id": "T001",
        "han_rows": [{"page": 103, "bbox": [20, 100, 400, 140]}],
        "pa": [{"page": 104, "bbox": [30, 220, 430, 250], "role": "verse"}],
    }]), encoding="utf-8")
    got = tbung_regions.load_regions(path)
    assert got[103][0]["kind"] == "zh" and got[103][0]["item_id"] == "T001"
    assert got[104][0]["kind"] == "vi" and got[104][0]["item_id"] == "T001"
    assert tbung_regions.label_kind("Phien am:") == "PA"


def test_ink_grid_detects_regular_cjk_character_gaps():
    import numpy as np

    ink = np.zeros((45, 180), dtype=bool)
    for x in (8, 48, 88, 128):
        ink[3:42, x:x + 25] = True
    assert tbung_regions.han_grid(ink, cx=90, W=180)


def test_auto_reference_comparison_reports_remaining_row_mismatches():
    detected = [{"item_id": "T001", "han_rows": [{}] * 8, "pa": [{"role": "verse"}] * 8}]
    reference = detected + [{"item_id": "T058", "han_rows": [{}] * 16,
                             "pa": [{"role": "verse"}] * 22}]
    got = tbung_regions.compare_items(detected + [reference[1]], reference)
    assert got["same_ids"] and got["detected_mismatches"] == got["reference_mismatches"] == ["T058"]


def test_vi_crop_stops_before_the_next_item_label():
    label = {"bb": [20, 100, 80, 120]}
    following = {"bb": [20, 210, 80, 230]}
    box = tbung_regions.clip_vi_box_after_label([10, 80, 90, 260], label, [label, following])
    assert box == [10, 80, 90, 208]
