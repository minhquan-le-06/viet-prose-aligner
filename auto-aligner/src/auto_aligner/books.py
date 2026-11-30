"""Per-book settings: which PDF pages hold the text that both versions share."""

# Khóa hư lục (TTVH2): one section per bài / rite step: (section's Hán title lines, Việt title lines),
# checked by eye. 1.x = quyển thượng, 2.x = quyển hạ (the six-hour rites).
_KHL = [
    # quyển thượng
    ("1:0", "3:0 3:1"), ("2:2", "4:2"), ("9:9", "12:0"), ("15:5", "15:0 15:1"), ("24:7", "20:16"),
    ("26:5", "21:26"), ("28:2", "23:0"), ("29:8", "24:12"), ("31:5", "25:10"), ("33:0", "27:0"), ("34:7", "28:0"),
    ("36:5", "29:0"), ("40:4", "31:0"), ("42:7", "32:9"), ("58:0", "33:9"), ("59:2", "34:0"), ("64:5", "37:6"),
    ("66:7", "57:1"), ("93:0", "77:1"),
    # quyển hạ: sáng sớm
    ("97:0 97:1", "79:0 79:13"), ("98:0", "80:10"), ("99:4", "81:7"), ("99:9", "82:1"), ("101:0", "82:13"),
    ("102:9", "83:14"), ("104:6", "84:16"), ("105:4", "85:13"), ("105:9", "86:7"), ("106:5", "87:9"),
    ("107:2", "88:19"),
    # trưa
    ("108:0", "89:17 89:19"), ("110:8", "91:12"), ("112:4", "93:1"), ("113:3", "94:16"),
    # mặt trời lặn
    ("113:12", "95:10 95:12"), ("115:0", "96:4"), ("116:0", "97:0"), ("118:1", "98:15"), ("119:6", "100:8"),
    ("119:2", "101:18"), ("120:0", "103:1"),
    # chập tối
    ("121:0", "104:0 104:2"), ("122:0", "105:0"), ("124:2", "105:17"), ("127:0", "107:1"), ("128:0", "108:11"),
    # nửa đêm
    ("129:2", "109:11 109:13"), ("130:0", "110:4"), ("132:4", "111:5"), ("135:0", "113:1"), ("135:9", "114:15"),
    # rạng đông
    ("136:0", "115:22 115:24"), ("138:0", "116:10"), ("140:3", "117:5"), ("144:0", "119:9"), ("145:0", "121:1"),
]


def _keys(text: str) -> list[tuple[int, int]]:
    return [tuple(map(int, k.split(":"))) for k in text.split()]


def _ranges(text: str) -> list[tuple]:
    """"4:3-4:6 5:13" -> [((4, 3), (4, 6)), ((5, 13), (5, 13))], both ends included."""
    out = []
    for item in text.split():
        a, _, b = item.partition("-")
        out.append((_keys(a)[0], _keys(b or a)[0]))
    return out


def _khl_titles() -> dict:
    zh, vi, quyen, n = {}, {}, 1, 0
    for z, v in _KHL:
        if z.startswith("97:0"):
            quyen, n = 2, 0
        n += 1
        zh[f"{quyen}.{n}"], vi[f"{quyen}.{n}"] = _keys(z), _keys(v)
    return {"zh": zh, "vi": vi}


KHL_LAYOUT = {
    "titles": _khl_titles(),
    # titles glued to the running rubric: they open a section but are not a unit of their own
    "zh_inline_titles": _keys("102:9 110:8 116:0 122:0 124:2 132:4 140:3"),
    # Hán columns labelled `header`: kept where they are / verse in two registers, re-read column by column
    "zh_body": {3: [7], 27: [8]},
    "zh_verse": {97: [2, 3, 4, 5, 6, 7, 8, 9], 107: [2, 3, 4, 5, 6], 108: [12, 13, 14, 15, 17, 18],
                 119: [6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16], 120: [6, 7, 8, 9, 10, 11, 12, 13], 135: [9],
                 136: [5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 18]},
    "zh_strip": r"图片中的文本是\s*",  # chatter the OCR model wrote into two lines
    "zh_drop": _keys("40:9 88:1 111:11 131:10 133:8"),  # hallucinated lines labelled `body`
    # 禪宗指南序 and 無心金剛三昧經序: not in this Việt edition
    "zh_exclude": _ranges("44:6-57:999"),
    "vi_footnotes": [(3, 13), (8, 24), (18, 8), (19, 13), (23, 15), (35, 19), (38, 31), (70, 29), (73, 30),
                     (80, 22), (88, 25), (89, 24), (105, 25), (107, 29), (117, 21), (118, 23)],
    "vi_strip": r"\\?text(?:it|bf)\s*\{|[{}]",  # LaTeX markup left by the OCR
    "vi_trim": {(5, 20): r"\s*1\. Lò$", (9, 7): r"\s*Âm$", (19, 12): r"\s*1\.$", (88, 24): r"\s*1\. Vô$",
                (105, 24): r"\s*1, 2\.$"},
    "vi_labels": r"^(?:Phiên âm|Dịch nghĩa)\s*:?$",
    # kept in 01_lines.jsonl with these roles, not aligned: the Hán is paired with the dịch nghĩa
    "vi_ranges": {
        "phien_am": _ranges(
            # unmarked (before a literal translation)
            "4:3-4:6 5:13-5:20 7:14-7:21 9:8-9:15 11:3-11:11 21:11-21:14 22:9-22:12 23:13-24:1 24:24-24:27 "
            "26:1-26:4 36:16-36:19 "
            # after "Phiên âm:", up to the line before "Dịch nghĩa:" (39:11 = the whole Niệm tụng kệ reading)
            "39:11-56:999 79:2-79:11 81:0-81:5 81:18-81:999 84:9-84:14 85:6-85:11 86:0-86:5 86:18-87:7 "
            "88:6-88:17 92:7-92:999 94:5-94:14 98:0-98:13 99:19-100:6 101:7-101:16 102:20-102:999 106:19-106:999 "
            "108:0-108:9 112:7-112:999 114:0-114:13 118:17-119:7 120:18-120:999"),
        "dich_tho": _ranges(
            "4:11-4:15 6:9-6:20 8:6-8:16 10:0-10:7 11:19-11:27 14:11-14:15 21:20-21:24 22:17-22:21 24:6-24:10 "
            "25:4-25:8 26:9-26:13 37:0-37:4 80:0-80:8 81:12-81:16 82:7-82:11 85:0-85:4 85:18-85:22 86:12-86:16 "
            "87:22-88:4 89:5-89:15 93:13-94:3 95:0-95:8 99:5-99:17 100:21-101:5 102:0-102:19 103:10-103:18 "
            "107:15-107:27 109:0-109:8 113:15-113:27 115:7-115:19 120:4-120:16 121:10-121:18"),
    },
    # translator / source lines, the Hán-Việt subtitle in brackets under a title, the "Quyển hạ" label
    "vi_drop": _keys(
        "11:28 14:16 20:15 21:25 22:22 24:11 25:9 26:14 27:24 28:21 30:26 32:8 33:8 33:24 37:5 39:10 76:27 78:32 "
        "80:9 80:21 81:17 82:12 83:12 84:8 85:5 85:23 86:17 88:5 89:16 90:7 91:11 92:6 94:4 95:9 96:3 96:22 97:21 "
        "99:18 101:6 102:9 102:10 102:19 103:19 104:14 105:16 106:18 107:28 109:9 109:10 110:3 111:3 112:6 "
        "113:28 115:20 116:9 117:4 118:16 120:17 121:19 "
        "33:10 34:1 77:2 79:1 80:11 82:14 83:15 89:18 89:20 90:10 91:13 95:11 95:13 96:5 97:1 104:1 104:3 105:1 "
        "105:18 109:12 109:14 110:5 111:6 115:23 115:25 116:11 117:6 77:0"),
    "vi_headings_alone": True,  # every other Việt heading is a unit of its own (the Hán has none for most)
}

BOOKS = {
    "hoan-chau-ky": {
        # Việt p7 = HỒI MỘT ... p129 = last line ("Dựa vào các bản cựu ký soạn nên thiên truyện này...").
        "vi_pages": (7, 129),
        # Hán p8 = 第一回 ... p99 = 憑諸舊記，着此泛編。 Pages 100–101 are the postscript (右傳起自…), which
        # the Việt edition does not translate; p102 is the PDF's catalogue page.
        "zh_pages": (8, 99),
        "sections": 16,
    },
    # Kiến Văn Lục: no hồi/tiết; each story is a section "quyển.số" (13 in quyển 1, 22 in quyển 2).
    # Prefaces (Việt p6–21, Hán p17–23) are not aligned yet. `starts` = (page, idx) of the first line of each
    # story (the title line, except zh 2.3 whose title the OCR lost: its first body line), listed in order.
    "kien-van-luc": {
        "vi_pages": (22, 108),
        "zh_pages": (24, 81),
        "mode": "stories",
        "sections": 35,
        "vi_starts": [(22, 0), (25, 0), (27, 1), (29, 0), (31, 0), (35, 0), (39, 0), (43, 0), (46, 0), (47, 0),
                      (50, 0), (51, 0), (55, 0),
                      (61, 2), (65, 0), (66, 0), (68, 0), (71, 0), (73, 0), (78, 0), (81, 0), (82, 0), (83, 0),
                      (86, 0), (87, 0), (89, 0), (91, 0), (95, 1), (98, 0), (102, 0), (103, 0), (104, 0),
                      (106, 0), (107, 0), (108, 0)],
        "zh_starts": [(24, 1), (26, 0), (28, 0), (29, 1), (31, 2), (33, 2), (35, 2), (37, 1), (39, 2), (40, 0),
                      (42, 0), (43, 2), (46, 0),
                      (49, 3), (51, 2), (52, 0), (54, 0), (56, 0), (57, 2), (59, 1), (60, 0), (61, 2), (63, 2),
                      (65, 2), (66, 0), (68, 0), (70, 0), (72, 0), (74, 0), (76, 0), (77, 2), (78, 0), (79, 2),
                      (80, 0), (81, 2)],
    },
    # Thơ văn Trạng Bùng: poetry. One section per poem (`item_id`), unit = poem row, Hán ↔ phiên âm (poetry.py).
    "tbung": {"mode": "poems",
              # one poem split over two item codes by the cut (data left as is): code -> poem it belongs to
              "merge": {"T146": "T145", "T152": "T151", "T154": "T153", "T159": "T158"}},
    # Thượng sĩ ngữ lục, poems (TTVH2 p154–219): same layout as tbung. S000 is the editors' introduction; the
    # end of the last poem's dịch nghĩa is on p219, which was OCRed with the prose (`vi_tail`, path from cwd).
    "tsnl-tho": {"mode": "poems", "skip_parts": ("intro",),
                 "notes": r"^(Tập san |Hợp tuyển |Bản dịch\.|Theo Trúc Thiên|\(Bd\.)",
                 "vi_tail": {"path": "../ocr-vi/out/tsnl-van-vi/lines.jsonl", "page": 219, "to_idx": 12,
                             "item": "S040", "part": "dn"}},
    # Thượng sĩ ngữ lục, prose (Đối cơ, Tụng cổ): Hán-first like Tam tổ thực lục. The Hán is a woodblock print
    # read column by column; the layout entries were checked against the page images. Hán lines before (912,3)
    # (title page, editors) have no Việt; Việt p219 above the first heading is the end of the poems.
    "tsnl-van": {
        "vi_pages": (219, 234),
        "zh_pages": (912, 935),
        "sections": 2,
        "layout": {
            "titles": {"zh": {"1.1": [(912, 3)], "1.2": [(924, 3)]},
                       "vi": {"1.1": [(219, 13)], "1.2": [(228, 12)]}},
            "vi_footnotes": [(221, 31)],
            "zh_inline_titles": [(924, 3)],
            "zh_drop_narrow": 130,  # handwritten margin notes (real columns are ~200-300 px; 935:3 is 137)
            "zh_columns": {915: [9, 10], 917: [10, 8, 9, 13, 12, 11]},  # verse columns labelled `header`
        },
    },
    # Thiền uyển tập anh (TTVH2): the woodblock Hán is unpunctuated, so Việt units anchor the rows (vianchor.py).
    # Việt p556–558 (Lời giới thiệu) has no Hán. `first_story` = first line after the preface on each side.
    "thien-uyen-tap-anh": {
        "mode": "vi_anchor",
        "vi_pages": (559, 713),
        "zh_pages": (938, 1083),
        "first_story": {"zh": (944, 0), "vi": (562, 0)},
    },
    # Tam tổ thực lục (TTVH2): Hán-first like Hoan Châu Ký; three biographies instead of hồi/tiết. Both sides come
    # from human review, so no OCR text fixes or label guessing: `layout` lists the few lines to treat specially.
    "tam-to-thuc-luc": {
        "vi_pages": (2, 36),  # p1 = Lời giới thiệu (no Hán)
        "zh_pages": (2, 87),
        "sections": 3,
        "layout": {
            # title lines of each biography, aligned as the first unit of its section
            "titles": {"zh": {"1.1": [(2, 0)], "1.2": [(29, 0), (29, 1)], "1.3": [(65, 0)]},
                       "vi": {"1.1": [(2, 0), (2, 1)], "1.2": [(16, 0), (16, 1), (16, 2)], "1.3": [(28, 0)]}},
            # footnotes the OCR labelled `body`: dropped from this line to the end of the page
            "vi_footnotes": [(2, 29), (6, 28), (9, 1), (25, 31)],
            "vi_signature": r"dịch,\s*chú\.?$",  # translator signature at the end of a biography
        },
    },
    # Khóa hư lục (TTVH2): Hán-first like Tam tổ thực lục. Việt p1–2 = Lời giới thiệu (no Hán).
    "khoa-hu-luc": {
        "vi_pages": (3, 121),
        "zh_pages": (1, 145),
        "sections": len(_KHL),
        "layout": KHL_LAYOUT,
    },
}


def story_ids(n: int) -> list[str]:
    """Section ids of the story list: 13 stories in quyển 1, the rest in quyển 2."""
    return [f"1.{i}" for i in range(1, 14)] + [f"2.{i}" for i in range(1, n - 12)]


def book_config(name: str) -> dict:
    if name not in BOOKS:
        raise SystemExit(f"unknown book {name!r}; known: {', '.join(BOOKS)}")
    return BOOKS[name]
