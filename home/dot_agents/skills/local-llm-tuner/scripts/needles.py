#!/usr/bin/env python3
"""Long-context recall: 8 prompts (~6K to ~24K tokens of filler), 6 hidden facts each, asks for 3 -> exact score /24.
A candidate must score like the baseline. Example: needles.py --url http://127.0.0.1:8080 --out raw/needles-base.json"""
import argparse, json, random, re
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # works with python -I too
from common import chat, filler

a = argparse.ArgumentParser(); a.add_argument("--url", default="http://127.0.0.1:8080"); a.add_argument("--model", default="local")
a.add_argument("--out"); o = a.parse_args()
R = random.Random(1234); ok = tot = 0; rows = []
for i in range(8):
    txt = filler(24000 + i * 10000, f"needles-{i}")
    facts = [(f"locker {R.randrange(100, 999)}", str(R.randrange(1000, 9999))) for _ in range(6)]
    for k, v in facts:
        p = R.randrange(0, len(txt)); p = txt.rfind(" ", 0, p) + 1
        txt = txt[:p] + f"Important note: the code of {k} is {v}. " + txt[p:]
    q = R.sample(facts, 3)
    msg = (txt + "\n\nThe text above hides notes of the form 'the code of locker N is XXXX'. Give the code of: "
           + ", ".join(k for k, _ in q) + ". Answer one line per locker, format 'locker N: XXXX'.")
    text, t, _ = chat(o.url, o.model, msg, 1500)
    s = sum(bool((m := re.search(re.escape(k) + r"\D{0,6}(\d{4})", text)) and m.group(1) == v) for k, v in q)
    ok += s; tot += 3; rows.append({"i": i, "asked": q, "answer": text, "score": s, "prompt_n": t.get("prompt_n")})
    print(f"  {i}: {t.get('prompt_n')} tok -> {s}/3", flush=True)
print(f"NEEDLES {ok}/{tot}")
if o.out:
    json.dump(rows, open(o.out, "w"), ensure_ascii=False, indent=1)
