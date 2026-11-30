"""Punctuate an unpunctuated Hán text (vi-anchor books): a token classifier says which mark follows each
character; only marks are added, never characters. Needs torch + transformers (CPU is fine)."""
from __future__ import annotations

MODEL = "raynardj/classical-chinese-punctuation-guwen-biaodian"
CUTS = "，。！？；："  # marks that end a Hán clause unit; quote / bracket labels are ignored
SENT_END = "。！？"
WINDOW, MARGIN = 400, 60


def load_model(name: str = MODEL):
    from transformers import AutoModelForTokenClassification, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(name)
    return tok, AutoModelForTokenClassification.from_pretrained(name).eval()


def predict(text: str, tok, model) -> list[str]:
    """-> one entry per character of `text`: the mark that follows it, or ''. Long texts are read in
    overlapping windows; each character takes the label of the window where it is farthest from an edge."""
    import torch
    out = [""] * len(text)
    step = WINDOW - 2 * MARGIN
    for start in range(0, len(text), step):
        a, b = max(0, start - MARGIN), min(len(text), start + step + MARGIN)
        chunk = [c if not c.isspace() else tok.unk_token for c in text[a:b]]
        enc = tok(chunk, is_split_into_words=True, return_tensors="pt", truncation=True, max_length=512)
        with torch.no_grad():
            labels = model(**enc).logits[0].argmax(-1).tolist()
        for w, lab in zip(enc.word_ids(0), labels):
            if w is None or not start <= a + w < start + step:
                continue
            mark = model.config.id2label[lab]
            out[a + w] = mark if mark in CUTS else ""
        if b == len(text):
            break
    return out


def line_marks(blocks: list[list[dict]], fn) -> list[dict]:
    """blocks: runs of lines punctuated as one text; fn(text) -> marks per character.
    -> [{page, idx, marks: [[offset after which the mark goes, mark]]}] for every line."""
    rows = []
    for lines in blocks:
        text = "".join(ln["text"] for ln in lines)
        marks = fn(text)
        assert len(marks) == len(text), "punctuation changed the number of characters"
        k = 0
        for ln in lines:
            n = len(ln["text"])
            rows.append({"page": ln["page"], "idx": ln["idx"],
                         "marks": [[i + 1, marks[k + i]] for i in range(n) if marks[k + i]]})
            k += n
    return rows
