from ocr_zh.cli import _region_postfix, _suspect_items


def _ln(kind, text):
    return {"kind": kind, "text": text, "flags": []}


def test_second_page_loses_title_and_ann():
    merged = {1: [_ln("title_zh", "自述二首"), _ln("poem_zh", "自覺年方志學秋")],
              2: [_ln("title_zh", "男兒自有顯揚事"), _ln("ann_zh", "肯作昂藏一丈夫")]}
    reg = {"1": {"item_id": "T001", "kind": "zh"}, "2": {"item_id": "T001", "kind": "zh"}}
    _region_postfix(merged, reg)
    assert merged[1][0]["kind"] == "title_zh"
    assert [x["kind"] for x in merged[2]] == ["poem_zh", "poem_zh"]


def test_repeated_phrase_flags_item():
    rows = [_ln("poem_zh", "辛書焉壁若馮以事"), _ln("poem_zh", "於辛書焉壁若馮"), _ln("poem_zh", "而於辛書焉壁若")]
    assert _suspect_items({"T017": rows, "T001": [_ln("poem_zh", "自覺年方志學秋")]}) == {"T017"}
