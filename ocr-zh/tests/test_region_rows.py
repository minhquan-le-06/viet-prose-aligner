from ocr_zh.readers import pick_region_rows, rows_look_clean

GOOD = "足躡千重上\n身居第一層\n回頭超下品\n恍若禹門登\n偶因乘雲到巖前"
COLUMN_READ = "層品登巖坦下中千尺些山\n重下門到上松洞三咫描動\n千第一超禹興迎對世辰苔\n重下門到上松洞三咫描動\n千第一超禹興迎對世辰苔"


def test_clean_rows_pass():
    assert rows_look_clean(GOOD.splitlines())


def test_repeated_row_fails():
    assert not rows_look_clean(COLUMN_READ.splitlines())


def test_long_row_fails():
    assert not rows_look_clean(["一二三四", "五六七八", "九十一二三四五六七八九十一二三四五六七八九十"])


def test_qwen_used_when_clean():
    src, rows, voters = pick_region_rows(GOOD, GOOD, GOOD)
    assert src == "qwen" and rows == GOOD.splitlines()
    assert set(voters) == {"hpage", "cols"}


def test_hpage_takes_over_when_qwen_repeats():
    hp = "足躡千重上\n身居第一層\n回頭超下品\n恍若禹門登\n偶因乘雲到巖前"
    src, rows, voters = pick_region_rows(COLUMN_READ, hp, "足躡千重上")
    assert src == "hpage" and rows == hp.splitlines()
    assert "qwen" in voters and "cols" in voters


def test_nothing_clean_keeps_qwen():
    src, rows, _ = pick_region_rows(COLUMN_READ, COLUMN_READ, None)
    assert src == "qwen" and rows == COLUMN_READ.splitlines()


def test_missing_cols_dropped():
    _, _, voters = pick_region_rows(GOOD, None, None)
    assert voters == {}


def test_earlier_qwen_rows_reused(tmp_path):
    import json
    from ocr_zh.readers import _earlier_qwen_text, out_file
    f = out_file(tmp_path, 6)
    f.parent.mkdir(parents=True)
    f.write_text(json.dumps({"engine": "han_ensemble", "lines": [
        {"text": "登佛迹山", "kind": "title_zh"}, {"text": "足躡千重上", "kind": "poem_zh"}]}), encoding="utf-8")
    assert _earlier_qwen_text(tmp_path, 6) == "登佛迹山\n足躡千重上"
    assert _earlier_qwen_text(tmp_path, 7) is None


def test_row_major_misread_loses_to_column_readers():
    cols = "男堪義談識參奮南\n齡未薄常猶與亦天\n妙兩流局人道潛聳\n七章多獨有忘龍角"
    qwen = "男齡妙七四庚行\n堪未兩章文章行\n義薄流多變為世\n學因見獨局常談"
    src, rows, voters = pick_region_rows(qwen, cols, cols)
    assert src == "hpage" and rows == cols.split("\n")
