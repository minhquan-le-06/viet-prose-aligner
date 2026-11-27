"""Per-book settings: which PDF pages hold the text that both versions share."""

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
}


def story_ids(n: int) -> list[str]:
    """Section ids of the story list: 13 stories in quyển 1, the rest in quyển 2."""
    return [f"1.{i}" for i in range(1, 14)] + [f"2.{i}" for i in range(1, n - 12)]


def book_config(name: str) -> dict:
    if name not in BOOKS:
        raise SystemExit(f"unknown book {name!r}; known: {', '.join(BOOKS)}")
    return BOOKS[name]
