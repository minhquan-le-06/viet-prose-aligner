from auto_aligner.segment import split_vi, split_vi_clauses, split_zh, units, zh_semi


def cut(text, split):
    return [text[a:b] for a, b in split(text)]


def test_zh_keeps_closing_quote_with_sentence():
    t = "耕者曰：「吾鄉人也。」老人曰：「今往大同？」遂行。"
    assert cut(t, split_zh) == ["耕者曰：「吾鄉人也。」", "老人曰：「今往大同？」", "遂行。"]


def test_zh_does_not_split_on_comma_or_colon():
    assert cut("天地生我祖享，玉嶺之山高：藍江之水秀。", split_zh) == ["天地生我祖享，玉嶺之山高：藍江之水秀。"]


def test_vi_splits_on_uppercase_after_terminator():
    t = "Bác người ở đâu?”. Người thợ cày đáp. Cụ già đi tiếp"
    assert cut(t, split_vi) == ["Bác người ở đâu?”.", "Người thợ cày đáp.", "Cụ già đi tiếp"]


def test_vi_no_split_before_lowercase_or_inside_number():
    t = "Trời chuyển, đất rung... và rồi 1.000 người đến; họ ở lại."
    assert cut(t, split_vi) == [t]


def test_vi_list_numbers_and_initials_do_not_split():
    t = "Sai quân: 1. Một doanh hộ vệ. 2. Một doanh tuần hành. Nguyễn V. Tâm đi."
    assert cut(t, split_vi) == ["Sai quân: 1. Một doanh hộ vệ.", "2. Một doanh tuần hành.", "Nguyễn V. Tâm đi."]


def _ln(page, idx, text, role="body", para=False, sec="1.1"):
    return {"page": page, "idx": idx, "text": text, "role": role, "para": para, "sec": sec}


def test_units_cross_page_and_keep_provenance():
    lines = [_ln(1, 0, "Cụ già đi", para=True), _ln(1, 1, "x", role="drop"), _ln(2, 0, "tiếp. Trời tối.")]
    us = units(lines, "vi")
    assert [u["text"] for u in us] == ["Cụ già đi tiếp.", "Trời tối."]
    assert us[0]["src"] == [[1, 0, 0, 9], [2, 0, 0, 5]]
    assert us[1]["src"] == [[2, 0, 6, 15]]


def test_units_break_at_paragraph_and_verse():
    lines = [_ln(1, 0, "Chỉ thấy", para=True), _ln(1, 1, "Cá ngon,", role="verse"),
             _ln(1, 2, "Thịt nhừ.", role="verse"), _ln(1, 3, "Rồi đi")]
    us = units(lines, "vi")
    assert [(u["text"], u["kind"], u["para"], u["sent"]) for u in us] == [
        ("Chỉ thấy", "prose", 0, 1), ("Cá ngon,", "verse", 1, 2), ("Thịt nhừ.", "verse", 1, 2), ("Rồi đi", "prose", 2, 3)]


# ---- Hán sentences: ； no longer cuts, its offsets are kept as `semi`

def test_zh_semicolon_does_not_cut_and_is_kept_as_hint():
    t = "山高；水長；人和。天晴。"
    assert cut(t, split_zh) == ["山高；水長；人和。", "天晴。"]
    assert zh_semi("山高；水長；人和。") == [3, 6]
    assert zh_semi("山高水長；") == []  # a final ； is not a split point
    us = units([_ln(1, 0, "山高；水長。天晴。", para=True)], "zh")
    assert [(u["text"], u["semi"]) for u in us] == [("山高；水長。", [3]), ("天晴。", [])]


# ---- Việt clauses

def clauses(t):
    return [t[a:b] for a, b in split_vi_clauses(t)]


def test_vi_clauses_cut_at_punctuation():
    assert clauses("Vua ưng thuận, sai chọn ngày; rồi nói: hãy đi ngay. Quân đi!") == [
        "Vua ưng thuận,", "sai chọn ngày;", "rồi nói:", "hãy đi ngay.", "Quân đi!"]


def test_vi_clauses_guards():
    assert clauses("Sinh năm Mậu Thìn (1508, tức năm ấy), ông đi xa.") == ["Sinh năm Mậu Thìn (1508, tức năm ấy),", "ông đi xa."]
    assert clauses("Tổng cộng 1,5 vạn quân và 1.000 ngựa, đều đến.") == ["Tổng cộng 1,5 vạn quân và 1.000 ngựa,", "đều đến."]
    assert clauses("Nguyễn V. Tâm đi trước, ta theo sau.") == ["Nguyễn V. Tâm đi trước,", "ta theo sau."]
    # clauses under 2 syllables are merged into a neighbour
    assert clauses("Ồ, ông lại đến, thật.") == ["Ồ, ông lại đến, thật."]
    assert clauses("Ông lại đến, thật.") == ["Ông lại đến, thật."]


def test_vi_quoted_speech_is_cut_too():
    t = "Ông nói: “Quyền sinh sát do bề trên, tôi không bất trung.”"
    assert clauses(t) == ["Ông nói:", "“Quyền sinh sát do bề trên,", "tôi không bất trung.”"]


def test_vi_clause_units_rejoin_to_sentence():
    lines = [_ln(1, 0, "Trời chuyển, đất rung, và rồi người đến. Họ ở lại, không đi.", para=True)]
    us = units(lines, "vi")
    by = {}
    for u in us:
        by.setdefault(u["sent"], []).append(u["text"])
    assert [" ".join(v) for v in by.values()] == [u["text"] for u in units(lines, "vi", clauses=False)]
    assert [len(v) for v in by.values()] == [3, 2]


# ---- unterminated titles / dates / closings are units of their own

def _zl(idx, text, alone=None, para=False):
    return {"page": 1, "idx": idx, "text": text, "role": "body", "para": para, "sec": "1.1", "alone": alone}


def _zt(lines):
    return [u["text"] for u in units(lines, "zh")]


def test_zh_demoted_heading_is_own_unit():
    lines = [_zl(0, "（第四回第三節成祖書招）", "heading", para=True), _zl(1, "成祖遣使。")]
    assert _zt(lines) == ["（第四回第三節成祖書招）", "成祖遣使。"]


def test_zh_split_date_is_one_unit_and_cut_from_closing():
    lines = [_zl(0, "不可緩忽。兹書", "closing", para=True), _zl(1, "崇康十一年", "date"), _zl(2, "月", "date"),
             _zl(3, "日", "date"), _zl(4, "晉公拆而讀之，怒曰：")]
    assert _zt(lines) == ["不可緩忽。", "兹書", "崇康十一年月日", "晉公拆而讀之，怒曰："]


def test_zh_closing_without_date_still_cuts():
    lines = [_zl(0, "伏候聖旨。謹表", "closing", para=True), _zl(1, "臣某頓首。")]
    assert _zt(lines) == ["伏候聖旨。", "謹表", "臣某頓首。"]


def test_zh_wrapped_column_mid_sentence_not_cut():
    lines = [_zl(0, "「我可戰乎？」雄國", para=True), _zl(1, "公曰：「可。」")]
    assert _zt(lines) == ["「我可戰乎？」", "雄國公曰：「可。」"]


def test_clean_flags_alone_and_junk():
    from auto_aligner.clean import clean_zh
    raw = [{"page": 9, "idx": i, "text": t, "kind": k, "box": [0, 0, 10, 10]} for i, (t, k) in enumerate([
        ("第一回", "heading"), ("第一節", "heading"), ("勸其無讓。兹書", "body"), ("永定元年", "body"), ("月日。", "body"),
        ("二八五", "body"), ("好學", "body"), ("顺化鎮好學近平知PD", "body"), ("我可戰乎？雄國", "body"), ("日", "body")])]
    lines, rep = clean_zh(raw, (1, 99))
    by = {ln["text"]: ln for ln in lines}
    assert by["勸其無讓。兹書"]["alone"] == "closing"
    assert by["永定元年"]["alone"] == "date" and by["月日。"]["alone"] == "date"
    assert by["二八五"]["reason"] == "ocr_page_no" and by["好學"]["reason"] == "watermark"
    assert "顺化鎮" in by and by["顺化鎮"]["role"] == "body" and by["顺化鎮"]["alone"] is None
    assert by["我可戰乎？雄國"]["alone"] is None
    assert by["日"]["alone"] is None  # a bare 日 not after a date line is not a date
    assert len(rep["junk"]["page_no"]) == 1 and len(rep["junk"]["watermark"]) == 2
