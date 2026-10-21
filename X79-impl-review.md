# X79 implementation and pre-run design review (Opus 5.5 medium, 2026-10-21)

Verdict: code, verdict logic and tests correct; no blocker. 611 unit tests pass; four deliberate
mutations (control rule flipped, clause side flipped, control reading three_repeats, control
fills reversed) each fail 1-5 tests. Drift probe: point cells and stability trial 0 differ from
committed rows by <= 1.7e-16; longitudinal stability trial 0 by <= 5.6e-17.

1. major: clause bindings: after the rerun, five clauses are unbound; `--write` needs every
   subject. Fix: search the two subjects, merge found rows by hand, run
   `pytest tests/canonical/property_differential.py -k "repeated-crossfit-tmle or longitudinal-repeated-crossfit"`.
   Provenance sentence corrected (b545a579).
2. major: point regenerate.py had no declared-run guard/log/copy. FIXED b545a579: now
   tests.canonical.declared_run.run.
3. minor: point drift reading not coded; the runner brief carries the comparison snippet.
4. minor: branch cannot pass CI before the rerun; one PR with code and artifacts.
5. minor: control power: log SE ~0.065 at 400 trials; detects a 15-20% downward bias with 50%
   power; catches the original defect (ratio ~0.65) surely; red chance at truth 0.5-1%.
6. minor: --check baseline is fb4461a8; no commit between inherit, part and regenerate.
7. minor: docstring grammar. FIXED b545a579.

Pre-run design review: passed (laws, controls, 400 trials, pass probabilities 0.99 per control,
>= 0.95 joint, every check has something to measure).
