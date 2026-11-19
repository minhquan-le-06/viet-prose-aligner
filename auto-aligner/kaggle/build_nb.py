"""Build signals.ipynb from signals.py (cells split on lines starting with '# %%')."""
import json
import sys
from pathlib import Path

here = Path(__file__).parent
src = (here / "signals.py").read_text(encoding="utf-8")
cells, cur = [], []
for line in src.splitlines(keepends=True):
    if line.startswith("# %%") and cur:
        cells.append(cur)
        cur = []
    cur.append(line)
cells.append(cur)
nb = {
    "cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": c}
              for c in cells],
    "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                 "language_info": {"name": "python"}},
    "nbformat": 4, "nbformat_minor": 5,
}
out = here / (sys.argv[1] if len(sys.argv) > 1 else "signals.ipynb")
out.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
print(out)
