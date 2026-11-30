from auto_aligner import cli, poetry
from auto_aligner.export import read_xlsx
from auto_aligner.io import read_jsonl, write_jsonl

ZH = ["自覺年方志學秋", "功名欲遂每勤劬", "家藏活計書其寶"]
PA = ["Tự giác niên phương chí học thu,", "Công danh dục toại mỗi cần cù.", "Gia tàng hoạt kế thư kỳ bảo,"]
DN = ["Tự biết mình tuổi đang lúc học,", "Muốn thỏa chí lớn phải chăm,", "Trong nhà sách là quý nhất."]


def zh_row(idx, text, kind="poem_zh", item="T001"):
    return {"page": 1, "idx": idx, "kind": kind, "text": text, "item_id": item}


def vi_row(idx, text, part="pa", kind="body", item="T001", page=1):
    return {"page": page, "idx": idx, "kind": kind, "region_part": part, "text": text, "item_id": item}


def types(zt, vt):
    return [f"{x['bead'][2]}-{x['bead'][3]}" for x in poetry.align_poem(zt, vt)]


def lanes(res):
    return {u["text"]: u["lane"] for u in res["vi_units"]}


def test_matching_lines_are_one_to_one():
    assert types(ZH, PA) == ["1-1"] * 3
    assert all(x["score"] == 1 and x["posterior"] > 0.99 for x in poetry.align_poem(ZH, PA))


def test_wrapped_row_is_merged():
    assert types(ZH, [PA[0], "Công danh dục toại", "mỗi cần cù.", PA[2]]) == ["1-1", "1-2", "1-1"]
    assert types(["自覺年方志學秋功名欲遂每勤劬", ZH[2]], PA) == ["1-2", "1-1"]


def test_extra_and_missing_rows_become_null_beads():
    assert types(ZH, [PA[0], "(Thời cái Quý sửu)", PA[1], PA[2]]) == ["1-1", "0-1", "1-1", "1-1"]
    assert types(ZH, [PA[0], PA[2]]) == ["1-1", "1-0", "1-1"]
    assert types(ZH, []) == ["1-0"] * 3
    assert types([], []) == []


def test_every_vietnamese_row_gets_a_lane():
    zh = [zh_row(0, "自述", "title_zh")] + [zh_row(k + 1, t) for k, t in enumerate(ZH)]
    vi = [vi_row(0, "Phiên âm:", kind="header"), vi_row(1, "TỰ THUẬT", kind="title_vi"), vi_row(2, PA[0]),
          vi_row(3, PA[1], kind="header"),                      # verse labelled as header
          vi_row(4, PA[2]), vi_row(5, ""),
          vi_row(6, "Tự biết mình tuổi đang lúc học,"),          # translation copied into the pa region
          vi_row(7, DN[0], "dn"), vi_row(8, DN[1], "dn", "ann_vi"), vi_row(9, DN[2], "dn"),
          vi_row(10, "Tham Tuyền dịch", "dt")]
    res = poetry.prep(zh, vi)
    assert len(res["vi_units"]) == 10 and [u["text"] for u in res["zh_units"]] == ["自述", *ZH]  # only the empty row is gone
    got = lanes(res)
    assert [got[t] for t in PA] == ["pa"] * 3 and [got[t] for t in DN[1:]] == ["dn"] * 2
    assert got["Phiên âm:"] == got["Tham Tuyền dịch"] == "khac" and got["TỰ THUẬT"] == "pa"
    assert [u["lane"] for u in res["vi_units"] if u["src"][0][1] == 6] == ["khac"]
    assert {u["text"]: u["lane_auto"] for u in res["vi_units"]}[PA[1]] == "pa:header→pa"


def test_split_codes_are_merged_and_repeated_lines_set_aside():
    zh = [zh_row(0, ZH[0]), zh_row(1, ZH[1], item="T002"), zh_row(2, ZH[2], item="T002")]
    vi = [vi_row(0, PA[0]), vi_row(1, PA[0], item="T002", page=2), vi_row(2, PA[1], item="T002", page=2),
          vi_row(3, PA[2], item="T002", page=2)]
    res = poetry.prep(zh, vi, merge={"T002": "T001"})
    assert res["items"] == ["T001"] and res["merged"] == {"T001": ["T001", "T002"]}
    assert [u["lane"] for u in res["vi_units"]] == ["pa", "khac", "pa", "pa"]
    assert poetry.prep(zh, vi, ["T002"], {"T002": "T001"})["items"] == ["T001"]


def test_note_labelled_verse_comes_back():
    zh = [zh_row(0, ZH[0]), zh_row(1, ZH[1], "ann_zh"), zh_row(2, ZH[2])]
    res = poetry.prep(zh, [vi_row(k, t) for k, t in enumerate(PA)])
    assert [u["text"] for u in res["zh_units"]] == ZH


def rows_of(vi):
    zu = poetry.prep([zh_row(k, t) for k, t in enumerate(ZH)], vi)
    return poetry.poem_rows("T001", zu["zh_units"], zu["vi_units"]), {u["id"]: u["text"] for u in
                                                                      zu["zh_units"] + zu["vi_units"]}


def test_translations_are_recut_by_phrase_and_aligned_to_the_verses():
    # dịch nghĩa wrapped by the page: a row ends inside a verse, the next one starts with the verse after it
    dn = ["Tự biết mình tuổi đang lúc học, Muốn", "thỏa chí lớn phải chăm chỉ luôn.", "Trong nhà sách là quý nhất."]
    dt = ["Tuổi học hành tự biết, Công danh gắng sức cần.", "Nhà giữ nghề sách quý,"]  # two verses on one row
    (rec, _), text = rows_of([vi_row(k, t) for k, t in enumerate(PA)]
                             + [vi_row(3 + k, t, "dn") for k, t in enumerate(dn)]
                             + [vi_row(6 + k, t, "dt") for k, t in enumerate(dt)])
    cells = [[" ".join(text[x] for x in r[k]) for k in ("pa", "dn", "dt")] for r in rec["rows"]]
    assert [c[0] for c in cells] == PA
    assert [c[1] for c in cells] == ["Tự biết mình tuổi đang lúc học,", "Muốn thỏa chí lớn phải chăm chỉ luôn.",
                                     "Trong nhà sách là quý nhất."]
    assert [c[2] for c in cells] == ["Tuổi học hành tự biết,", "Công danh gắng sức cần.", "Nhà giữ nghề sách quý,"]
    assert rec["flags"] == []


def test_clauses_cut_where_a_capital_follows_punctuation():
    t = "Một, hai ba, Bốn năm. “Sáu” bảy;Tám"
    assert [t[a:b].strip() for a, b in poetry.clauses(t)] == ["Một, hai ba,", "Bốn năm.", "“Sáu” bảy;", "Tám"]


def test_footnote_between_verses_is_left_out():
    zh = ["於人境外夏凡塵", "地勝廬清別有春", "些水些山雙好景", "片雲片月四佳鄰"]
    pa = ["Ư nhân cảnh ngoại hạ phàm trần,", "Địa thắng lư thanh biệt hữu xuân.",
          "Ta thủy ta sơn song hảo cảnh,", "Phiến vân phiến nguyệt tứ giai lân."]
    dn = [(1, 4, "Đây là nơi xa bụi bặm, như ở ngoài trần thế."), (1, 5, "Đất đẹp, nhà thanh, có riêng cõi xuân."),
          (1, 6, "Chân Bái: tên xã, thuộc Thiệu Hóa, Thanh Hóa, nơi tác giả"),  # gloss of a word of the title
          (1, 7, "dạy học nhiều năm và dựng nhà học ở đó."),
          (2, 0, "Non ấy, nước ấy, cả hai cảnh đều hay,"), (2, 1, "Vầng trăng, làn mây, bốn bề đều đẹp.")]
    vi = [vi_row(0, "(Bấy giờ tôi ở xã Chân Bái)", "dn", "ann_vi")] + [vi_row(1 + k, t) for k, t in enumerate(pa)]
    vi += [vi_row(idx + 10 * (page == 1), t, "dn", page=page) for page, idx, t in dn]
    res = poetry.prep([zh_row(k, t) for k, t in enumerate(zh)], vi)
    rec, _ = poetry.poem_rows("T001", res["zh_units"], res["vi_units"])
    text = {u["id"]: u["text"] for u in res["vi_units"]}
    assert [" ".join(text[x] for x in r["dn"]) for r in rec["rows"] if not r.get("head")] == [t for _, _, t in dn[:2] + dn[4:]]
    assert {text[x] for x in rec["other"]} >= {"Chân Bái: tên xã, thuộc Thiệu Hóa,", "Thanh Hóa, nơi tác giả dạy học nhiều năm và dựng nhà học ở đó."}


def test_preface_sentences_projected_from_the_phien_am():
    zh = "夫道之爲道大矣用之於身於家則身修而家齊"
    pa = "Phù đạo chi vi đạo đại hĩ. Dụng chi ư thân, ư gia tắc thân tu nhi gia tề."
    assert poetry.project_cuts(zh, pa) == [7]


def test_phien_am_without_accents_is_still_phien_am():
    assert poetry.score_plain("好將綠蟻酬華旦", "Hao tương lục nghị thu hoa dan,") == 1.0
    assert poetry.score("好將綠蟻酬華旦", "Hao tương lục nghị thu hoa dan,")[0] < 0.6


def test_heading_is_one_row_with_title_number_and_notes():
    zh = [zh_row(0, "自述二首", "title_zh"), zh_row(1, "時蓋癸丑十六歲也", "ann_zh"), zh_row(2, "其一", "ann_zh")]
    zh += [zh_row(3 + k, t) for k, t in enumerate(ZH)]
    vi = [vi_row(0, "Phiên âm:", kind="header"), vi_row(1, "TỰ THUẬT (NHỊ THỦ)", kind="title_vi"),
          vi_row(2, "(Thời cái Quý sửu,", kind="ann_vi"), vi_row(3, "thập lục tuế dã)"),
          vi_row(4, "KỲ NHẤT", kind="title_vi")]
    vi += [vi_row(5 + k, t) for k, t in enumerate(PA)]
    vi += [vi_row(8, "Dịch nghĩa:", "dn", "item_label"), vi_row(9, "TỰ THUẬT", "dn", "title_vi"),
           vi_row(10, "BÀI MỘT", "dn")]
    vi += [vi_row(11 + k, t, "dn") for k, t in enumerate(DN)]
    res = poetry.prep(zh, vi)
    units = res["zh_units"] + res["vi_units"]
    rec, beads = poetry.poem_rows("T001", res["zh_units"], res["vi_units"])
    text = {u["id"]: u["text"] for u in units}
    head, *verses = rec["rows"]
    assert head["head"] and [text[x] for x in head["zh"]] == ["自述二首", "時蓋癸丑十六歲也", "其一"]
    assert [text[x] for x in head["pa"]] == ["TỰ THUẬT (NHỊ THỦ)", "(Thời cái Quý sửu,", "thập lục tuế dã)", "KỲ NHẤT"]
    assert [text[x] for x in head["dn"]] == ["TỰ THUẬT", "BÀI MỘT"] and head["dt"] == []
    assert [[text[x] for x in r["pa"]] for r in verses] == [[t] for t in PA]
    assert [[text[x] for x in r["dn"]] for r in verses] == [[t] for t in DN]
    assert [b["type"] for b in beads] == ["1-1"] * 3 and rec["flags"] == []
    assert [text[x] for x in rec["other"]] == ["Phiên âm:", "Dịch nghĩa:"]
    assert [r["kind"] for r in poetry.table([rec], units)] == ["đề", "thơ", "thơ", "thơ"]


def test_title_labelled_as_verse_moves_to_the_heading():
    zh = [zh_row(0, "述懷")] + [zh_row(k + 1, t) for k, t in enumerate(ZH)]
    vi = [vi_row(0, "THUẬT HOÀI", kind="title_vi")] + [vi_row(k + 1, t) for k, t in enumerate(PA)]
    res = poetry.prep(zh, vi)
    assert [u.get("head", False) for u in res["zh_units"]] == [True, False, False, False]


def test_missing_blocks_are_flagged():
    (rec, beads), _ = rows_of([])
    assert [b["type"] for b in beads] == ["1-0"] * 3 and {"thieu_pa", "thieu_dn"} <= set(rec["flags"])


def test_corpus_rows():
    row = dict(kind="thơ", zh="元 日", pa="", dn="Năm Bính ngọ [1546], tôi (1546) đi", dt="")
    rows = [row, {**row, "kind": "đề"}, {**row, "zh": ""}, {**row, "dn": ""}, {**row, "zh": "1546年", "dn": "Năm [1546]"}]
    assert poetry.corpus_rows(rows) == [["元日", "", "Năm Bính ngọ, tôi đi", ""]] * 2 + [["1546年", "", "Năm [1546]", ""]]


def test_cli_prep_align_export(tmp_path):
    write_jsonl(tmp_path / "zh.jsonl", [zh_row(k, t) for k, t in enumerate(ZH)])
    write_jsonl(tmp_path / "vi.jsonl", [vi_row(k, t) for k, t in enumerate(PA)]
                + [vi_row(3 + k, t, "dn") for k, t in enumerate(DN)])
    work, out = tmp_path / "work", tmp_path / "out"
    for argv in (["prep", "--book", "tbung", "--vi", str(tmp_path / "vi.jsonl"), "--zh", str(tmp_path / "zh.jsonl"),
                  "--work", str(work), "--out", str(out)],
                 ["signals-local", "--work", str(work)], ["align", "--work", str(work)],
                 ["export", "--book", "tbung", "--work", str(work), "--out", str(out)]):
        cli.main(argv)
    assert [r["type"] for r in read_jsonl(work / "05_align.jsonl")] == ["1-1"] * 3
    [poem] = read_jsonl(work / "06_poem_rows.jsonl")
    assert len(poem["rows"]) == 3 and poem["flags"] == []
    sheet = read_xlsx(out / "tbung_parallel.xlsx")["DONG_HANG"]
    assert sheet[0] == poetry.EXPORT_HEAD and (sheet[1] + [""])[:4] == [ZH[0], PA[0], DN[0], ""]
    assert (out / "tbung_parallel.tsv").read_text(encoding="utf-8").split("\n")[0] == "\t".join([ZH[0], PA[0], DN[0], ""])

    # a reviewed poem overrides the aligner's rows and text
    review = tmp_path / "review"
    review.mkdir()
    rows = [{**r, "dn": []} for r in poem["rows"]]
    rows[0]["dn"] = ["made-1"]
    (review / "T001.json").write_text(__import__("json").dumps(
        {"reviewed": True, "rows": rows, "other": [], "made": {"made-1": {"text": "Gộp"}},
         "edits": {rows[0]["pa"][0]: "Sửa tay"}}), encoding="utf-8")
    got, info = poetry.collect(work, review)
    assert (got[0]["pa"], got[0]["dn"], got[0]["source"]) == ("Sửa tay", "Gộp", "reviewed")
    assert info["reviewed"] == ["T001"] and info["edited"] == 1


def test_shorter_verses_before_the_first_long_one_are_verses():
    zh = [zh_row(0, "足躡千重上", "ann_zh"), zh_row(1, "身居第一層", "ann_zh"), zh_row(2, ZH[0])]
    vi = [vi_row(0, "Túc nhiếp thiên trùng thượng,", kind="title_vi"), vi_row(1, "Thân cư đệ nhất tầng."),
          vi_row(2, PA[0])]
    res = poetry.prep(zh, vi)
    assert not [u for u in res["zh_units"] if u.get("head")]
    # one odd row alone is a note, even when the phiên âm reads it
    res = poetry.prep(zh[1:], vi[1:])
    assert [u["text"] for u in res["zh_units"] if u.get("head")] == ["身居第一層"]


def test_two_hán_sentences_translated_as_one_share_a_preface_row():
    zh = [{"id": f"z{k}", "text": t} for k, t in enumerate(["山高", "水深"])]
    vi = [{"id": "p", "text": "Sơn cao thủy thâm.", "lane": "pa"}, {"id": "d", "text": "Núi cao, sông sâu.", "lane": "dn"}]
    rows, low = poetry.preface_rows(zh, vi, lambda z, v: [{"bead": (0, 0, 2, 1), "posterior": 0.9}])
    assert [(r["zh"], r["dn"]) for r in rows] == [(["z0", "z1"], ["d"])] and not low


def test_preface_before_verses_of_unequal_length():
    zh = [zh_row(0, "時同道兩三人到索句因戲作", "ann_zh"), zh_row(1, "兹當九十日韶華好箇暄和之候再", "ann_zh"),
          zh_row(2, "可人惟有酒", "ann_zh")]
    pa = [vi_row(0, "Thời đồng đạo lưỡng tam nhân đáo sách cú, nhân hý tác."),
          vi_row(1, "Tư đương cửu thập nhật thiều hoa, hảo cá huyên hòa chi hậu tái. Khả nhân duy hữu tửu. Từ viết:")]
    for r in pa:
        r.update(lane="pa", head=True)
    assert poetry.find_preface(zh, [], pa) == (zh, pa)
    assert poetry.find_preface(zh[:1], [], pa) is None  # one row is a note, not a preface


def test_tail_rows_go_last_without_box():
    rows = [{"page": 219, "idx": i, "text": str(i), "kind": "body", "box": [0, 0, 1, 1]} for i in range(3)]
    out = poetry.tail_rows(rows, {"page": 219, "to_idx": 1, "item": "S040", "part": "dn"})
    assert [r["text"] for r in out] == ["0", "1"]
    assert all(r["item_id"] == "S040" and r["region_part"] == "dn" and "box" not in r and r["seq"] > 10**5
               for r in out)


def test_skip_parts_and_source_notes():
    row = lambda part, text: {"page": 1, "idx": 0, "kind": "body", "text": text, "region_part": part,  # noqa: E731
                              "item_id": "S000" if part == "intro" else "S001"}
    zh = [{"page": 1, "idx": 0, "kind": "poem_zh", "text": "見解呈見解", "item_id": "S001"}]
    vi = [row("intro", "Giới thiệu tác giả"), {**row("pa", "Kiến giải trình kiến giải,"), "idx": 1},
          {**row("dt", "Tập san Đuốc tuệ"), "idx": 2}]
    res = poetry.prep(zh, vi, skip_parts=("intro",), notes=r"^Tập san ")
    assert res["items"] == ["S001"]
    assert {u["text"]: u["lane"] for u in res["vi_units"]}["Tập san Đuốc tuệ"] == "khac"
