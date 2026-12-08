#!/usr/bin/env python3
"""Concurrent streams with mixed prompt sizes (prefill/decode mix).
Fires --streams workers at once; each gets a prompt size cycled from --sizes
(characters, ~4 chars per token) and generates --tokens. Reports per-stream and
median generation speed plus wall time per round. Prompts are seeded by
--tag and stream index, so A/B arms with the same tag run identical work.
Example: bench_concurrent.py --url http://127.0.0.1:8080 --streams 4 --sizes 2000,20000 --tokens 300 --out raw/conc-base.json"""
import argparse, json, statistics, threading, time
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # works with python -I too
from common import chat, filler

a = argparse.ArgumentParser()
a.add_argument("--url", default="http://127.0.0.1:8080"); a.add_argument("--model", default="local")
a.add_argument("--streams", type=int, default=4)
a.add_argument("--sizes", default="2000,20000")  # prompt characters, cycled across streams
a.add_argument("--tokens", type=int, default=300); a.add_argument("--rounds", type=int, default=1)
a.add_argument("--tag", default="conc"); a.add_argument("--out")
o = a.parse_args()

sizes = [int(s) for s in o.sizes.split(",")]
all_rounds = []

def run_round(rnd):
    results = [None] * o.streams
    def worker(i):
        n = sizes[i % len(sizes)]
        msg = filler(n, f"{o.tag}-{i}") + "\n\nSummarise the text above in five sentences."
        t0 = time.time()
        text, tim, cli = chat(o.url, o.model, msg, o.tokens, stream=True)
        results[i] = {"chars": n, "wall_s": round(time.time() - t0, 2), "timings": tim,
                      "client_tok_s": cli, "text": text}
    threads = [threading.Thread(target=worker, args=(i,)) for i in range(o.streams)]
    t0 = time.time()
    for t in threads: t.start()
    for t in threads: t.join()
    wall = time.time() - t0
    speeds = [(r["timings"].get("predicted_per_second") or r["client_tok_s"] or 0.0) for r in results]
    print(f"round {rnd}: wall {wall:.1f}s  per-stream gen tok/s: "
          + " ".join(f"{s:.1f}" for s in speeds) + f"  median {statistics.median(speeds):.1f}", flush=True)
    all_rounds.append({"round": rnd, "wall_s": round(wall, 2), "streams": results})

for rnd in range(o.rounds):
    run_round(rnd)
if o.out:
    json.dump(all_rounds, open(o.out, "w"), ensure_ascii=False, indent=1)