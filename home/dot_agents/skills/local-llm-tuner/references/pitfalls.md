# Pitfalls (each one cost real hours)

Found while tuning Qwen4-35B-A3B on an RX 6750 XT (12 GB, gfx1031) with Strata, Dec 2026.

- **The feature that was never on.** The launcher stripped `--mtp` because the config's model name did not match a
  known build, and a second setting (`drafting: off`) stripped it again. Weeks of "MTP does not help on AMD" were
  measured without MTP. Fix: read the engine's startup log after every change.
- **Fast because it is wrong.** A prompt-attention kernel written for 12 query heads per KV group ran on a model with
  8; it read past the end of a register array. Prompt reading looked faster, needle recall fell from 24/24 to 7/24.
  Always run recall + parity before believing a kernel speedup.
- **Silent fallbacks.** A capability check (`major == 6`) returned false on HIP, so the new path quietly never ran
  and the "neutral" result meant nothing. Log when a path is taken.
- **Noise bigger than the gain.** A wallpaper engine (45 % CPU, restarting), a screen recorder, a browser: +-5-10 %
  run to run. Interleave A/B runs and tag runs with what was running.
- **Bundles.** Six "exact" env flags together were +3 %; bisecting showed three of them gave nothing and made the
  output non-deterministic. Bisect before you keep a bundle.
- **Tuning tables for someone else's GPU.** GEMM tables shipped for a sibling architecture (gfx1030) or for another
  model's shapes do not load or do not help. Tune for your exact arch, library version and model shapes.
- **Benchmarks that are too short.** 300 tokens with a reasoning model can end before the answer starts: empty answers
  are then normal, not a quality drop. Short-prompt speed also hides the long-conversation slowdown; measure both.
- **Killing your own shell.** `pkill -f name` / `kill $(pgrep -f name)` match the shell that runs them when `name` is
  in the command line. Kill by PID from a separate command. Same for wait loops on `pgrep -f`: wait on a file instead.
- **Sleep / suspend with the model in VRAM** froze the machine (AMD). Unload the model before suspend.
