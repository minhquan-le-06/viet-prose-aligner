from auto_aligner.clean import clean_vi, clean_zh


def vi(page, idx, text, kind="body", flags=(), box=(400, 0, 2000, 70)):
    return {"page": page, "idx": idx, "text": text, "kind": kind, "flags": list(flags), "box": list(box)}


def zh(page, idx, text, kind="body", para=False, x=1000):
    return {"page": page, "idx": idx, "text": text, "kind": kind, "para": para, "box": [x, 300, x + 50, 2000]}


def roles(lines):
    return [(ln["text"], ln["role"]) for ln in lines]


def test_vi_structure_title_phien_am_and_fake_heading():
    raw = [vi(1, 0, "HỒI MỘT", "heading"), vi(1, 1, "TIẾT THỨ NHẤT", "heading"),
           vi(1, 2, "Hoàng Hưu tị loạn,", flags=["verse"]), vi(1, 3, "Nghĩa là:"),
           vi(1, 4, "Hoàng Hưu tránh loạn,", flags=["verse"]),
           vi(1, 5, "Hồi bấy giờ cụ đi chợ.", "heading"), vi(1, 6, "Thật là:"),
           vi(1, 7, "Ngư tiên trình tửu điểm,", flags=["verse"]), vi(1, 8, "Long phấn tứ phủ đình.", flags=["verse"]),
           vi(1, 9, "Nghĩa là:"), vi(1, 10, "Cá ngon bày quán rượu,", flags=["verse"])]
    lines, rep = clean_vi(raw, (1, 1))
    assert roles(lines) == [
        ("HỒI MỘT", "hoi"), ("TIẾT THỨ NHẤT", "tiet"), ("Hoàng Hưu tị loạn,", "title"), ("Nghĩa là:", "title"),
        ("Hoàng Hưu tránh loạn,", "title"), ("Hồi bấy giờ cụ đi chợ.", "body"), ("Thật là:", "body"),
        ("Ngư tiên trình tửu điểm,", "phien_am"), ("Long phấn tứ phủ đình.", "phien_am"),
        ("Nghĩa là:", "connective"), ("Cá ngon bày quán rượu,", "verse")]
    assert rep["sections"] == ["1.1"] and lines[5]["sec"] == "1.1"


def test_vi_numbered_footnote_after_gap_is_dropped_and_unglued():
    raw = [vi(1, 0, "HỒI MỘT", "heading"), vi(1, 1, "TIẾT THỨ NHẤT", "heading"),
           vi(1, 2, "Cụ đi.", box=(400, 100, 2000, 170)),
           vi(1, 3, "Ai ngờ non tây. 1. Ý", box=(400, 170, 2000, 240)),
           vi(1, 4, "1. Ý nói Phan Ngạn.", box=(400, 300, 2000, 370)), vi(1, 5, "Văn Khuê.", box=(400, 370, 900, 440)),
           vi(1, 6, "27", "page_no")]
    lines, rep = clean_vi(raw, (1, 1))
    assert [ln["reason"] for ln in lines[4:6]] == ["footnote_zone", "footnote_zone"]
    assert lines[3]["text"] == "Ai ngờ non tây."


def test_vi_paragraph_indent():
    raw = [vi(1, 0, "HỒI MỘT", "heading"), vi(1, 1, "TIẾT THỨ NHẤT", "heading")]
    xs = [370, 365, 470, 368, 372, 366]
    raw += [vi(1, 2 + i, f"dòng {i}", box=(x, 100 * i, 2000, 100 * i + 70)) for i, x in enumerate(xs)]
    lines, _ = clean_vi(raw, (1, 1))
    assert [ln["para"] for ln in lines[2:]] == [False, False, True, False, False, False]


def test_zh_running_heads_jiaokanji_and_page_numbers():
    raw = [zh(1, 0, "第一回", "heading", x=1300), zh(1, 1, "第一節天之轉也", "heading", x=1200),
           zh(1, 2, "天地生我祖享。(二八七)", para=True, x=1100), zh(1, 3, "第一回第一節天之轉也", "heading", x=150),
           zh(2, 0, "「案」原作「安」，據文意改。", x=900),  # note column read before its marker
           zh(2, 1, "時老翁父子卧在廬外。", x=1300), zh(2, 2, "【校勘記】", x=1000), zh(2, 3, "好學近乎知", "noise")]
    lines, rep = clean_zh(raw, (1, 2))
    assert roles(lines) == [
        ("第一回", "hoi"), ("第一節天之轉也", "tiet"), ("天地生我祖享。", "body"), ("第一回第一節天之轉也", "drop"),
        ("「案」原作「安」，據文意改。", "drop"), ("時老翁父子卧在廬外。", "body"), ("【校勘記】", "drop"),
        ("好學近乎知", "drop")]
    assert lines[2]["para"] and rep["running_heads"] == 1
