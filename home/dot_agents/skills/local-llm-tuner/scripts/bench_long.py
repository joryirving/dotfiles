#!/usr/bin/env python3
"""Prompt reading speed at several context sizes (deterministic filler), plus generation speed after it.
Example: bench_long.py --url http://127.0.0.1:8080 --sizes 8000,40000,80000 --out raw/long-base.json
(sizes are in characters; ~4 characters per token for English filler)."""
import argparse, json
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # works with python -I too
from common import chat, filler

a = argparse.ArgumentParser(); a.add_argument("--url", default="http://127.0.0.1:8080"); a.add_argument("--model", default="local")
a.add_argument("--sizes", default="8000,40000,80000"); a.add_argument("--rep", type=int, default=2); a.add_argument("--tag", default="long")
a.add_argument("--out")
o = a.parse_args(); rows = []
for n in map(int, o.sizes.split(",")):
    for k in range(o.rep):
        # a different text each run, so no prompt cache can help; the same text across A/B arms (seeded by tag)
        msg = filler(n, f"{o.tag}-{n}-{k}") + "\n\nSummarise the text above in five sentences."
        text, t, _ = chat(o.url, o.model, msg, 200)
        rows.append({"chars": n, "timings": t, "text": text})
        print(f"  prompt {t.get('prompt_n')} tok: read {t.get('prompt_per_second')} tok/s, write {t.get('predicted_per_second')} tok/s", flush=True)
if o.out:
    json.dump(rows, open(o.out, "w"), ensure_ascii=False, indent=1)
