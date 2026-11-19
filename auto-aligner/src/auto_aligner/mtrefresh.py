"""mt-refresh: re-translate the Hán sentences whose MT is stale, in one small Kaggle batch.

A Hán sentence is stale when its current text differs from the text its MT was made for (`zh` in
mt_vi.jsonl), or it has no MT. The current text is 02_units, overlaid with the review edits
(`edits: {atom_id: text}` in human-labelling/review/<book>/*.json) when --review is given.

  mt-refresh --work W [--review DIR]          list stale sentences, write W/mt_requests.jsonl + W/mt_stale.json
  mt-refresh --work W [--review DIR] --push   also upload the batch (dataset <user>/aa-mt-requests) and run
                                              kernel <user>/aa-mt (kaggle/mt/, Hy-MT2-7B, same prompt as signals)
  mt-refresh --work W --pull                  fetch the kernel output and merge it into mt_vi.jsonl
"""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

from .io import read_jsonl, write_jsonl

ROOT = Path(__file__).resolve().parents[2]  # auto-aligner/
UPLOAD = ROOT / "kaggle_upload_mt"
KERNEL = ROOT / "kaggle" / "mt"


def review_edits(review: Path | None) -> dict:
    out = {}
    if review and review.exists():
        for f in sorted(review.glob("*.json")):
            try:
                d = json.loads(f.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            for k, v in (d.get("edits") or {}).items():
                if k.startswith("zh") and isinstance(v, str):
                    out[k] = v
    return out


def stale(work: Path, review: Path | None = None) -> list[dict]:
    """Requests {id, text, ctx} for every stale Hán sentence; ctx = 2 previous sentences of the section."""
    zh = [u for u in read_jsonl(work / "02_units.jsonl") if u["side"] == "zh"]
    edits = review_edits(review)
    text = {u["id"]: edits.get(u["id"], u["text"]) for u in zh}
    mt_p = work / "mt_vi.jsonl"
    mt = {r["id"]: r for r in read_jsonl(mt_p)} if mt_p.exists() else {}
    out = []
    for k, u in enumerate(zh):
        r = mt.get(u["id"])
        if r and r.get("mt_vi") and r.get("zh", u["text"]) == text[u["id"]]:
            continue
        ctx = [text[zh[q]["id"]] for q in (k - 2, k - 1) if q >= 0 and zh[q]["sec"] == u["sec"]]
        out.append({"id": u["id"], "text": text[u["id"]], "ctx": ctx})
    return out


def _kaggle(*args) -> str:
    p = subprocess.run(["kaggle", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode:
        raise SystemExit(f"kaggle {' '.join(args)} failed:\n{p.stdout[-2000:]}\n{p.stderr[-2000:]}")
    return p.stdout


def push(reqs: list[dict]) -> None:
    write_jsonl(UPLOAD / "mt_requests.jsonl", reqs)
    meta = json.loads((UPLOAD / "dataset-metadata.json").read_text(encoding="utf-8"))
    exists = subprocess.run(["kaggle", "datasets", "status", meta["id"]], capture_output=True).returncode == 0
    if exists:
        _kaggle("datasets", "version", "-p", str(UPLOAD), "-m", f"{len(reqs)} stale sentences")
    else:
        _kaggle("datasets", "create", "-p", str(UPLOAD))
    print(_kaggle("kernels", "push", "-p", str(KERNEL), "--accelerator", "NvidiaTeslaT4").strip()[-300:])


def pull(work: Path) -> int:
    kid = json.loads((KERNEL / "kernel-metadata.json").read_text(encoding="utf-8"))["id"]
    tmp = work / "_mt_refresh_out"
    shutil.rmtree(tmp, ignore_errors=True)
    _kaggle("kernels", "output", kid, "-p", str(tmp))
    new = {r["id"]: r for r in read_jsonl(tmp / "mt_refresh.jsonl")}
    rows = read_jsonl(work / "mt_vi.jsonl") if (work / "mt_vi.jsonl").exists() else []
    have = {r["id"] for r in rows}
    rows = [({"id": r["id"], "mt_vi": new[r["id"]]["mt_vi"], "parts": [new[r["id"]]["mt_vi"]],
              "zh": new[r["id"]]["text"]} if r["id"] in new else r) for r in rows]
    rows += [{"id": k, "mt_vi": v["mt_vi"], "parts": [v["mt_vi"]], "zh": v["text"]} for k, v in new.items() if k not in have]
    order = {u["id"]: k for k, u in enumerate(read_jsonl(work / "02_units.jsonl"))}
    rows.sort(key=lambda r: order.get(r["id"], 1 << 30))
    write_jsonl(work / "mt_vi.jsonl", rows)
    shutil.rmtree(tmp, ignore_errors=True)
    return len(new)
