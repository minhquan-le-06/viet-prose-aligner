"""auto-aligner command line. Paths are required so one book never overwrites another."""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from . import clean, segment
from .books import book_config
from .io import read_jsonl, write_jsonl, write_lines


def cmd_prep(a: argparse.Namespace) -> None:
    cfg = book_config(a.book)
    work, out = Path(a.work), Path(a.out)
    items = getattr(a, "items", None)
    if cfg.get("mode") == "poems":
        from . import poetry
        print(poetry.run_prep(a.vi, a.zh, work, out, items.split(",") if items else None,
                              cfg.get("merge"), cfg.get("skip_parts", ()), cfg.get("notes"),
                              cfg.get("vi_tail")).split("\n## ")[0])
        return
    if items:
        raise SystemExit("--items is only for poetry books")
    if cfg.get("mode") == "vi_anchor":
        from . import vianchor
        print(vianchor.run_prep(a.vi, a.zh, work, out, cfg))
        return
    vi_lines, vi_rep = clean.clean_vi(read_jsonl(a.vi), cfg["vi_pages"], cfg.get("vi_starts"), cfg.get("layout"))
    zh_lines, zh_rep = clean.clean_zh(read_jsonl(a.zh), cfg["zh_pages"], cfg.get("zh_starts"), cfg.get("layout"))

    if cfg.get("mode") == "stories":
        clean.mark_untranslated_comments(zh_lines, vi_lines, cfg.get("zh_starts"), cfg.get("vi_starts"))

    keep = ("side", "page", "idx", "role", "reason", "sec", "para", "alone", "text")
    write_jsonl(work / "01_lines.jsonl", ({k: ln[k] for k in keep} for ln in zh_lines + vi_lines))

    zh_units = segment.units(zh_lines, "zh")
    vi_units = segment.units(vi_lines, "vi", conj=a.conj_split)
    fix_rows = [("vi", *r) for r in vi_rep.get("fixes", [])] + [("zh", *r) for r in zh_rep.get("fixes", [])]
    if fix_rows:  # Kiến Văn Lục: every text change made in prep, for the reviewer
        write_lines(work / "fix_log.tsv", ("	".join(["side", "page", "idx", "kind", "before", "after"]),
                    *("	".join(str(c).replace("	", " ") for c in r) for r in fix_rows)))
    remap_note = remap_step(work, zh_units)
    write_jsonl(work / "02_units.jsonl", zh_units + vi_units)
    write_lines(out / "03_text_sach" / "han.txt", (u["text"] for u in zh_units))
    write_lines(out / "03_text_sach" / "viet.txt", (u["text"] for u in vi_units))

    report = render_report(cfg, zh_lines, vi_lines, zh_units, vi_units, zh_rep, vi_rep,
                           segment.units(vi_lines, "vi", clauses=False), remap_note)
    (work / "prep_report.md").write_text(report, encoding="utf-8")
    print(report.split("\n## Chi tiết")[0])


def remap_step(work: Path, zh_units: list[dict]) -> str:
    """remap-mt: move mt_vi.jsonl from the previous Hán units (still in 02_units.jsonl) to the new ones."""
    from .remap import remap_mt
    old_p, mt_p = work / "02_units.jsonl", work / "mt_vi.jsonl"
    if not (old_p.exists() and mt_p.exists()):
        return "remap-mt: không có 02_units/mt_vi cũ, bỏ qua"
    old_zh = [u for u in read_jsonl(old_p) if u["side"] == "zh"]
    rows, st = remap_mt(old_zh, zh_units, read_jsonl(mt_p))
    write_jsonl(mt_p, rows)
    return (f"remap-mt: {st['old']} đơn vị Hán cũ -> {st['new']} câu mới; cũ không ghép được: "
            f"{len(st['missing_old'])}; câu mới không có MT: {len(st['empty_new'])} {st['empty_new'][:5]}")


def _srctext(lines_by_key: dict, src) -> str:
    return "".join(lines_by_key[(p, i)]["text"][a:b] for p, i, a, b in src)


def render_report(cfg, zh_lines, vi_lines, zh_units, vi_units, zh_rep, vi_rep, vi_sents=None, remap_note="") -> str:
    out = ["# prep report", ""]
    checks = []
    for side, rep in (("zh", zh_rep), ("vi", vi_rep)):
        secs = rep["sections"]
        ok = len(secs) == cfg["sections"] and len(set(secs)) == len(secs)
        checks.append(f"- [{'x' if ok else ' '}] {side}: {len(secs)} tiết, khác nhau: {len(set(secs))}")
    same = zh_rep["sections"] == vi_rep["sections"]
    checks.append(f"- [{'x' if same else ' '}] cùng thứ tự tiết hai bên")
    left = sum(1 for u in zh_units if "校勘記" in u["text"])
    checks.append(f"- [{'x' if left == 0 else ' '}] 0 đơn vị Hán chứa 校勘記 (còn {left})")
    inner = sum(1 for u in zh_units if any(ch in segment.ZH_TERM for ch in u["text"].rstrip("".join(segment.ZH_CLOSE) + "".join(segment.ZH_TERM))))
    checks.append(f"- [{'x' if inner == 0 else ' '}] câu Hán không chứa 。！？ bên trong (còn {inner})")
    by_key = {(ln["page"], ln["idx"]): ln for ln in zh_lines + vi_lines}
    bad_src = sum(1 for u in vi_units if _srctext(by_key, u["src"]).replace(" ", "") != u["text"].replace(" ", ""))
    checks.append(f"- [{'x' if bad_src == 0 else ' '}] mọi vế Việt khớp lại `src` (lệch {bad_src})")
    if vi_sents is not None:
        joined = {}
        for u in vi_units:
            joined.setdefault((u["sec"], u["sent"]), []).append(u["text"])
        sent_text = [" ".join(t.split()) for t in (" ".join(v) for v in joined.values())]
        ok = sent_text == [" ".join(u["text"].split()) for u in vi_sents]
        checks.append(f"- [{'x' if ok else ' '}] ghép các vế của mỗi câu Việt = câu cũ ({len(vi_sents)} câu, "
                      f"{len(vi_units)} vế, {len(vi_units) / max(len(vi_sents), 1):.2f} vế/câu)")
    semis = sum(len(u.get("semi", [])) for u in zh_units)
    checks.append(f"- [x] rác OCR Hán: {len(zh_rep['junk']['page_no'])} số trang bỏ, {len(zh_rep['junk']['watermark'])} dòng watermark; "
                  f"{len(zh_rep['alone'])} dòng `alone` (tách riêng, xem Chi tiết)")
    checks.append(f"- [x] {len(zh_units)} câu Hán; {semis} chỗ ； bên trong (gợi ý tách, `semi`)")
    if remap_note:
        checks.append(f"- {remap_note}")
    out += ["## Kiểm tra", *checks, ""]

    def roles(lines):
        c = Counter(ln["role"] if ln["role"] != "drop" else f"drop:{ln['reason']}" for ln in lines)
        return ", ".join(f"{k} {v}" for k, v in sorted(c.items()))
    out += ["## Dòng", f"- Hán: {roles(zh_lines)}", f"- Việt: {roles(vi_lines)}", ""]

    out += ["## Đơn vị theo tiết", "",
            "| tiết | Hán đv | Việt đv | Hán đoạn | Việt đoạn | Hán ký tự | Việt ký tự | Việt/Hán ký tự |",
            "|---|---|---|---|---|---|---|---|"]
    tot = [0] * 6
    for sec in zh_rep["sections"]:
        zu = [u for u in zh_units if u["sec"] == sec]
        vu = [u for u in vi_units if u["sec"] == sec]
        row = [len(zu), len(vu), len({u["para"] for u in zu}), len({u["para"] for u in vu}),
               sum(len(u["text"]) for u in zu), sum(len(u["text"]) for u in vu)]
        tot = [a + b for a, b in zip(tot, row)]
        ratio = row[5] / row[4] if row[4] else 0
        out.append(f"| {sec} | " + " | ".join(map(str, row)) + f" | {ratio:.2f} |")
    out.append("| **tổng** | " + " | ".join(map(str, tot)) + f" | {tot[5] / max(tot[4], 1):.2f} |")
    out.append("")

    warn = zh_rep["warnings"] + vi_rep["warnings"]
    out += ["## Cảnh báo", *(f"- {w}" for w in warn or ["(không có)"]), ""]
    out += ["## Chi tiết", "", f"Hán: 校勘記 ở {len(zh_rep['jiaokanji'])} trang, bỏ {zh_rep['running_heads']} tiêu đề chạy lề.", "",
            "### Việt: vùng chú thích bị nhãn `body`"]
    out += [f"- p{p} idx {i}: {t}" for p, i, t in vi_rep["footnote_zones"]]
    j = zh_rep["junk"]
    out += ["", f"### Hán: rác OCR bỏ — số trang {len(j['page_no'])}, watermark {len(j['watermark'])}"]
    out += [f"- p{p} idx {i}: {t}" for p, i, t in j["page_no"] + j["watermark"]]
    out += ["", f"### Hán: đơn vị `alone` (không dấu kết, tách riêng) — {len(zh_rep['alone'])} dòng"]
    out += [f"- p{p} idx {i} [{k}]: …{t}" for p, i, k, t in zh_rep["alone"]]
    out += ["", "### Việt: câu đối đề mục tiết (bỏ)"]
    out += [f"- p{p} {h}: {t}" for p, h, t in vi_rep["titles"]]
    out += ["", "### Việt: khối phiên âm (bỏ khỏi vế Việt)"]
    out += [f"- p{p} ({n} dòng): {t}" for p, n, t in vi_rep["phien_am"]]
    if vi_rep.get("dich_tho"):
        out += ["", "### Việt: khối dịch thơ (bỏ khỏi vế Việt)"]
        out += [f"- p{p} ({n} dòng): {t}" for p, n, t in vi_rep["dich_tho"]]
    return "\n".join(out) + "\n"


def cmd_punct(a: argparse.Namespace) -> None:
    from . import vianchor
    print(vianchor.run_punct(a.zh, Path(a.work), book_config(a.book)["zh_pages"]))


def cmd_resegment(a: argparse.Namespace) -> None:
    """Re-cut the Việt units of an existing work dir from its 01_lines.jsonl (no OCR / cleaning rerun)."""
    import shutil
    work, out = Path(a.work), Path(a.out)
    lines = read_jsonl(work / "01_lines.jsonl")
    old = read_jsonl(work / "02_units.jsonl")
    zh = [u for u in old if u["side"] == "zh"]
    vi = segment.units([ln for ln in lines if ln["side"] == "vi"], "vi", conj=a.conj_split)
    out.mkdir(parents=True, exist_ok=True)
    write_jsonl(out / "02_units.jsonl", zh + vi)
    for f in ("01_lines.jsonl", "mt_vi.jsonl"):
        if (work / f).exists():
            shutil.copyfile(work / f, out / f)
    n_conj = sum(1 for u in vi if u.get("conj"))
    print(f"{len(vi)} Việt units (was {len(old) - len(zh)}; {n_conj} pieces from conjunction cuts) -> {out / '02_units.jsonl'}")
    print("emb.npz of the old units does not fit: run the Kaggle signals kernel (EMB_ONLY, SPAN_VI = 12) on this folder")


def cmd_signals_local(a: argparse.Namespace) -> None:
    from . import hanviet, signals
    work = Path(a.work)
    from . import poetry
    if poetry.is_poem_work(work):
        print("poetry work dir: nothing to build, `align` scores Hán-Việt readings directly")
        return
    zh, vi, mt, emb = signals.load(work)
    ct, t, ck, k = hanviet.coverage(u["text"] for u in zh)
    print(f"Han-Viet coverage: {ct}/{t} char types, {ck}/{k} tokens ({ck / k:.2%})")
    print(f"MT: {len(mt)}/{len(zh)} units; embeddings: {'yes' if emb is not None else 'no (emb.npz missing)'}")
    from . import align
    vi_anchor = bool(zh) and "zsent" in zh[0]  # beads a-1: one Việt unit per row, a = 1..max_zh Hán clauses
    a.width = a.width or (signals.VI_ANCHOR_WIDTH if vi_anchor else 12)
    a.max_zh = a.max_zh or (8 if vi_anchor else 1)
    a.max_vi = a.max_vi or (1 if vi_anchor else 8)
    a.max_d = a.max_d or (5.0 if vi_anchor else 4.0)
    align.ACTIVE_MAX_ZH = a.max_zh
    secs = signals.build(work, width=a.width, max_d=a.max_d, max_vi=a.max_vi, max_d_short=a.max_d_short,
                         short_zh=a.short_zh, max_d_long=a.max_d_long, long_vi=a.long_vi)
    signals.save(secs, work / "04_signals.npz", params={"max_vi": a.max_vi, "max_zh": a.max_zh, "max_d": a.max_d,
                                                        "max_d_short": a.max_d_short, "short_zh": a.short_zh,
                                                        "max_d_long": a.max_d_long, "long_vi": a.long_vi})
    print(f"{sum(len(s['beads']) for s in secs)} candidate beads -> {work / '04_signals.npz'}")


def cmd_align(a: argparse.Namespace) -> None:
    from . import report, signals
    work = Path(a.work)
    from . import poetry
    if poetry.is_poem_work(work):
        rows = poetry.run_align(work)
        bad = sum(map(poetry.needs_check, rows))
        print(f"{len(rows)} beads, {bad} to check -> {work / '05_align.jsonl'}, {work / 'align_report.md'}")
        return
    from . import scorer
    secs = signals.load_saved(work / "04_signals.npz")
    # precedence: command line > work/scorer.json (+ grid params of 04_signals.npz) > v1 defaults
    meta = {}
    if (work / "scorer.json").exists():
        meta = json.loads((work / "scorer.json").read_text(encoding="utf-8"))
    meta = {**meta, **signals.load_params(work / "04_signals.npz")}
    if secs[0].get("anchor") == "vi":  # no Hán-first preference; scorer.json / the command line still win
        meta = {"merge_pen": 0.0, "cut_relief": 0.0, "type_prior": "smooth", **meta}
    p = scorer.params_from(meta)
    for k in ("null_pot", "merge_pen", "cut_relief", "quote_w", "type_prior", "null_ctx_pot", "null_ctx_thr",
              "swap_thr", "swap_k", "swap_pen", "extra_pot", "null_cut"):
        if getattr(a, k) is not None:
            p[k] = getattr(a, k)
    if a.no_swap:
        p["swap_thr"] = p["extra_pot"] = None
    swap_keys = ("swap_thr", "swap_k", "swap_near", "swap_near_thr", "swap_pen", "swap_rounds", "extra_pot", "null_cut")
    rows = report.run_align(work, secs, null_pot=p["null_pot"], rounds=a.rounds, ablation=not a.no_ablation,
                            merge_pen=p["merge_pen"], cut_relief=p["cut_relief"], quote_w=p["quote_w"],
                            type_prior=p["type_prior"], null_ctx=scorer.null_ctx_of(p),
                            grid={k: p.get(k) for k in ("max_vi", "max_zh", "max_d", "max_d_short", "short_zh", "max_d_long", "long_vi")},
                            swap_p={k: p[k] for k in swap_keys}, pass2_on=a.pass2)
    s = report.summary(rows)
    print(f"{s['beads']} beads, posterior >= 0.9: {s['ge90']:.1%}, >= 0.95: {s['ge95']:.1%}"
          f" -> {work / '05_align.jsonl'}, {work / 'align_report.md'}")


def cmd_triage_requests(a: argparse.Namespace) -> None:
    from . import triage
    work = Path(a.work)
    reqs, regions = triage.build_requests(work, a.tau)
    write_jsonl(work / "llm_requests.jsonl", reqs)
    print(f"{len(reqs)} requests ({len(regions)} regions) -> {work / 'llm_requests.jsonl'}")


def cmd_triage(a: argparse.Namespace) -> None:
    from . import triage
    work = Path(a.work)
    out, stats = triage.apply(work, a.tau, a.null_pot)
    (work / "triage_report.md").write_text(triage.render_report(work, out, stats, a.tau), encoding="utf-8")
    c = Counter(r["status"] for r in out)
    print(f"{len(out)} beads: " + ", ".join(f"{k} {c[k]}" for k in ("auto", "llm", "human")) +
          f" -> {work / '06_triage.jsonl'}, {work / 'triage_report.md'}")


def cmd_llmfix_requests(a: argparse.Namespace) -> None:
    from . import llmfix
    work = Path(a.work)
    reqs, wins = llmfix.build_requests(work, a.tau)
    write_jsonl(work / "llmfix_requests.jsonl", reqs)
    (work / "llmfix_windows.json").write_text(json.dumps(wins, ensure_ascii=False), encoding="utf-8")
    why = Counter(x for w in wins for x in w["why"])
    print(f"{len(reqs)} windows ({', '.join(f'{k} {v}' for k, v in why.most_common())}), "
          f"{sum(len(w['zh']) for w in wins)} Hán sentences -> {work / 'llmfix_requests.jsonl'}")


def cmd_llmfix(a: argparse.Namespace) -> None:
    from . import llmfix
    work = Path(a.work)
    _, tri, stats = llmfix.apply(work, a.tau, a.tau_llm, a.raw, max_loss=a.max_loss)
    (work / "llmfix_report.md").write_text(llmfix.render_report(work, tri, stats), encoding="utf-8")
    c = Counter(r["status"] for r in tri)
    print(f"{stats['parsed']}/{stats['windows']} windows used, {stats['changed']} changed; "
          + ", ".join(f"{k} {c[k]}" for k in ("auto", "llm", "human"))
          + f" -> {work / '05_align.jsonl'}, {work / '06_triage.jsonl'}, {work / 'llmfix_report.md'}")


def cmd_mt_refresh(a: argparse.Namespace) -> None:
    import json
    from . import mtrefresh
    work = Path(a.work)
    if a.pull:
        print(f"merged {mtrefresh.pull(work)} new MT rows -> {work / 'mt_vi.jsonl'}")
        return
    reqs = mtrefresh.stale(work, Path(a.review) if a.review else None)
    write_jsonl(work / "mt_requests.jsonl", reqs)
    (work / "mt_stale.json").write_text(json.dumps([r["id"] for r in reqs]), encoding="utf-8")
    print(f"{len(reqs)} stale Hán sentences -> {work / 'mt_requests.jsonl'}, {work / 'mt_stale.json'}")
    if a.push and reqs:
        mtrefresh.push(reqs)
        print("pushed; when the kernel is COMPLETE run: auto-aligner mt-refresh --work ... --pull")


def cmd_export(a: argparse.Namespace) -> None:
    from . import export
    work = Path(a.work)
    book = a.book or work.name
    out, failures = export.run(book, work, Path(a.review) if a.review else None, Path(a.out),
                               vi_first=a.vi_first, pairs_only=a.pairs_only, ocr_lines=Path(a.ocr_punct) if a.ocr_punct else None,
                               keep_in_text=Path(a.keep_in_text) if a.keep_in_text else None)
    print(f"export {book} -> {out}  (REPORT.md, {book}_parallel.tsv/.xlsx, 03_text_sach/)")
    if failures:
        print("!" * 60)
        print("SELF-CHECK FAILED:")
        for f in failures:
            print("  -", f)
        print("!" * 60)
        raise SystemExit(1)
    print("self-checks passed (no gold, no audit has been done)")


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(prog="auto-aligner")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prep", help="clean + structure + segment: lines.jsonl -> units")
    p.add_argument("--book", required=True)
    p.add_argument("--vi", required=True, help="ocr-vi/out/<book>/lines.jsonl")
    p.add_argument("--zh", required=True, help="ocr-zh/out/<book>/lines.jsonl")
    p.add_argument("--work", required=True, help="e.g. work/<book>")
    p.add_argument("--out", required=True, help="e.g. out/<book>")
    p.add_argument("--conj-split", action="store_true",
                   help="proposal 6: also cut long Việt clauses before thì / rồi / bèn (needs new embeddings)")
    p.add_argument("--items", help="poetry books: comma-separated item_id subset, e.g. T001,T004")
    p.set_defaults(func=cmd_prep)
    p = sub.add_parser("punct", help="vi-anchor books: punctuate the Hán lines -> 01_punct.jsonl (torch, CPU)")
    p.add_argument("--book", required=True)
    p.add_argument("--zh", required=True, help="ocr-zh/out/<book>/lines.jsonl")
    p.add_argument("--work", required=True)
    p.set_defaults(func=cmd_punct)
    p = sub.add_parser("resegment", help="re-cut Việt units from 01_lines.jsonl into another folder (proposal 6)")
    p.add_argument("--work", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--conj-split", action="store_true", help="also cut long clauses before thì / rồi / bèn")
    p.set_defaults(func=cmd_resegment)
    p = sub.add_parser("signals-local", help="bead features from units + Kaggle cache -> 04_signals.npz")
    p.add_argument("--work", required=True)
    p.add_argument("--width", type=float, default=None,
                   help="band half-width around the diagonal, in sentences (default 12; 96 for vi-anchor)")
    p.add_argument("--max-zh", type=int, default=None,
                   help="Hán atoms per bead (default 1 = Hán sentence is the row anchor; 8 for vi-anchor books)")
    p.add_argument("--max-d", type=float, default=None, help="prune beads with |Gale–Church length d| above this")
    p.add_argument("--max-d-short", type=float, default=None,
                   help="looser --max-d for Hán spans of at most --short-zh characters (paraphrased, long Việt)")
    p.add_argument("--short-zh", type=int, default=20)
    p.add_argument("--max-vi", type=int, default=None, help="Việt atoms per bead (default 8, v2 uses 12; 1 for vi-anchor)")
    p.add_argument("--max-d-long", type=float, default=None,
                   help="looser --max-d for beads of at least --long-vi Việt clauses (expanded translation)")
    p.add_argument("--long-vi", type=int, default=8)
    p.set_defaults(func=cmd_signals_local)
    p = sub.add_parser("align", help="scorer + HMM forward-backward -> 05_align.jsonl, align_report.md")
    p.add_argument("--work", required=True)
    p.add_argument("--rounds", type=int, default=2)
    p.add_argument("--null-pot", type=float, default=None, help="potential of 0-1 / 1-0 beads (default: scorer.json, else -5)")
    p.add_argument("--no-ablation", action="store_true")
    p.add_argument("--merge-pen", type=float, default=None, help="Hán-first prior: penalty per extra Hán sentence (3)")
    p.add_argument("--cut-relief", type=float, default=None,
                   help="added back per Việt span end inside a sentence (offsets the learnt cut_mid bias) (1.5)")
    p.add_argument("--quote-w", type=float, default=None, help="prior weight of quote_agree (0 = off)")
    p.add_argument("--type-prior", choices=["onehot", "smooth", "grouped"], default=None)
    p.add_argument("--null-ctx-pot", type=float, default=None, help="deeper 1-0 potential when both neighbours have a good bead")
    p.add_argument("--null-ctx-thr", type=float, default=None, help="'good bead' = best potential of a neighbour row >= this (0)")
    p.add_argument("--swap-thr", type=float, default=None,
                   help="proposal 5: potential a far mutual-best bead needs to become a swap link (v2: 2; absent = off)")
    p.add_argument("--swap-k", type=int, default=None, help="... and Hán sentences it must lie off the MAP path (3)")
    p.add_argument("--swap-pen", type=float, default=None, help="score penalty per swap link (3)")
    p.add_argument("--null-cut", type=float, default=None,
                   help="cost per end of a 0-1 bead that falls inside a Việt sentence (default: scorer.json, else off)")
    p.add_argument("--extra-pot", type=float, default=None,
                   help="0-1 potential inside a 校勘記 'Việt edition is longer' range (v2: -2; absent = null_pot)")
    p.add_argument("--no-swap", action="store_true", help="turn swap detection and extra_pot off")
    p.add_argument("--pass2", action="store_true",
                   help="Hán-first: pair leftover 1-0 / 0-1 rows regardless of position (vi-anchor always does)")
    p.set_defaults(func=cmd_align)
    p = sub.add_parser("triage-requests", help="05_align -> llm_requests.jsonl (judge + region prompts) for Kaggle")
    p.add_argument("--work", required=True)
    p.add_argument("--tau", type=float, default=0.9, help="τ_auto: posterior below it starts a region")
    p.set_defaults(func=cmd_triage_requests)
    p = sub.add_parser("triage", help="llm_raw.jsonl -> 06_triage.jsonl (auto/llm/human), triage_report.md")
    p.add_argument("--work", required=True)
    p.add_argument("--tau", type=float, default=0.9, help="τ_auto (use the same value as triage-requests)")
    p.add_argument("--null-pot", type=float, default=-5.0, help="must match the align run")
    p.set_defaults(func=cmd_triage)
    p = sub.add_parser("llmfix-requests", help="proposal 7: suspicious windows of 05_align -> llmfix_requests.jsonl")
    p.add_argument("--work", required=True)
    p.add_argument("--tau", type=float, default=0.8, help="a non-null row with posterior below this seeds a window")
    p.set_defaults(func=cmd_llmfix_requests)
    p = sub.add_parser("llmfix", help="proposal 7: llmfix_raw.jsonl -> 05_align.jsonl, 06_triage.jsonl (re-aligned windows)")
    p.add_argument("--work", required=True)
    p.add_argument("--raw", default="llmfix_raw.jsonl", help="Kaggle output file name inside --work")
    p.add_argument("--tau", type=float, default=0.9, help="auto status for rows outside windows (no 06_triage yet)")
    p.add_argument("--tau-llm", type=float, default=0.5, help="p_llm an LLM row off the MAP path needs for status llm")
    p.add_argument("--max-loss", type=float, default=None,
                   help="keep a window's LLM path only if its potential sum is at most this below the MAP path's")
    p.set_defaults(func=cmd_llmfix)
    p = sub.add_parser("mt-refresh", help="re-translate stale Hán sentences (edited / no MT) in one Kaggle batch")
    p.add_argument("--work", required=True)
    p.add_argument("--review", help="human-labelling/review/<book>: overlay its `edits` on the Hán text")
    p.add_argument("--push", action="store_true", help="upload the batch and run kernel aa-mt on Kaggle")
    p.add_argument("--pull", action="store_true", help="fetch the kernel output and merge it into mt_vi.jsonl")
    p.set_defaults(func=cmd_mt_refresh)

    p = sub.add_parser("export", help="aligned rows -> <MA>_parallel.tsv/.xlsx, clean texts, REPORT.md")
    p.add_argument("--work", required=True)
    p.add_argument("--review", help="human-labelling/review/<book>: use reviewed sections (locks, edits, splits)")
    p.add_argument("--out", required=True, help="e.g. out/<book>")
    p.add_argument("--book", help="file prefix MA (default: name of the work dir)")
    p.add_argument("--vi-first", action="store_true", help="columns Việt | Hán (default Hán | Việt)")
    p.add_argument("--pairs-only", action="store_true", help="leave rows with an empty side out of the TSV/XLSX")
    p.add_argument("--ocr-punct", metavar="LINES", help="ocr-zh lines.jsonl: Hán keeps only the OCR's punctuation")
    p.add_argument("--keep-in-text", metavar="JSON", help="junked atom ids that still belong in 03_text_sach")
    p.set_defaults(func=cmd_export)
    a = ap.parse_args(argv)
    a.func(a)


if __name__ == "__main__":
    main()
