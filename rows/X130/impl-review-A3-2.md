# X130 A3 implementation review 2: the remediation

Reviewed: `claude/project-thread-vt4nh2-a3` in `/home/user/tmle-a3`, commits b1588fa8b (F1, F5, F7,
F16, F17), 8c30884df (F4, F5, F6, F13 to F15, deviation 4), 9c91136a7 (F2, F3, F8 to F12, F19)
and 062ce8311 (docs, F7, F18), against `impl-review-A3-1.md`. The binding decision still holds:
every outcome type reports a confident fail or nothing, never a pass.

**Verdict: ready to run.** No finding blocks the run. R1 should be fixed before the result is
registered, but it does not change what the run measures. R2 to R5 are small.

## Checks run

- Targeted tests: `tests/unit/test_reassignment.py`, `tests/unit/test_reassignment_pilot.py`,
  the study-design test and `tests/unit/test_check_summaries.py`: **168 passed**.
- Smoke: `python -m tests.studies.learner_assessment_reassignment smoke --draws 10` with
  `OMP_NUM_THREADS=1`. Result: **exit 0**, no error or traceback. All 16 arms ran (L1/L2 at n = 1000, 2000 and 4000, every pipeline, plus L1-1000-P-ins), and each printed `passed None`. That is expected: 10 draws lie outside the rows' `replicates={400}`, so no reading is licensed, and no arm printed `passed True`. The 10-draw readings point the right way: P-mis has large bias and low coverage (L1-1000: bias 3.54, coverage 0.1), P-ins has an SE ratio of 0.37, and the valid pipelines sit near zero bias with coverage of at least 0.9. The smoke printed a family-wise pass at the declared rate of 0.962.
- Caps and family-wise probability recomputed independently with scipy (numbers below).

## Status of review-1 findings

| finding | status | note |
| --- | --- | --- |
| F1 (blocking) shipped table, not registry rows | **fixed** | Six `VerdictEvidence` rows (3 rules x 2 families), rung L2, `exact=False`, each citing `reassignment-pilot` cells. `_reassignment_test.py` resolves every reading through `_resolve(REASSIGNMENT, RULES[name], fit, n_replicates)`; a fit outside the scope gets "no calibration covers this fit". The committed pilot in `tests/canonical/reassignment_pilot` is recomputed by `test_reassignment_pilot.py`. See R4 for the remaining gap. |
| F2 false alarm counted on the wrong quantity | fixed | `user_fail` counts any of the three readings wholly outside the band. SE ratio is excluded only where the entry's true SE ratio is outside the band. |
| F3 withheld/error samples silently dropped | fixed | Both count against the claim in every gate; c2 treats an error as not a fail, which is the conservative direction. |
| F4 withheld fail-only reading shown as "no pass/fail" | fixed | `no_verdict` key and the `fail_only_withheld` sentence. `assessment._refute_item` splits fail-only, withheld and descriptive tests. |
| F5 `fail_only` not carried to the summary | fixed | `_FAIL_ONLY_TESTS` / `_fail_only_kind`; `_reading_open` leaves fail-only tests out. See R3. |
| F6 U_n blind at b = 0 | fixed | `test_the_withheld_variance_reads_each_refits_own_nuisance` (`tests/unit/test_reassignment.py:1076`) uses a constant propensity, so b is far from 0, and an outcome shifted by 20 with a q lower bound of 10. It recomputes U_n by hand, asserts the remainder spread exceeds 1% of U_n, and checks two deliberate mutations (swapped arms, a lost lower bound) that each move U_n. |
| F7 docs overclaim the scope | fixed | The docs name the pilot scope, the first-order U_n and the new refusals. |
| F8 crash resume could double-count | fixed | `_repair`, a tolerant `_read`, fsync in `_append`; resume stops when provenance differs. |
| F9 caps not family-wise | fixed | Nine false-alarm gates at 0.95^(1/9) each; checked below. |
| F10 L1 n = 4000 had no backup witness | fixed | `L1-4000-P-ok4` (80 samples) added. |
| F11 P-qg too thin | fixed | 120 samples in each of four arms. |
| F12 the consequences of a failed gate were undeclared | fixed | `CONSEQUENCES`: a failed false-alarm gate withdraws that type's three rows. |
| F13 to F15 refusal order, empty `parameter_keys`, smaller arm under folds | fixed | Two-phase and case-control refusals now come before `is_weighted`; an empty `parameter_keys` has its own refusal; the smaller-arm-under-folds refusal was added. Each has a test. |
| F16, F17 the shipped table and VERDICT_DRAWS duplicated the registry | fixed | Removed. |
| F18 the module notes called U_n exact | fixed | The notes now say first order, with the ATT/ATC centring t + b - e*b_bar/p_bar. |
| F19 seed ranges overlapped the pilot | fixed | `PRIOR_SEED_RANGES` redraw. |

Review 1's deviation 4 was accepted as revised.

## Numbers checked

**Caps** (one-sided Clopper-Pearson upper bound at the per-gate level):

| samples | cap | CP upper bound |
| --- | --- | --- |
| 30 | 3 | 0.239 |
| 80 | 5 | 0.127 |
| 120 | 7 | 0.107 |

**Family-wise probability that all nine false-alarm gates pass**, at a true false-alarm rate of:

| rate | 1% | 2% | 3% | 5% |
| --- | --- | --- | --- | --- |
| P(all nine pass) | 0.999 | 0.962 | 0.752 | 0.096 |

At 2% the gaussian family alone passes with 0.978 and the binomial family with 0.983. These match
the declaration's docstring.

**Does a cap still catch a bad witness?** These are rejection probabilities for one gate:

| true rate | 80 samples | 120 samples |
| --- | --- | --- |
| 5% | 0.21 | 0.25 |
| 10% | 0.82 | 0.92 |
| 15% | 0.99 | 0.99 |

A witness at 10% or worse is caught with good power. At 5% it is mostly let through. The fail-only
claim tolerates that: the user's cost of a false fail at 5% is a wrong "confident fail" 1 time in
20, which the registered rate (printed beside the count) will state. Accept.

**Budget**: 125.2 CPU-h declared. The smoke measured 97.0 CPU-h from per-fit times (P-ok2/3/4 at about 1.3 to 2.4 s per fit, P-mis/P-qg below 0.07 s) plus 3.2 to 4.9 s overhead per sample. The declared 125.2 CPU-h is about 29% headroom over that, which is adequate.

## Is 2% a defensible design rate?

Yes. The pilot pooled about 0 user-visible fails in about 280 valid-pipeline samples (one-sided CP
upper bound about 1.3%), so a design rate of 2% is above what was observed, not hopeful. Two risks
remain, both covered:

- The L1 n = 4000 arms have no pilot data. The added P-ok4 backup and the per-arm gate cover this.
- P-ok2's product bias grows with n, so at n = 4000 its bias reading may leave the band for a real
  reason. P-ok4 is the backup if P-ok2's gate fails.

The caps were loosened after the pilot: 4 of 80 became 5 of 80. That change is documented, and the
pilot is a separate dataset from the gated run (`PRIOR_SEED_RANGES`), so this is not tuning on the
test data. Accept.

## The implementer's three choices

1. **Places counted from the interval, not from `carries`.** Accept. The run must measure the verdict
   over the scope it will register, and `carries` would read the pilot scope and hide samples
   outside it. The printed `passed` as shipped, beside each count, keeps both views visible.
2. **A failed false-alarm gate withdraws that type's rows outright.** Accept. It is conservative. A
   narrower response (drop the failing arm's n from the scope) would be enough when one arm fails,
   for example B5 at n = 1000 under binomial, but outright withdrawal can never overclaim, and the
   narrowing can be a later study.
3. **Binary P-ins recorded as not run; the SE-ratio power cell comes from the gaussian C-P-ins.**
   Accept. The theory text says so (`_REASSIGNMENT_THEORY`), and the binary SE-ratio rows cite
   `C-P-ins`. This is a comparator gap, not missing theory, so under the architecture invariants it
   does not block the rows.

## Remaining findings

**R1 (should-fix). The study does not declare the scope it will register.**
`tests/studies/learner_assessment_reassignment.py:36-39` says the run "measures the verdict over the
scope it will register, which is wider than the pilot rows'", but no per-family `CalibrationScope`
is declared, so a reader cannot check which arms license which scope. This matters for the binomial
family: binary detection exists only at n = 4000, so a binomial arm at n = 1000 (B5) can count
toward a false-alarm gate but lies outside any scope with a detection cell, and
`check_scope_containment` would refuse such a row (`_interpretation.py:2704`). *Fix:* declare a
`REGISTERED_SCOPE` per family next to `ENTRIES`, with the gaussian n_min at 1000 and the binomial
n_min at 4000. Add a design-test assertion that every size and power cell the study cites lies
inside it.

**R2 (should-fix, or a nit if the decision is deliberate). The pilot rows have no n_max.**
In `_interpretation.py:2106-2170`, `_reassignment_rows()` sets `n_min` but leaves `n_max=None`. The
rows therefore license gaussian fits above n = 1000 and binomial fits above n = 4000, sizes the
pilot never ran. U_n is first order, and P-ok2's product bias grows with n, so a larger n is exactly
where an unmeasured false-alarm rate could rise. *Fix:* set `n_max` to the largest piloted n per
family (1000 and 4000) until the registered study widens it, or state in the theory text why the
false-fail rate does not grow with n.

**R3 (nit). The summary can make a vacuous pass statement.**
In `_refute_summary.py:277-280`, when every test that is not fail-only passed, `_reading_open`
returns "Every test that gives a pass or fail passed." That is also what happens when there are
**no** such tests (a report holding only the reassignment test: `tests == []` makes `open_tests == 0`).
The sentence is then vacuously true, and it sits beside a fail-only test that never passes. *Fix:*
return a separate reading, or nothing, when `tests` is empty. Add a one-line test for a report that
holds only a fail-only test.

**R4 (nit). The pilot's agreement with the library is asserted, not tested numerically.**
`tests/studies/reassignment_pilot.py:19` says the library reproduces the pilot's implementation
("T1 to T8"). The pilot used its own code (`PILOT_COMMIT` d816db67), and
`test_reassignment_pilot.py` recomputes the gates from the committed rows and checks configurations,
but no test regenerates even one pilot sample with `cleverly` and compares the reading. *Fix:* one
fast test that refits one committed pilot seed per family and checks that the estimate and the
interval endpoints match the committed row within tolerance. The recompute test can already fail:
the bias-row mutation flips G2, so F1's "can it fail" requirement is met.

## What does not overclaim

- Every row is `exact=False`, rung L2, cites only cells that passed, and its scope lies inside those
  cells (tested). A failed size cell withdraws the row (tested).
- The rows license only a confident fail; the sentence says a reading inside or near the band
  "states nothing". `passed` is never True on any path (checked in `_reassignment_test.py` and in the
  summary).
- The scope pins TMLE, the ATE, 5 folds, influence-curve inference, two arms, 400 replicates,
  unweighted, pooled targeting. A real fit's configuration matches the claimed cells (tested).
