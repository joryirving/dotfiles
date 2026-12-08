#!/usr/bin/env python3
"""Generation speed: warm-up, then 3 prompts x --rep, temperature 0. Prints each run and the median.
Uses the server's own timings (predicted_per_second) when present, else client-side timing.
Example: bench.py --url http://127.0.0.1:8080 --rep 3 --out raw/base.json"""
import argparse, json, statistics
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # works with python -I too
from common import chat

P = ["Write a Python LRUCache class with O(1) get/put, unit tests, and a short explanation.",
     "Write an original 500-word story about an abandoned lighthouse that lights up again during a storm.",
     "Explain in detail how TCP works: handshake, congestion control, retransmissions."]

a = argparse.ArgumentParser(); a.add_argument("--url", default="http://127.0.0.1:8080"); a.add_argument("--model", default="local")
a.add_argument("--rep", type=int, default=2); a.add_argument("--tokens", type=int, default=400); a.add_argument("--out")
o = a.parse_args()
chat(o.url, o.model, P[0], 32, stream=True)  # warm-up
speeds, rows = [], []
for i in range(o.rep):
    for p in P:
        text, t, cli = chat(o.url, o.model, p, o.tokens, stream=True)
        s = t.get("predicted_per_second") or cli or 0.0
        acc = (t.get("draft_n_accepted"), t.get("draft_n")) if "draft_n" in t else None
        speeds.append(s); rows.append({"prompt": p, "tok_s": s, "client_tok_s": cli, "timings": t, "text": text})
        print(f"  {s:7.1f} tok/s" + (f"  client {cli:6.1f}" if cli else "") + (f"  draft accepted {acc[0]}/{acc[1]}" if acc else ""), flush=True)
print(f"MEDIAN {statistics.median(speeds):.1f}  min {min(speeds):.1f}  max {max(speeds):.1f}  n={len(speeds)}")
if o.out:
    json.dump(rows, open(o.out, "w"), ensure_ascii=False, indent=1)
