---
name: local-llm-tuner
description: >-
  Make local LLM inference faster without losing quality: measure a baseline you
  trust, run interleaved A/B tests, verify engine flags reach the runtime, apply
  quality gates proportionate to risk, and leave evidence another person can
  rerun. Use when the user wants more tokens per second from a local model
  (Strata, Gufo, llama.cpp, any OpenAI-compatible server), asks to tune, profile,
  or qualify an inference engine or a model change, or wants to A/B inference
  configurations on a Kubernetes or LLMKube cluster.
---

# Local LLM tuner

Goal: the fastest setup, the same quality, and proof the user can check without
trusting you. Work in small steps. Every number comes from a run you can point to.

Read `references/rules.md` first. It is short and not optional. If the work runs
on a cluster (Kubernetes, Flux, LLMKube), read `references/infrastructure.md`
before you start. Run the tuning agent and the benchmark driver on hardware other
than the engine under test, so measurement does not compete with inference.

## 0. Before touching anything

1. Write down the hardware (GPU + VRAM, CPU, RAM, OS, driver and engine version)
   and the model file (exact quantization, size). Check whether the model fits in
   VRAM. An MoE model that does not fit is limited by experts that live in system
   RAM, and the levers are different: expert cache hit rate, VRAM headroom.
2. Search what others get on the same card and model: the engine's issues and
   discussions, benchmark docs, Reddit (r/LocalLLaMA). Note recommended settings
   and reference numbers with links. If you end up ~20% below people on the same
   hardware, assume the mistake is on your side first.
3. Use the engine's official build and recommended settings as the baseline.
   Never start from a custom build.

## 1. Benchmark you trust

- `scripts/bench.py` — generation speed on a warm server, median over several
  prompts. Prints the server's own timings when it returns them, which are more
  precise than client timing.
- `scripts/bench_long.py` — prompt reading speed at several context sizes.
  Generation and reading are two different problems. Measure both.
- `scripts/bench_concurrent.py` — concurrent streams with mixed prompt sizes.
- Measure noise before anything else: run the baseline 3 times. If two baseline
  runs differ more than the gain you are hunting, fix the noise first (wallpaper
  engines, screen recorders, browsers, another model loaded, thermal throttling,
  a game in the background).
- Compare A/B by interleaving (A B A B A B), never "all A then all B".
- Keep raw output: command line, config, server log, and the JSON the scripts
  write. Sanitize credentials, authorization headers, sensitive environment
  variables, private prompts, and configuration snapshots before committing or
  publishing, even to a private repo. On a cluster, store evidence and
  qualification scripts in `joryirving/repo-bench` (see
  `references/infrastructure.md`).

## 2. Qualify workloads the way production runs them

- Use the model's recommended sampling settings (temperature, top_p, top_k,
  min_p, chat template, reasoning mode) for workload qualification. The numbers
  must reflect what production serves.
- Deterministic runs (temperature 0, fixed seed) are diagnostic tools: flag
  verification, regression detection, determinism checks. They are not universal
  quality gates.
- Cover the workload dimensions the change can affect: production context
  sizes, concurrent streams, mixed prefill/decode, tool continuations, cache
  reuse, expert residency, host/cgroup memory. `references/infrastructure.md`
  is a risk-based checklist: map the lever to the dimensions it touches, test
  those, and record what you skipped.
- Test proportionate to the risk of the change. A simple reversible configuration
  adjustment needs a representative baseline-vs-candidate run, not an exhaustive
  matrix.

## 3. Check flags really reach the engine

The most common "optimisation does nothing" story: the flag never arrived.
Wrappers and launchers rewrite arguments. After a change, verify the effective
runtime settings, not the launch arguments: read the engine's startup log, query
the runtime's config endpoint, and on a cluster check the manifest Flux actually
rendered. Speculative decoding should show acceptance rate in timings; no
acceptance number means no drafting.

## 4. Cheap wins first, one at a time

In order, each one measured alone against the baseline:

1. Engine options for the GPU family (read the engine's docs: backend, env var
   list).
2. Speculative decoding (MTP / draft model): depth 2 vs 3, min-p threshold.
   Check acceptance, not only speed.
3. Memory split: VRAM reserved, expert cache size, what lives on CPU (vision
   tower, draft head).
4. Prompt-path settings: prefill chunk size, GEMM tuning tables for the exact
   GPU and model shapes.

Several flags at once: if a bundle wins, keep it only after bisecting it.
Bundles often hide one flag that is slower or changes outputs. Write "did
nothing / made worse" results down too; they save the next person time.

Continue through unsuccessful experiments within the user's authorization. A
failed candidate is a recorded result, not a stop signal.

## 5. Quality gates, proportionate to risk

- Model failure vs engine regression: when a candidate looks worse on quality,
  run a matched control first — same prompts and settings on the reference build
  or another engine. Only then decide whose fault it is. See
  `references/infrastructure.md`.
- Long-context recall: `scripts/needles.py` — hidden facts in 6K–24K tokens of
  filler, exact-match score. A kernel that reads out of bounds can look FASTER
  while recall collapses (seen: 24/24 → 7/24). Required for kernel or
  context-path changes.
- Determinism: `scripts/same_output.py` — compare answers across runs. The
  baseline is usually bit-identical run to run; a candidate that is not changed
  the math (reduction order, race). Not automatically wrong, but write it down.
  This is a diagnostic, not a universal gate.
- Task score the user cares about (code tests run, math exact answers): same
  prompts, same settings, baseline vs candidate, automatic grading. Required
  when the change could affect quality.
- Any kernel change: bitwise parity test against the reference kernel on random
  inputs, if the engine has one.
- For a low-risk reversible tweak, run the gates that match its risk. Write down
  what you skipped and why.

## 6. Profile before writing code

Find where time goes before changing kernels: `rocprofv3` (AMD), `nsys` / `ncu`
(NVIDIA), the engine's own timing env vars. Typical findings: kernel launch gaps
(many tiny kernels → fusion helps), GEMM kernel picks 2–5x off on shapes (→
tuning table), CPU waiting on RAM-resident experts (→ VRAM / cache hit rate).

## 7. Code changes

- Work on a branch from the engine's latest main, not an old release.
- Keep every new path opt-in (env var or flag) and the default path
  byte-identical.
- Build the backend files you touch, or say which ones you could not build.
- Run parity tests and the quality gates that match the risk. Engine code
  assumes model shapes (head count, group size); check the assumption holds for
  the model before trusting any speed number.

## 8. Report and give back

- `AUDIT.md`: hardware, baseline, every change with before/after numbers, raw
  log paths, what failed, what was not tested. Self-contained, so the user can
  paste it into another AI and have it checked.
- `verify.sh`: reruns baseline vs final in one command.
- On a cluster, put `AUDIT.md`, `verify.sh`, raw evidence, and qualification
  scripts in `joryirving/repo-bench`. Restore production before you finish:
  temporary deployments deleted, config changes reverted, production state
  confirmed against the starting state.
- Real fixes and per-GPU tables go upstream as pull requests (see
  `references/contributing.md`). Do not publish fork prebuilt binaries "the
  faster engine": nobody can audit it, and it stops receiving updates the day it
  is made.

See `references/pitfalls.md` for mistakes that cost hours the first time.
