# Cluster infrastructure adaptation

The method in `SKILL.md` and `rules.md` applies unchanged. This file maps it to
the joryirving stack: Kubernetes, Flux, LLMKube, Strata, Gufo, and llama.cpp.

## Stack

- Engines: Strata, Gufo, and llama.cpp (`llama-server`), each served as an
  OpenAI-compatible endpoint.
- LLMKube runs the models and InferenceServices. Acquire models through the
  native downloader: define the Hugging Face source, revision, files, and
  credentials in the Model and InferenceService CRD fields. Do not copy GGUF
  files onto PVCs by hand.
- Flux reconciles everything from Git (the `joryirving/home-ops` repo).
  Persistent changes go through Git, never through `kubectl edit`.
- Production deployments live in the cluster. Tuning usually runs against a
  temporary or non-production deployment created for the experiment.

## Ground rules

1. Run the tuning agent and the benchmark driver on hardware other than the
   engine under test. The driver must not share CPU, GPU, or RAM with the
   measured process.
2. Live infrastructure is read-only by default. Creating, changing, or deleting
   cluster resources for an experiment needs task-scoped user authorization.
   Stay inside that scope.
3. Persistent configuration changes go through the GitOps repo and Flux
   reconciliation.
4. Continue through unsuccessful experiments within the authorization. A failed
   experiment is a result: record it, then move to the next candidate. One
   failed candidate does not stop the task.
5. Restore production before completing the task. Delete temporary deployments,
   revert configuration changes, and confirm the production state matches the
   starting state.
6. Use bounded delegation: a subagent gets one objective, a file scope, and a
   stopping condition. Do not fan out workers to fill capacity.
7. Do not use hosted inference for tuning prompts unless the user asks.
   Benchmark traffic belongs on the local engines.

## Evidence and scripts

- Store every raw benchmark output, server log, configuration snapshot, and
  result table in `joryirving/repo-bench`, and commit it so another person can
  rerun the work.
- Sanitize before committing or publishing, including to private repositories:
  strip credentials, authorization headers, sensitive environment variables,
  private prompts, and configuration snapshots from raw output, logs, and
  request dumps. Check server logs and request dumps for tokens and
  `Authorization:` headers before you push.
- Write the qualification scripts (the workload definition for each candidate)
  into repo-bench next to the evidence. The generic tools in `scripts/` are
  starting points; project-specific qualification scripts live in repo-bench.
- Put `AUDIT.md` and `verify.sh` (see `SKILL.md` section 8) in repo-bench with
  the evidence.

## Workload dimensions: risk-based checklist

Qualification should exercise what production exercises, scaled to the risk of
the change. Not every candidate needs every dimension. Map each lever to the
dimensions it can affect, test those, and record which dimensions you skipped
and why.

The dimensions:

1. Production context sizes — use the context lengths production actually runs,
   not only short prompts. `scripts/bench_long.py` sweeps sizes; set them from
   production values.
2. Concurrent streams — `scripts/bench_concurrent.py` measures N parallel
   requests in cold and warm rounds. Latency and throughput under concurrency
   differ from single-stream numbers.
3. Mixed prefill/decode — real traffic mixes long prompts with generation.
   Measure prompt-read speed and generation speed separately and together. A
   configuration can win one and lose the other.
4. Tool continuations — multi-turn conversations with tool calls and tool
   results appended. Cache behavior and KV-cache growth differ from single-shot
   prompts.
5. Cache reuse — repeat the same prefix (system prompt, conversation history)
   and measure the hit. Repeat an identical prompt and compare the server's
   prompt speed and cached-token counts across A/B arms. A configuration that
   breaks prefix caching loses on every real conversation.
6. Expert residency — for MoE models, watch which experts stay resident, the
   expert cache hit rate, and whether experts spill to host RAM. Spill changes
   the latency profile and can look like a quality problem.
7. Host and cgroup memory — check pod memory limits, actual usage, OOM kills,
   and host pressure. A configuration that fits in VRAM but exceeds the cgroup
   limit gets OOMKilled under load.

Suggested scaling:

- Low-risk reversible tweak (one flag, one cache size): a representative
  production context size and one concurrency run, plus any dimension the lever
  directly touches. A cache-size flag touches expert residency and host memory.
- Serving configuration change (batching, cache policy, memory split): add
  concurrent streams, mixed prefill/decode, cache reuse, and both memory
  dimensions.
- Kernel change, quantization swap, or engine upgrade: all dimensions, plus the
  gates in `SKILL.md` section 5.

## Qualification settings

- Use the model's recommended sampling settings for workload qualification. The
  numbers must reflect what production serves.
- Deterministic runs (temperature 0, fixed seed) are diagnostic tools: flag
  verification, regression detection, determinism checks. They are not universal
  quality gates. The bundled scripts are deterministic; write project-specific
  qualification scripts in repo-bench when the workload needs recommended
  sampling.
- Test proportionate to the risk of the change. The checklist above says what
  that means per risk level. Do not build an exhaustive matrix for a simple
  reversible adjustment.

## Model failures vs engine regressions

When a candidate looks worse on quality, run a matched control before blaming
the engine:

1. Same prompts, same sampling settings, same hardware: run them against the
   reference (baseline) engine build or a second engine.
2. If the reference shows the same behavior, it is model behavior, not a
   regression.
3. If only the candidate shows it, treat it as an engine regression and gate on
   it.
4. Record the control run with the evidence.

## Verify effective runtime settings

Do not trust launch arguments. After every change, verify what the engine
actually runs with:

1. The manifest Flux rendered for the target revision. Read the rendered
   resource in the cluster, or the repo state Flux applied.
2. The engine's startup log and its runtime config endpoint (for example,
   llama.cpp `/props`, or the engine's status endpoint).
3. A flag stripped by a wrapper or launcher shows the effective value differs
   from the requested value. Read the log, not the YAML. See `pitfalls.md`:
   the MTP flag never arrived, and weeks were spent measuring without it.
