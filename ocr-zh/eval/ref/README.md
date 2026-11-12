# Hán reference pages (punctuation reference, not a character reference)

`ref_han8.txt`, `ref_han9.txt` = PDF pp.8–9 of `Hoan Châu Ký_han.pdf` (printed 二七四–二七五, 第一回 第一節).

Checked against the page image on 2026-11-11: every mark (。，、；：？！「」《》), the removal of the note
markers 〔一〕–〔五〕, the three inline small notes (in （）), the paragraph starts and the column order.

Characters come from an earlier machine reading. On 2026-11-11 they were checked against the image **only where
a reader (cols, hpage, qwen) read something else**, 13 places on the two pages:

- `灝` (11 times): the scan is too coarse to tell the glyph (about 120 dpi); kept as the team decided.
- `攪乾坤` → `攬乾坤` (p.9): changed, the image shows 攬. Moderately sure.
- `景呂`, `篋`, `攖`, `緍`, `餞`: the reference was right.

A character that the old reading and all three readers got wrong the same way has not been looked at, so the
character error rate measured on these files is a lower bound.

Format (read by `ocr_zh.split_zh.read_page`): one column per row in reading order (right to left), an empty
row before a column that starts a paragraph, `# ` before a heading. A page that opens in the middle of a
paragraph has no empty row at the top.
