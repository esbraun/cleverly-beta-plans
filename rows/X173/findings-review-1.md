# X173 findings review 1

Independent Opus-medium review (fresh subagent, 2026-12-09), read-only at cleverly-tmle `828bb2c7`
(no Python run: scale cells were timing on the machine). Saved by the row thread; remediation
notes follow each item.

1. **F1 severity and text (must-fix).** Keep major, not blocker: a registered exact-theory row
   exists (`_interpretation.py:2414-2459`), the gap needs a non-default `minimum_draws`, and a
   wrong pass also needs loosened bands; the printed numbers are right, only the L2 rung and
   verdict are wrong. Asked: class `label`; drop the `carries_verdict` bullet from F1 and coverage
   C5 (`carries_verdict` is None for every test but reassignment by contract,
   `_readings.py:362-364`); cite the guard `refute.py:2105-2111`, whose docstring says it refuses
   non-registered bands but only checks the type; note the `minimum_draws` docstring
   (`_readings.py:303-305`) matches the code and conflicts with TR 5203-5204 and the UG; add that
   the small-R bias interval `1.96 s / sqrt(R)` (`_readings.py:434`) is a z approximation while TR
   5218 says "exact".
2. **F1 plan stub (must-fix).** The se_ratio default is (0.85, 1.15), not (0.8, 1.25)
   (`_readings.py:310-313`). "No looser than the defaults" fails both ways: stricter bands at 400
   draws give certain fails (bias 0.05 against a half-width about 0.098). Asked: option A, fix the
   verdict threshold at `DEFAULT_BAND_REPLICATES` whatever `minimum_draws` says (field may only
   raise it, or is removed), keep user bands and say the 1-in-15 rate holds only for the
   defaults; option B, refuse non-default bands (changes UG 215-216). Add a stricter-band witness.
3. **Bounded `simulated_outcome` alarm 0.615 (must-fix).** Mechanism: the default
   `BoundedAdjustmentOutcome` mean is `lo + (hi-lo) expit(f(W) + c(a))`
   (`outcome_processes.py:641ff`) while p01 E's learner is linear; the held design keeps A and W,
   so misspecification gives a conditional offset of the order of the draw SD that does not
   shrink with n. Asked: control with `adjustment_scale=0.0`, same linear learner, about 50 runs,
   expect about 0.067 (else reopen as a code defect); then file a minor docs finding (UG 211, TR
   5221-5223 should say the held design checks the outcome model against the generated law).
4. **Binary `dummy_outcome` alarm 0.110 (note).** Correctly an alarm; name the declared study's
   route and owner, with per-reading fail rates at n = 1,000 and 4,000.
5. **New: reassignment needs exactly R = 400 (must-fix).** Registry rows carry
   `replicates=frozenset({400})` (`_interpretation.py:2394`), matched by membership (:2775);
   `_reassignment_test.py:371` passes `n_replicates` to `_resolve`. R = 800 matches no row while
   TR 4101-4102 and P18 promise R >= 400. Minor, docs (or make the scope a range).
6. **C6 evidence file missing (must-fix).** `rows/X143/audit-evidence-X173.md` must exist.
7. **P8/C4 licensing not shown (must-fix).** p05 runs at 10 draws, so "runs at L1" cannot show
   L2 licensing (UG 440 promises L2 at 400 for CTMLE, DRTMLE, AdaptiveIPTW, ratios, multi-arm).
   Use `minimum_draws=10` (or the evidence text, `refute.py:4777-4788`) as a cheap licensing
   oracle; refusals not exercised: SNMM, continuous-time, CLTMLE.
8. **Reassignment level (should-fix).** Cite `tests/unit/test_learner_assessment_reassignment_run.py`
   or run a smoke.
9. **Verdict-less items (should-fix).** C2 path agreement; C4 warnings; C7 global state and
   sibling arguments.
10. **F2 (should-fix).** Keep minor, class `api`; add: `coverage="ab"` crashes with TypeError at
    `_readings.py:480` after all refits; `bias=inf` gives an L2 pass with no F1 involved;
    `minimum_draws=10.5` is `int()`-truncated in reassignment (`_reassignment_test.py:361`) but
    compared as a float at `refute.py:4745`.
11. **F3 (should-fix).** Class docs. Shared templates: checkpoint wording with X174
    (`_refute_checkpoint.py:614-616, 646-650`), refusal wording with X179
    (`_learner_refusals.py:121`). Add: `refute.py:4777-4793` says "its simulation study" for
    exact-theory rows with no study; TR 5218 "exact".
12. **Truth checks (note).** Name repo truth tests per target kind; `covariate_part_vanishes`
    (`_point_generated.py:583-640`) needs a nonzero witness.
13. p01, p02, p03, p04, p06 are sound.

Verdict: not ready to hand off until items 1-3, 5-7 are done.

## Remediation

See the log in [progress.md](progress.md); each item's disposition is recorded in coverage.md
and the findings files.
