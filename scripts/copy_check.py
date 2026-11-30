#!/usr/bin/env python3
"""Find word sequences that our script shares verbatim with another author's material.

Usage: copy_check.py SCRIPT [SOURCE ...] [--n 5]
SOURCE is a file or a folder (searched recursively for .txt, .md, .vtt, .srt: transcripts, and the teardown tables
with on-screen text — on-screen lines are checked only if a table holds them). Timestamps such as "[  1.6– 10.3]" and
subtitle timecodes are dropped, so a run can cross a line of the transcript. Contractions are expanded on both sides
("should've" = "should have"). Prints every shared run of N+ words once, with the first source file and how many
more; exit code 1 if any were found, 0 if none.
"""

import argparse
import re
import sys
from pathlib import Path

WORD = re.compile(r"[^\W_]+(?:'[^\W_]+)*")
TIMESTAMP = re.compile(
    r"\[\s*\d+(?:[.,]\d+)?\s*[–-]\s*\d+(?:[.,]\d+)?\s*\]"  # a timed transcript: [  1.6– 10.3]
    r"|\d{1,2}:\d{2}(?::\d{2})?(?:[.,]\d+)?(?:\s*-->\s*\d{1,2}:\d{2}(?::\d{2})?(?:[.,]\d+)?)?"  # vtt/srt
    r"|^language \w+ \([\d.]+\)$",  # a transcript header line
    re.M,
)
APOSTROPHES = str.maketrans({"’": "'", "ʼ": "'", "‘": "'", "`": "'"})
CONTRACTIONS = [
    ("n't", " not"),
    ("'ve", " have"),
    ("'re", " are"),
    ("'ll", " will"),
    ("'m", " am"),
]
SUFFIXES = {".txt", ".md", ".vtt", ".srt"}


def words(text: str) -> list[str]:
    text = TIMESTAMP.sub(" ", text.lower().translate(APOSTROPHES))
    for short, full in CONTRACTIONS:
        text = text.replace(short, full)
    return [w.replace("'", "") for w in WORD.findall(text)]


def ngrams(ws: list[str], n: int) -> set[tuple[str, ...]]:
    return {tuple(ws[i : i + n]) for i in range(len(ws) - n + 1)}


def sources(paths: list[str]) -> list[Path]:
    out = []
    for p in map(Path, paths):
        if p.is_dir():
            out += sorted(
                f for f in p.rglob("*") if f.suffix.lower() in SUFFIXES and f.is_file()
            )
        elif p.is_file():
            out.append(p)
        else:
            sys.exit(f"no such file or folder: {p}")
    return out


def merge(hits: set[tuple[str, ...]], ws: list[str], n: int) -> list[str]:
    """Join overlapping n-grams of the script back into maximal shared runs, in script order."""
    runs, i = [], 0
    while i <= len(ws) - n:
        if tuple(ws[i : i + n]) in hits:
            j = i
            while j + 1 <= len(ws) - n and tuple(ws[j + 1 : j + 1 + n]) in hits:
                j += 1
            runs.append(" ".join(ws[i : j + n]))
            i = j + 1  # a second run may overlap the tail of this one
        else:
            i += 1
    return runs


def main() -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("script")
    ap.add_argument("source", nargs="+")
    ap.add_argument(
        "--n",
        type=int,
        default=5,
        help="shortest shared run to report, in words (default 5)",
    )
    a = ap.parse_args()
    ws = words(Path(a.script).read_text())
    mine = ngrams(ws, a.n)
    where: dict[str, list[Path]] = {}
    for src in sources(a.source):
        shared = mine & ngrams(words(src.read_text(errors="ignore")), a.n)
        for run in merge(shared, ws, a.n):
            where.setdefault(run, []).append(src)
    for run, files in where.items():
        more = f" (+{len(files) - 1} more)" if len(files) > 1 else ""
        print(f"«{run}» — {files[0]}{more}")
    found = len(where)
    print(
        f"{found} shared run(s) of {a.n}+ words"
        if found
        else f"OK: no shared run of {a.n}+ words"
    )
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
