# Upstream source

local-llm-tuner, pinned commit `9f678a4a1d8d6e8ee505ef9e73fbe44c24b690e7`
(2026-12-06).

Source: https://github.com/Chaussure-sous-tes-pieds/local-llm-tuner

License: MIT. Copyright (c) 2026 Chaussure-sous-tes-pieds. See LICENSE.

Kept verbatim from upstream:

- `references/rules.md`, `references/pitfalls.md`, `references/contributing.md`
- `scripts/common.py`, `scripts/bench.py`, `scripts/bench_long.py`,
  `scripts/needles.py`, `scripts/same_output.py`

Adapted for the joryirving stack (Kubernetes, Flux, LLMKube, Strata, Gufo,
llama.cpp):

- `SKILL.md`: rewritten in place. Keeps the upstream method (trusted baseline,
  noise measurement, interleaved A/B, flag verification, cheap wins one at a
  time, quality gates, profiling, upstream contribution) and adds: recommended
  sampling settings for workload qualification, deterministic runs as diagnostics
  rather than universal gates, gates proportionate to risk, matched controls for
  model failures vs engine regressions, evidence and qualification scripts in
  `joryirving/repo-bench`, and restoring production before finishing.
- `references/infrastructure.md`: new. Cluster stack and ground rules, workload
  dimensions, matched controls, effective-settings verification.
- `scripts/bench_concurrent.py`: new. Concurrent streams with mixed prompt sizes.

The upstream text at the pinned commit is the reference for every change above.