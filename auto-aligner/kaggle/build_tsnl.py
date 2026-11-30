"""Build the Thượng sĩ ngữ lục (prose) kernels: kaggle/signals_tsnl/ (MT + embeddings, from signals.py) and
kaggle/llm_tsnl/ (triage LLM, llm.py unchanged). Own kernels and datasets so Hoan Châu Ký's are untouched."""
import json
from pathlib import Path

here = Path(__file__).parent


def notebook(src: str) -> dict:
    compile(src, "kernel", "exec")
    cells, cur = [], []
    for line in src.splitlines(keepends=True):
        if line.startswith("# %%") and cur:
            cells.append(cur)
            cur = []
        cur.append(line)
    cells.append(cur)
    return {"cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": c}
                      for c in cells],
            "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                         "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}


def kernel(folder: str, name: str, code: str, src: str, dataset: str) -> None:
    out = here / folder
    out.mkdir(exist_ok=True)
    (out / code).write_text(json.dumps(notebook(src), ensure_ascii=False, indent=1), encoding="utf-8")
    meta = {"id": f"lmcu000/{name}", "title": name, "code_file": code, "language": "python",
            "kernel_type": "notebook", "is_private": True, "enable_gpu": True, "enable_tpu": False,
            "enable_internet": True, "dataset_sources": [f"lmcu000/{dataset}"], "kernel_sources": [],
            "competition_sources": [], "model_sources": []}
    (out / "kernel-metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(out / code)


signals = (here / "signals.py").read_text(encoding="utf-8")
# no mt_vi.jsonl yet, so run MT too; Hán units are short clauses, so give Hy-MT2 more of them as background
for old, new in (("EMB_ONLY = True ", "EMB_ONLY = False"), ("CTX = 2 ", "CTX = 4 ")):
    assert signals.count(old) == 1, old
    signals = signals.replace(old, new)
kernel("signals_tsnl", "aa-signals-tsnl", "signals.ipynb", signals, "aa-units-tsnl")
kernel("llm_tsnl", "aa-llm-tsnl", "llm.ipynb", (here / "llm.py").read_text(encoding="utf-8"), "aa-llm-requests-tsnl")
