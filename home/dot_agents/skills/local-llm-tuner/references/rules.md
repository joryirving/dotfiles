# Rules (honest tuning)

The user should be able to check every claim without trusting the agent that made it.

1. Recommended settings by default: the model card's sampling settings, chat template, context size, reasoning mode.
   Any deviation is written down with the reason. No silent changes.
2. Equal conditions for every comparison: same model file, same prompts, same seed, same hardware, same background
   load. If the machine was busy during one arm, rerun it.
3. Keep the raw data: exact commands, configs, full outputs, server logs.
4. Never edit or filter model answers before grading. Prefer automatic grading (tests that run, exact answers) to
   your own judgement.
5. A disappointing result ("the model is bad", "the engine is slow", 20 % below what others report) is presumed to be
   YOUR mistake until proven otherwise: template, quant, flags that did not arrive, RAM pressure, a background app.
6. Control run: rerun the reference setup in the same conditions before concluding anything.
7. Report what helps the local setup too (speed, privacy, no refusals); do not talk the user out of local models
   without a measurement.
8. Every report ends with what was NOT tested and why.
9. Write `AUDIT.md` (self-contained) and `verify.sh` (one-command rerun) so another person or another AI can audit
   the work.
