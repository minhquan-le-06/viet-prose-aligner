"""Build hanviet.tsv: Hán char -> Hán-Việt readings (space-separated), one char per line.

Sources, in priority order:
  1. ph0ngp/hanviet-pinyin-wordlist hanviet.csv (MIT, Copyright (c) 2024 Phong Phan): main Hán-Việt table.
  2. Unihan kVietnamese: fallback for chars missing from 1 (it mixes in some Nôm readings).
  3. Unihan variants (kTraditionalVariant, kSimplifiedVariant, kSemanticVariant, kZVariant):
     a char still missing borrows the readings of a variant (e.g. 却 -> 卻, 吴 -> 吳).

Run: .venv/Scripts/python -I data/hanviet/fetch_unihan.py   (writes hanviet.tsv next to this script)
"""
import ast
import csv
import io
import re
import sys
import urllib.request
import zipfile
from pathlib import Path

UNIHAN = "https://www.unicode.org/Public/UCD/latest/ucd/Unihan.zip"
PHONGP = "https://raw.githubusercontent.com/ph0ngp/hanviet-pinyin-wordlist/main/hanviet.csv"
VARIANTS = ("kTraditionalVariant", "kSimplifiedVariant", "kSemanticVariant", "kZVariant")


def get(url: str) -> bytes:
    return urllib.request.urlopen(url, timeout=120).read()


def cp(s: str) -> str:
    return chr(int(s[2:], 16))


def main() -> None:
    out = Path(__file__).resolve().parent / "hanviet.tsv"
    table: dict[str, list[str]] = {}
    for r in csv.DictReader(io.StringIO(get(PHONGP).decode("utf-8"))):
        for rd in ast.literal_eval(r["hanviet"]):
            rd = rd.strip().lower()
            if rd and rd not in table.setdefault(r["char"], []):
                table[r["char"]].append(rd)
    n_main = len(table)

    kviet: dict[str, list[str]] = {}
    variants: dict[str, list[str]] = {}
    with zipfile.ZipFile(io.BytesIO(get(UNIHAN))) as z:
        for name in z.namelist():
            for line in z.read(name).decode("utf-8").splitlines():
                parts = line.split("\t")
                if len(parts) != 3:
                    continue
                if parts[1] == "kVietnamese":
                    kviet[cp(parts[0])] = parts[2].lower().split()
                elif parts[1] in VARIANTS:
                    variants.setdefault(cp(parts[0]), []).extend(
                        cp(v) for v in re.findall(r"U\+[0-9A-F]+", parts[2]))
    for ch, rds in kviet.items():
        table.setdefault(ch, rds)
    n_kv = len(table) - n_main
    added = {}
    for ch, vs in variants.items():
        if ch not in table:
            for v in vs:
                if v in table:
                    added[ch] = table[v]
                    break
    table.update(added)

    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# char\treadings. Sources: {PHONGP} (MIT); {UNIHAN} kVietnamese + variants\n")
        for ch in sorted(table):
            f.write(f"{ch}\t{' '.join(table[ch])}\n")
    print(f"{out}: {len(table)} chars (main {n_main}, kVietnamese {n_kv}, variants {len(added)})",
          file=sys.stderr)


if __name__ == "__main__":
    main()
