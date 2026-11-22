"""Build kaggle/signals_kvl/signals.ipynb from signals.py for Kiến Văn Lục: MT + embeddings, Việt spans up to 16."""
import json
from pathlib import Path

here = Path(__file__).parent
src = (here / "signals.py").read_text(encoding="utf-8")
src = src.replace("EMB_ONLY = True ", "EMB_ONLY = False", 1).replace("SPAN_ZH, SPAN_VI = 3, 12", "SPAN_ZH, SPAN_VI = 3, 16", 1)
assert "EMB_ONLY = False" in src and "SPAN_VI = 3, 16" in src.replace("SPAN_ZH, SPAN_VI = 3, 16", "SPAN_VI = 3, 16")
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
(here / "signals_kvl" / "signals.ipynb").write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
