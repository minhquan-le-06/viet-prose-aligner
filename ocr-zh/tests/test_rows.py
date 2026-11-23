import numpy as np
from PIL import Image

from ocr_zh.readers import _drift, page_image, row_texts
from ocr_zh.rows import split_poem


def _page(bands, h=1400, w=600):
    g = np.full((h, w), 255, dtype=np.uint8)
    for y0, y1 in bands:
        g[y0:y1, 50:550] = 0
    return g


def test_title_and_eight_rows_are_accepted():
    bands = [(0, 130)] + [(200 + i * 100, 230 + i * 100) for i in range(8)]
    split, why = split_poem(_page(bands))
    assert why == "ok"
    header, poem = split
    assert len(header) == 1 and len(poem) == 8


def test_odd_row_count_is_refused():
    bands = [(0, 130)] + [(200 + i * 100, 230 + i * 100) for i in range(11)]
    split, why = split_poem(_page(bands))
    assert split is None and "rows" in why


def test_drift_rejects_multiline_and_wrong_length():
    assert _drift("男齡妙七四庚行", 7) is None
    assert _drift("男齡妙七四庚行\n堪未兩章文章行", 7) == "multi-line"
    assert _drift("男齡妙七四", 7) == "length 5"
    assert _drift("男齡妙七四", None) is None


def test_retry_replaces_a_misread_row_in_the_same_pass(tmp_path):
    (tmp_path / "pages").mkdir()
    bands = [(0, 130)] + [(200 + i * 100, 230 + i * 100) for i in range(8)]
    Image.fromarray(_page(bands)).save(page_image(tmp_path, 1))
    good = "男齡妙七四庚行"
    calls = {"n": 0}

    def first(crop):      # title fine; poem row 1 comes back as two lines; the rest fine
        calls["n"] += 1
        return "題目" if calls["n"] == 1 else ("男齡\n妙七四庚行" if calls["n"] == 2 else good)

    d = row_texts(tmp_path, 1, first, retry_line=lambda c: good)
    assert d["layout"] == "rows" and d["header"] == 1
    assert d["retried"] == [1] and d["left_bad"] == []
    assert d["rows"][1] == good
