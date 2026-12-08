# Giving the result back

A fork stops receiving the engine's updates the day it is made, and prebuilt binaries from a stranger cannot be
audited. Send what you found to the engine instead.

1. Read the project's CONTRIBUTING file and pull request template before writing anything. Search open and closed
   issues and pull requests: someone may already be working on the same thing - comment there with your numbers
   instead of opening a duplicate.
2. One problem per pull request: a bug fix, a tuning table for one GPU, or one opt-in feature.
3. Branch from the current main. New paths are opt-in; the default path stays byte-identical.
4. The description leads with the problem and the measured result, then the approach, then validation split into
   passed / failed / not run (the backends and GPUs you could not test), then limits.
5. Benchmark-only results (your card, your numbers) usually go to the project's community benchmark docs or an issue,
   not into code.
6. Things that only matter to your machine (your wallpaper app, your launcher scripts) stay local.
