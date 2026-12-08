#!/usr/bin/env python3
"""Concurrent streams with mixed prompt sizes (prefill/decode mix).
Fires --streams workers at once; each gets a prompt size cycled from --sizes
(characters, ~4 chars per token) and generates --tokens.

Cold rounds (--cold, default 1) use a distinct deterministic prompt per round,
seeded by tag, round, and stream, so cold rounds never reuse each other's
prompt cache. Warm rounds (--warm, default 0) repeat the last cold round's
prompts to measure repeat-prompt behavior. A/B arms run identical work when
they share --tag.

Rate labels: server-reported predicted_per_second is tokens/s. The client-side
rate counts streaming events, not tokens, so it is reported as events/s. Use
server timings for token rates.
Example: bench_concurrent.py --url http://127.0.0.1:8080 --streams 4 --sizes 2000,20000 --tokens 300 --cold 2 --warm 1 --out raw/conc-base.json"""
import argparse, json, statistics, threading, time
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # works with python -I too
from common import chat, filler

a = argparse.ArgumentParser()
a.add_argument("--url", default="http://127.0.0.1:8080"); a.add_argument("--model", default="local")
a.add_argument("--streams", type=int, default=4)
a.add_argument("--sizes", default="2000,20000")  # prompt characters, cycled across streams
a.add_argument("--tokens", type=int, default=300)
a.add_argument("--cold", type=int, default=1, help="cold rounds, distinct prompts per round")
a.add_argument("--warm", type=int, default=0, help="warm rounds, repeating the last cold round's prompts")
a.add_argument("--tag", default="conc"); a.add_argument("--out")
o = a.parse_args()

sizes = [int(s) for s in o.sizes.split(",")]
all_rounds = []

def run_round(phase, seed_prefix, rnd):
    results = [None] * o.streams
    def worker(i):
        n = sizes[i % len(sizes)]
        msg = filler(n, f"{seed_prefix}-{i}") + "\n\nSummarise the text above in five sentences."
        t0 = time.time()
        text, tim, cli = chat(o.url, o.model, msg, o.tokens, stream=True)
        results[i] = {"chars": n, "wall_s": round(time.time() - t0, 2), "timings": tim,
                      "client_events_s": cli, "text": text}
    threads = [threading.Thread(target=worker, args=(i,)) for i in range(o.streams)]
    t0 = time.time()
    for t in threads: t.start()
    for t in threads: t.join()
    wall = time.time() - t0
    def fmt(r):
        s = r["timings"].get("predicted_per_second")
        if s: return f"{s:.1f} tok/s"
        return f"{r['client_events_s']:.1f} ev/s" if r["client_events_s"] else "?"
    server = [r["timings"].get("predicted_per_second") for r in results]
    med = statistics.median([s for s in server if s]) if any(server) else None
    print(f"{phase} {rnd}: wall {wall:.1f}s  " + " ".join(fmt(r) for r in results)
          + (f"  server median {med:.1f} tok/s" if med else "  (no server timings)"), flush=True)
    all_rounds.append({"phase": phase, "round": rnd, "seed_prefix": seed_prefix,
                       "wall_s": round(wall, 2), "streams": results})

for j in range(o.cold):
    run_round("cold", f"{o.tag}-cold{j}", j)
if o.cold and o.warm:
    warm_seed = f"{o.tag}-cold{o.cold - 1}"
    for k in range(o.warm):
        run_round("warm", warm_seed, k)
if o.out:
    json.dump(all_rounds, open(o.out, "w"), ensure_ascii=False, indent=1)
