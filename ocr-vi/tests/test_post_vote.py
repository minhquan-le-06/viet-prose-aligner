"""Việt OCR ensemble, text-only parts (no models): reader-A line combination and the page vote."""

from ocr_vi.post import combine_line, curly, fix_stop_final
from ocr_vi.vote import clean_vlm, merge_page


def line(text, y, x0=100, x1=900, kind="body"):
    return {"x0": x0, "y0": y, "x1": x1, "y1": y + 40, "text": text, "conf": 0.9, "kind": kind, "flags": []}


def test_stop_final_gets_underdot():
    assert fix_stop_final("Thoat") == "Thoạt"
    assert fix_stop_final("gat") == "gạt"
    assert fix_stop_final("găp") == "gặp"
    assert fix_stop_final("cách") == "cách"      # already has a tone
    assert fix_stop_final("chay") == "chay"      # not stop-final: needs context, left alone


def test_marker_junk_keeps_the_full_stop():
    # VietOCR reads the superscript note number as '?'; the sentence mark after it must survive
    vt = "lại lánh vào làng tuân lý, huyện hương sơn, thuộc hoan châu ?. hồi"
    s2s = "lại lánh vào làng Tuân Lý, huyện Hương Sơn, thuộc Hoan Châu . Hồi"
    pp = "li lánh vào làng Tuân L, huyn Hương Sn, thuc Hoan Châu 7. Hi"
    assert combine_line(vt, vt, vt, s2s, pp) == "lại lánh vào làng Tuân Lý, huyện Hương Sơn, thuộc Hoan Châu. Hồi"


def test_quotes_and_marks_come_from_pp():
    vt = "Đẻ chỉ tay nói: ?Đây chẳng phải là nơi tiên nhân của anh hóa thân"
    pp = 'Đé chi tay nói: "Đây chăng phái là noi tiên nhân cúa anh hóa thân'
    assert combine_line(vt, vt, vt, vt, pp) == "Đẻ chỉ tay nói: “Đây chẳng phải là nơi tiên nhân của anh hóa thân"
    vt = "trời sẽ báo đáp.\" Nói xong từ biệt ra về."
    pp = 'tri sē báo đáp!" Nói xong t bit ra vé.'
    assert combine_line(vt, vt, vt, vt, pp) == "trời sẽ báo đáp!” Nói xong từ biệt ra về."


def test_diacritic_vote_needs_two_crops():
    assert combine_line("con hồ không nữ", "con hổ không nữ", "con hổ không nữ") == "con hổ không nữ"
    assert combine_line("con hồ", "con hổ", "con hồ") == "con hồ"


def test_without_other_readings_text_is_kept():
    assert combine_line("Cảnh thấy cha không về, vội vàng") == "Cảnh thấy cha không về, vội vàng"


def test_curly():
    assert curly(['"Hôm', 'cả".', "”Đây"]) == ["“Hôm", "cả”.", "“Đây"]


def test_clean_vlm_drops_markers_and_markdown():
    assert clean_vlm("# HỒI MỘT\n\nNgọc Lĩnh $ ^{1} $, nước biếc Lam Giang $ ^{2} $. Đây") == \
        ["HỒI", "MỘT", "Ngọc", "Lĩnh,", "nước", "biếc", "Lam", "Giang.", "Đây"]
    assert clean_vlm("(1601 - 1619), lại") == ["(1601", "-", "1619),", "lại"]


def test_vote_takes_b_and_falls_to_a_when_c_agrees():
    a = [line("Vừa tới eo Chó Đẻ, ngước thấy rừng cây um tùm", 100),
         line("đường sá hoang vắng Đi chưa được mấy bước, bồng nghe", 150)]
    b = "Vừa tới eo Chó Đẻ $ ^{2} $, ngược thấy rừng cây um tùm, đường sá hoang vắng. Đi chưa được mấy bước, bỗng nghe"
    c = "Vừa tới eo Chó Đề 2, ngước thấy rừng cây um tùm, đường sá hoang vắng. Đi chưa được mấy bước, bỗng nghe"
    out, st = merge_page(a, b, c)
    assert out[0]["text"] == "Vừa tới eo Chó Đẻ, ngước thấy rừng cây um tùm,"     # ngược (B) loses to A + C
    assert out[1]["text"] == "đường sá hoang vắng. Đi chưa được mấy bước, bỗng nghe"  # B: full stop and bỗng
    assert st["from_a"] == 1 and st["unresolved"] == 0
    assert out[0]["flags"] == [] and out[1]["flags"] == []
    assert a[0]["text"].endswith("um tùm")          # input not modified


def test_unresolved_word_is_flagged():
    a = [line("ông lão sai đứa cháu dắt một con bò", 100)]
    out, st = merge_page(a, "ông lão sai đưa cháu dắt một con bò", None)
    assert out[0]["text"] == "ông lão sai đưa cháu dắt một con bò" and out[0]["flags"] == ["ocr_disagree"]
    assert st["readers"] == ["vietocr", "hunyuan"]


def test_line_b_missed_keeps_a():
    a = [line("Cảnh dáng vẻ khoan hòa, thích làm việc thiện.", 100),
         line("Cụ già nghe nói, đứng tần ngần hồi lâu, không biết", 150),
         line("1. Nay là chợ Tro, thuộc huyện Nam Đàn.", 900, kind="footnote")]
    out, st = merge_page(a, "Cảnh dáng vẻ khoan hòa, thích làm việc thiện.", None)
    assert out[1]["text"] == a[1]["text"] and out[1]["flags"] == ["ocr_fallback"]
    assert out[2]["text"] == a[2]["text"] and out[2]["flags"] == []     # footnotes are never in the frame
    assert st["fallback_lines"] == 1


def test_long_stray_run_is_dropped():
    a = [line("Thế rồi họ chia tay nhau.", 100)]
    b = "Thế rồi họ chia tay nhau. Một hai ba bốn năm sáu bảy tám chín mười lặp lại vô nghĩa"
    out, st = merge_page(a, b, None)
    assert out[0]["text"] == "Thế rồi họ chia tay nhau." and st["dropped"] > 6


def test_no_vlm_text_returns_a():
    a = [line("Nghĩa là:", 100)]
    out, st = merge_page(a, None, None)
    assert out[0]["text"] == "Nghĩa là:" and st["readers"] == ["vietocr"]


def test_verse_flag():
    a = [line("Được ít lâu, y theo lời hẹn, cụ già lần lối trở lại Đại Đồng. Vừa", 100, 150, 900),
         line("tới chợ Sa Nam chỉ thấy:", 150, 100, 420),
         line("Ngư tiên trình tửu điếm,", 200, 230, 560),
         line("Long phấn tứ phủ đình.", 250, 230, 540),
         line("Nghĩa là:", 300, 150, 280),
         line("Những khách vào ăn uống thoải mái ở đây nếu không phải là", 350, 150, 900)]
    out, _ = merge_page(a, None, None)
    assert [("verse" in ln["flags"]) for ln in out] == [False, False, True, True, False, False]
