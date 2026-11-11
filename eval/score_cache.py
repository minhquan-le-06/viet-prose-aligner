"""Score a merged Việt OCR cache (<workdir>/ocr/vi_NNNN.json) against the reference pages.

usage: score_cache.py <workdir> [name] [-v]       pages: env PAGES=7,8,9 (default) or 10,11
The cache goes through the same layout + footnote-marker cleanup as `ocr-vi export`.
"""
import io
import json
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import eval_vi  # noqa: E402
from ocr_vi.base import OcrLine  # noqa: E402
from ocr_vi.layout import strip_footnote_markers, vi_layout  # noqa: E402

work = Path(sys.argv[1])
name = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != "-v" else "cache"
out = work / f"_score_{name}"
out.mkdir(exist_ok=True)
for p in eval_vi.PAGES:
    data = json.loads((work / "ocr" / f"vi_{p:04d}.json").read_text(encoding="utf-8"))
    w, h = Image.open(work / "pages" / f"vi_{p:04d}.png").size
    lines = vi_layout([OcrLine.from_dict(d) for d in data["lines"]], w, h)
    strip_footnote_markers(lines)
    body = [ln for ln in lines if ln.kind in ("body", "heading")]
    io.open(out / f"hyp_vi{p}.txt", "w", encoding="utf8").write("\n".join(ln.text for ln in body) + "\n")
    flags = sum(1 for ln in body if "ocr_disagree" in ln.flags), sum(1 for ln in body if "ocr_fallback" in ln.flags)
    print(f"p{p}: {len(body)} body lines, {flags[0]} disputed, {flags[1]} fallback, "
          f"verse {sum('verse' in ln.flags for ln in body)}, engine {body[0].engine if body else '-'}")
eval_vi.score(out, "-v" in sys.argv)
