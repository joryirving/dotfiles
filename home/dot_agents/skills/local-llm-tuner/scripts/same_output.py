#!/usr/bin/env python3
"""Compare the texts saved by bench.py / bench_long.py (--out files).
same_output.py ref.json other1.json other2.json ...  -> per file: how many answers are identical to ref, and for the
others how far (in % of characters) they stay identical before diverging.
Run the baseline twice first: if the baseline itself is not identical run to run, the engine is not deterministic
and this check can only compare quality, not bits."""
import json, os, sys

ref = [r["text"] for r in json.load(open(sys.argv[1]))]
for f in sys.argv[2:]:
    other = [r["text"] for r in json.load(open(f))]; marks = []
    for a, b in zip(ref, other):
        n = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        marks.append("=" if a == b else f"{100 * n // max(len(a), 1)}%")
    print(f"{os.path.basename(f):28s} identical {marks.count('=')}/{len(marks)}  {' '.join(marks)}")
