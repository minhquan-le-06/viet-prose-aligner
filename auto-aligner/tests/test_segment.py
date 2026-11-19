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
