# F1 post-run review (commits 7fcc6c7e..39873888)

Reviewer: follow-up review, high effort. Worktree `cleverly-tmle-beta-f1`, branch `agent/beta-f1`,
HEAD 39873888 = origin, PR #268 (MERGEABLE; lint/typecheck/docs/package green, tests pending at
review time). No repo edit, no commit. Scratch probe: `_f1post_replay.py` (plans dir).

## Verdict

The route taken for the red power cell is correct and policy-compliant. Do not resize or re-run
the cell in this PR. Two record fixes (Medium) and three Low items remain; none needs a
regeneration.

## 1. The red power cell (key question)

Facts (verified):

| item | value | source |
| --- | --- | --- |
| cell | `power/mix__alternative`, role `positive`, n = 4,000 (`NULL_N`), 800 replicates | properties module, design test pin `("power","alternative"): (4_000, 800)` |
| contrast | `ate_regimen[mix vs low]` = -0.048828125 | properties.csv |
| exact EIF SD | `EFFICIENCY_SD["mix"]` = 1.50531, declared in 83679baa (before any run) | `git log -S` |
| exact power at n = 4,000 | **0.5365** (two-sided 5% Wald) | computed from the pre-run constant |
| measured | 0.5575, 99% 0.5114 to 0.6029; contains 0.5365 | properties.csv |
| n for exact power 0.80 / 0.90 / 0.95 | 7,460 / 9,987 / 12,351 | same formula |
| sibling it copied | `canonical-categorical-ltmle` `power/dynamic__alternative`: contrast 0.125 at n = 4,000, rejection 0.974 | its properties.csv |

Did a pre-run design test compute this power? **No.** 83679baa and 7fcc6c7e pin only the
budget `(4_000, 800)`; the only power computation in `test_stochastic_categorical_ltmle_design.py`
is the band control power. The repo has the pattern
(`test_simultaneous_cell_design.py::test_the_composite_power_cell_has_its_planned_power`), and
F1 did not use it.

Was the plan's declared power claim wrong? **There was no numeric claim.** F1-plan.md 3.5
says `power | mix__alternative | as categorical` and tells the implementer to copy the
categorical budgets. The defect is the copy: the categorical n = 4,000 was sized for a 0.125
contrast; F1 applied it to a contrast 2.56 times smaller. Plan review and implementation review
did not catch it. Nothing in git history ever asserted the cell's power. So the cell was
mis-sized before the run, and the mis-sizing was computable from constants committed before the
run.

Which policy governs:

- "Fix study-moving defects, don't defer" targets defects in code, a generator law or a nuisance
  construction found by review, whose fix moves results. No code or law is defective here. The
  estimator behaves exactly as theory predicts (measured 0.5575 vs exact 0.5365; type-I 0.0425;
  calibration and root-n cells pass; the n = 8,000 rung rejects 0.836 vs exact 0.827).
- The only "fix" is to change the positive cell's declared size after its verdict. The
  red-cell rule closes that route by name ("re-declaring the cell's law, learner, size or seed";
  "a positive cell's own verdict statistic may never select a constant").
- The declared pre-run route (study docstring at 83679baa/7fcc6c7e) covers it: a red property
  cell that reads as a finite-sample limit is re-registered under `reporting` with an owner,
  before any re-run. That is what happened.

Recommendation: keep the current route. The red cell, the reporting policy and the owner row
are the correct record. A resized power cell belongs to a future re-declaration, as the owner's
closing condition already says. That matches the X8 and F28 precedents.

One alternative, for the user only: `docs/development/method-benchmarking.md:160` frames a power
cell as the type-I cell's "nonzero-effect power control". Under that framing, 69de6f8 is the
precedent: a control's discrimination quantity was redesigned from the exact law after a weak
reading, with a design test, before a re-run. The registry records this cell as `positive`,
though, and the memory rule is explicit for positive cells. So I do not recommend it without the
user's own decision. If the user takes it, then: keep the red cell published; add a new cell
whose n comes from the exact power (for example n >= 12,351 for 0.95) and pin it in a design test
before the run. The full study ran in about 26 minutes (`_f1_study2.log`), so the cost is small.

### Medium M1: the record says "by design", which reads as intent

"red by design" / "underpowered by design" appears in the evidence.md row, the validation-grid
row, the page Limits row, the roadmap owner reading, and commits 60163041/c83fd26c. The cell
was not designed to be underpowered. It was mis-sized when the categorical budget was copied.
Reword to "underpowered at its declared size". State the cause: n = 4,000 was copied from the
categorical study, where the contrast is 0.125, and the exact power here is 0.5365. Add a
post-run reading test that pins the exact power from `EFFICIENCY_SD["mix"]` and `NULL_N`
(0.5365) and checks that the committed rejection interval contains it. This changes no declared
constant and follows the `test_band_shortfall_reading.py` precedent. Optionally, have the
design-test template require an exact-power check for every positive power cell. A sibling scan
of all committed `power` rows finds no other underpowered cell: the lowest passing is
weighted_ltmle at a 0.857 lower bound.

### Low L1: "the type_i_error cell of the same law"

The roadmap owner row and the page Limits row say this. The null cell runs the `policy_null`
variant, where no arm moves the outcome, so it is not the same law. Write "of the same design"
or "on the null variant of the law".

## 2. Pairing-size claim (Medium M2)

The study page says "These pairs and the two contrasts therefore differ by up to about
9e-3 per sample". The validation grid says "the low and contrast rows [pair] to about 9e-3 per
sample", and longitudinal-tmle.md:339-340 and the page Limits row say the same. Measured from
the committed replicates.csv.gz (round_trip):

| estimand | mean abs diff | 99th pct | max |
| --- | --- | --- | --- |
| `ey_regimen[low]`, `ate[mix vs low]` | 8.5e-3 | 3.1e-2 | 4.0e-2 |
| `ate[taper vs low]` | 9.0e-3 | 3.2e-2 | 4.2e-2 |
| `ey_regimen[taper]` | 2.3e-3 | 9.2e-3 | 1.7e-2 |
| `ey_regimen[mix]` | 5.2e-11 | 4.4e-10 | 6.3e-10 |

"About 9e-3" is the mean absolute difference. "Up to" understates the largest difference by
about 4.5 times. Taper is listed with the other rows, but its scale is about 4 times smaller.
"Pairs to 4.9e-11" is the mean signed paired difference. Per sample the pair reaches 6.3e-10,
which is still far below the 1e-6 gate. Fix: "mean absolute difference about 9e-3, largest
0.04 (taper 2.3e-3, largest 0.017)" and "mean paired difference 4.9e-11, largest 6.3e-10". The
paired verdicts are unaffected (largest share 0.169). The study docstring's "about 9e-3 ... in
the smoke run" does not match the progress log's smoke numbers (0.025 / 0.012). It is a Python
module, so the edit needs no provenance row (brief clarification).

## 3. Other checks

| check | result |
| --- | --- |
| git order | origin reflog: da2dbf92 pushed 00:26:02 -> run 1 (gated, exit 1, `_f1_study.log` 01:01) -> 60163041 committed 01:03:07, pushed 01:03:08 -> run 2 01:03-01:29 -> c83fd26c 01:31. Re-registration precedes the repeat. Only `canonical_stochastic_categorical_ltmle.py` differs between the two manifests' module hashes (docstring + policy); properties module identical, so no budget/margin/law moved |
| repeat identity | `_f1_run1/` (run 1, commit da2dbf92, policy gated) vs committed: all six artifacts byte-identical |
| LF / manifest | all text artifacts i/lf w/lf, 0 CRLF; six artifact sha256, 24 module hashes and 5 reference hashes match HEAD blobs; policy `reporting`, commit 60163041 |
| worktree_clean | `false` in both runs (Low L2): plain in-place `regenerate` writes artifacts before `git status` (declared_run.py docstring). Same as the X25/X27 siblings. The reflog confirms the commit was clean and pushed. Optional: future studies use `tests.canonical.declared_run` |
| identity probe | re-ran `_f1_ab.py compare` at 39873888 (F1 venv, cleverly from the worktree): 16/16 EQUAL, FAILURES 0. Also replayed primary replicates 0, 1, 777, 1999 at HEAD: bit-exact against the committed rows. The merged main (#267: results.py `_reported_curve`, influence.py p-value refactor) does not move the study |
| PR #267 merge | one conflict (`docs/technical-reference/index.md`), resolved correctly: main's MSM row (with its comma fix) plus F1's longitudinal row with the known-policy link. Nit: that row now lists "... categorical studies, a reporting known-policy study;" with no "and" (Low L3) |
| roadmap | F1 grid row and section gone; no `f1-stochastic` or F1 anchor left. X12(b) (`docs/roadmap.md:297-305`) and X19 (`:485-489`) name `_node_numerator(plan, data, time)`, `outcome_design(data, plan, time, arm)`, `_carried(policy, by_arm)`, `Plan.masks(data)`, and these match the source signatures. `Mechanism.treatment_observed` holds the out-of-fold (n, K) probability matrix, one per node, so "the (n, K) matrix" is accurate per node. The owner row and the "standing record" sentence follow the composite-high-arm precedent |
| post-run grid/margin fixes (4fdd375d, plus claims.py in 60163041) | the grid row takes the registered name; `margin:policy_displacement` maps to `POLICY_DISPLACEMENT` (0.1), which is unchanged since before run 1. Display and gate wiring only |
| Linux exact pins | F1-added tests hold no literal bit-exact pins (no `.hex()`, no literal `==`). `array_equal` compares same-platform runtime pairs. abs=1e-15 pins compare runtime against runtime (`NULL_TRUTH` vs 0 is about 5.6e-17, so a few ULP of headroom is fine). The CI tests jobs were still pending at review |
| evidence page numbers | the generated tables and the measured-values table match properties.csv/summary: 10/10, 5/5, 29/30, worst std bias 0.0603, lowest coverage 0.9355, share 0.1691, tree coverage 0.9404/0.4041, projection 0.3343/0.3563, power 0.5575 (0.5114 to 0.6029), coverage 0.9475, SE 0.0237. Exceptions: M2 above. The Díaz et al. (2023) journal-page citations (849, 850, 853) predate this range and were not re-verified against the published PDF |
| targeted tests | design, provenance and red-cell-ledger tests: 125 passed. `test_method_evidence.py -k "stochastic or grid or margin or red or ledger"`: 1,129 passed, 77 skipped. Single process, because another heavy process was running. CI tests jobs were still pending when the review ended |
