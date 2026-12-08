"""Shared helpers: one OpenAI-compatible chat request, server timings, deterministic filler text."""
import json, random, time, urllib.request

def chat(url, model, prompt, max_tokens, stream=False, timeout=1800):
    """Return (text, timings or {}, client_tok_per_s or None). temperature 0, seed 1."""
    body = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}], "max_tokens": max_tokens,
                       "temperature": 0, "seed": 1, "stream": stream}).encode()
    req = urllib.request.Request(url.rstrip("/") + "/v1/chat/completions", body, {"Content-Type": "application/json"})
    r = urllib.request.urlopen(req, timeout=timeout)
    if not stream:
        d = json.load(r)
        m = d["choices"][0]["message"]
        return (m.get("reasoning_content") or "") + (m.get("content") or ""), d.get("timings") or {}, None
    text, tim, first, n = "", {}, None, 0
    for line in r:
        line = line.strip()
        if not line.startswith(b"data:") or line == b"data: [DONE]":
            continue
        d = json.loads(line[5:])
        tim = d.get("timings") or tim
        for c in d.get("choices", []):
            de = c.get("delta", {})
            piece = (de.get("reasoning_content") or "") + (de.get("content") or "")
            if piece:
                text += piece; n += 1; first = first or time.time()
    cli = (n - 1) / (time.time() - first) if first and n > 1 else None
    return text, tim, cli

_W = ("the river city old map north lamp quiet stone market winter harbor train window letter garden road morning "
      "clock bridge rain field library bell paper tower village light boat forest hill story evening door").split()

def filler(n_chars, seed):
    """Deterministic, copyright-free filler text of about n_chars characters."""
    r = random.Random(seed); out = []; size = 0
    while size < n_chars:
        s = " ".join(r.choice(_W) for _ in range(r.randint(8, 18))).capitalize() + "."
        if r.random() < 0.15:
            s += "\n"
        out.append(s); size += len(s) + 1
    return " ".join(out)
