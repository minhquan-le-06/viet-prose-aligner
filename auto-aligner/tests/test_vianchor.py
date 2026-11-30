"""Việt-anchored books (Thiền uyển tập anh): punctuation, units, sections, lattice, second pass."""
from auto_aligner import align, hanviet as hv, pass2, punct, signals, vianchor


def test_line_marks_keeps_every_character():
    lines = [{"page": 1, "idx": 0, "text": "師曰何"}, {"page": 1, "idx": 1, "text": "也僧無對"}]
    marks = lambda t: ["。" if c in "曰也對" else "" for c in t]  # noqa: E731
    rows = punct.line_marks([lines], marks)
    assert rows[0]["marks"] == [[2, "。"]]
    assert rows[1]["marks"] == [[1, "。"], [4, "。"]]


def test_lead_in_is_a_unit_of_its_own():
    text = "Sư đáp: – Không biết. Tăng lại hỏi."
    assert [text[a:b] for a, b in vianchor.split_vi_units(text)] == ["Sư đáp: –", "Không biết.", "Tăng lại hỏi."]


def test_biography_title():
    assert vianchor.vi_name({"text": "Thiền sư VÔ NGÔN THÔNG", "heading": False}) == "VÔ NGÔN THÔNG"
    assert vianchor.vi_name({"text": "Thiền sư họ Trịnh, vốn người Quảng Châu", "heading": False}) is None


def test_name_is_found_and_a_mere_mention_loses():
    text = "無言通禪師" + "甲" * 200 + "善會" + "乙" * 20 + "善會禪師" + "丙" * 200
    cands = [vianchor.candidates("VÔ NGÔN THÔNG", text, {0}), vianchor.candidates("THIỆN HỘI", text, {227})]
    got = vianchor.monotone(cands, [0, 900], 1800, len(text))
    assert got == [0, text.index("善會禪師")]


def _unit(side, k, text, **kw):
    return {"id": f"{side}{k}", "side": side, "sec": "1.1", "text": text, **kw}


def test_vi_anchor_lattice_has_a_to_one_beads():
    zh = [_unit("zh", k, t, zsent=k) for k, t in enumerate(["姓鄭氏。", "少慕空學。", "不治家產。"])]
    vi = [_unit("vi", 0, "Sư họ Trịnh, thuở nhỏ ham học Không, không lo gia sản.", sent=0)]
    f = signals.section_features("1.1", [0, 1, 2], [0], zh, vi, {}, None, hv.Overlap([vi[0]["text"]]), 12,
                                 max_d=50, max_vi=1, max_zh=align.MAX_ZH)
    assert f["anchor"] == "vi"
    assert (0, 0, 3, 1) in {tuple(map(int, b)) for b in f["beads"]}


def test_second_pass_links_only_null_rows():
    zids, vids = ["z0", "z1", "z2", "z3"], ["v0", "v1"]
    rows = [{"zh": ["z0"], "vi": []}, {"zh": ["z1"], "vi": []}, {"zh": ["z2", "z3"], "vi": ["v1"]},
            {"zh": [], "vi": ["v0"]}]
    beads = pass2.leftover_beads(zids, vids, rows, max_a=8)
    assert sorted(beads) == [(0, 0, 1, 1), (0, 0, 2, 1), (1, 0, 1, 1)]
    got = pass2.pick([(3.0, (0, 0, 2, 1)), (4.0, (1, 0, 1, 1)), (1.0, (0, 0, 1, 1))], thr=2.0)
    assert got == [(4.0, (1, 0, 1, 1))]
    pass2.annotate(rows, ["z1"], ["v0"], 4.0)
    assert rows[1]["swap"]["vi"] == ["v0"] and rows[3]["swap_to"] == ["z1"] and "tag" not in rows[2]


def test_phien_am_is_taken_out_only_above_a_translation_mark():
    def vi(text, verse=False):
        return {"sec": "1.1", "heading": False, "text": text, "verse": verse, "page": 1, "idx": 0}

    zh = [{"sec": "1.1", "text": "師云晝則金烏照夜來玉兔明"}]
    lines = [vi("Sư đáp:"), vi("Trú tắc kim ô chiếu", True), vi("Dạ lai ngọc thỏ minh", True), vi("Dịch:"),
             vi("Ngày thì vầng ô chiếu", True), vi("Tăng lại hỏi: –")]
    kept, pa, unfound = vianchor.split_phien_am(lines, zh)
    assert [ln["text"] for ln in pa] == ["Trú tắc kim ô chiếu", "Dạ lai ngọc thỏ minh"]
    assert [ln["text"] for ln in kept] == ["Sư đáp:", "Ngày thì vầng ô chiếu", "Tăng lại hỏi: –"]
    assert not unfound and kept[1]["brk"] and kept[2]["brk"]
    # a quotation without a translation is the Việt text itself
    kept, pa, _ = vianchor.split_phien_am([vi("Trú tắc kim ô chiếu", True)], zh)
    assert len(kept) == 1 and not pa
    units = [{"sec": "1.1", "text": "晝則金烏照。"}, {"sec": "1.1", "text": "夜來玉兔明。"}]
    assert vianchor.attach_phien_am(units, [vi("Trú tắc kim ô chiếu"), vi("Dạ lai ngọc thỏ minh")]) == 0
    assert [u["pa"] for u in units] == ["Trú tắc kim ô chiếu", "Dạ lai ngọc thỏ minh"]
