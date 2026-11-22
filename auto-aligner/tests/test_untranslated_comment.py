from auto_aligner import align, clean, scorer


def _ln(page, idx, text, sec="1.1", role="body"):
    return {"side": "zh", "page": page, "idx": idx, "text": text, "role": role, "sec": sec}


def test_lock_tail_forces_trailing_1_0():
    n, m = 3, 2
    P = {(0, 0, 1, 1): 1.0, (1, 1, 1, 1): 1.0, (2, 2, 1, 0): -5.0, (0, 0, 1, 2): 0.5, (1, 0, 1, 2): 3.0}
    scorer.lock_tail(P, 1, n, m, -5.0)
    r = align.run(n, m, P)
    assert [bd[2:] for bd in r["path"]][-2:] == [(1, 0), (1, 0)] and r["path"][0][:2] == (0, 0)
    assert r["path"][0][3] == 2  # all Việt consumed before the locked sentences


def test_mark_untranslated_comments():
    zh = [_ln(1, 0, "有婦人。"), _ln(1, 1, "客有問蘭池釣叟曰：「異哉。」"), _ln(1, 2, "蘭池大笑。")]
    vi = [{"page": 1, "idx": 0, "text": "Có người đàn bà."}]
    first = clean.mark_untranslated_comments(zh, vi, [(1, 0)] * 1 + [(9, 0)] * 34, [(1, 0)] * 1 + [(9, 0)] * 34)
    assert first == {"1.1": (1, 1)} and [bool(l.get("untranslated")) for l in zh] == [False, True, True]
    vi.append({"page": 1, "idx": 1, "text": "LỜI BÀN CỦA LAN-TRÌ"})
    for l in zh:
        l.pop("untranslated", None)
    assert clean.mark_untranslated_comments(zh, vi, [(1, 0)] * 1 + [(9, 0)] * 34, [(1, 0)] * 1 + [(9, 0)] * 34) == {}
