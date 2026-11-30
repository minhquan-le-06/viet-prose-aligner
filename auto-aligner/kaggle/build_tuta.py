"""Build kaggle/signals_tuta/signals.ipynb from signals.py for Thiền uyển tập anh (vi-anchor book):
MT per Hán clause (4 previous clauses as background), embeddings of Hán spans 1..8 and single Việt sentences."""
import json
from pathlib import Path

here = Path(__file__).parent
src = (here / "signals.py").read_text(encoding="utf-8")
for old, new in (("EMB_ONLY = True ", "EMB_ONLY = False"), ("SPAN_ZH, SPAN_VI = 3, 12", "SPAN_ZH, SPAN_VI = 8, 1"),
                 ("CTX = 2 ", "CTX = 4 ")):
    assert src.count(old) == 1, old
    src = src.replace(old, new)
compile(src, "signals_tuta", "exec")
cells, cur = [], []
for line in src.splitlines(keepends=True):
    if line.startswith("# %%") and cur:
        cells.append(cur)
        cur = []
    cur.append(line)
cells.append(cur)
nb = {"cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": c} for c in cells],
      "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                   "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
(here / "signals_tuta").mkdir(exist_ok=True)
(here / "signals_tuta" / "signals.ipynb").write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
print(here / "signals_tuta" / "signals.ipynb")
