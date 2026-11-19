from auto_aligner import hanviet as hv


def test_tone_placement_independent():
    assert hv.syl_key("hoà") == hv.syl_key("hòa") == hv.syl_key("Hoà")
    assert hv.syl_key("đông") != hv.syl_key("dông")


def test_readings_cover_common_and_variant_chars():
    assert hv.syl_key("thiên") in hv.readings("天")
    assert hv.syl_key("dĩ") in hv.readings("以")
    assert hv.readings("却")  # variant of 卻, borrowed via Unihan variants


def test_entities_and_find_han():
    ents = hv.vi_entities("Thủy tổ họ Nguyễn Cảnh là Cảnh Lữ, người phường Thiên Lý.")
    assert ("nguyên3", "canh4") in ents and ("thiên0", "ly2") in ents
    assert ("thuy3",) not in ents  # sentence-initial single capital is not a name
    assert hv.find_han(hv.vi_entities("ông Lê Lợi")[0], "黎利起兵")


def test_numbers():
    assert hv.han_numbers("經已十年，三百人") == {10, 300}
    assert hv.vi_numbers("đã mười năm, ba trăm người") == {10, 300}
    assert hv.vi_numbers("năm ấy") == set()


def test_overlap_weights_rare_syllables():
    ov = hv.Overlap(["chi là vậy", "chi thế", "Lam Sơn khởi nghĩa"])
    rec, _ = ov.score(hv.han_chars("藍山"), set(hv.vi_syllables("Lam Sơn")))
    assert rec == 1.0
    rec, _ = ov.score(hv.han_chars("藍山"), set(hv.vi_syllables("chi là")))
    assert rec == 0.0
