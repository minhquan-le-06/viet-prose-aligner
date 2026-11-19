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
}


def book_config(name: str) -> dict:
    if name not in BOOKS:
        raise SystemExit(f"unknown book {name!r}; known: {', '.join(BOOKS)}")
    return BOOKS[name]
