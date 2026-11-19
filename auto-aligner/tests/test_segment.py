from auto_aligner.segment import split_vi, split_zh, units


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
    assert [(u["text"], u["kind"], u["para"]) for u in us] == [
        ("Chỉ thấy", "prose", 0), ("Cá ngon, Thịt nhừ.", "verse", 1), ("Rồi đi", "prose", 2)]
