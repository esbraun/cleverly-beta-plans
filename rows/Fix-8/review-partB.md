# Fix-8 Part B review: `outcome_by_arm=True` (implementation and pre-queue design)

Reviewed 2026-11-13. Code: cleverly-tmle `fix8-part-b` at `598c184` (base `776e367`), read
from a snapshot at `/tmp/claude-0/fix8-B-review/src` and run with the main venv and
`PYTHONPATH=<snapshot>/src`. Inputs: plan rev 2.1 sections 2.2, 3.3, 4 (row B), 5.0, 5.3 and 6;
the last Part B entry of `progress.md`; `guide/studies.md` and `guide/science.md`.

## Verdicts

- **(A) Implementation: pass, with one minor documentation fix (m2).**
  - The witness is exact, has a nonzero term, and its mutation controls fail: both of my own
    mutations fail it.
  - Support-key handling and the reversal on the effect-modification axis are right and are
    tested with and without the preflight conditions.
  - Compatibility and docstring rules: no finding.
- **(B) Study design: queue.** Nothing blocks.
  - Every gated cell passes with probability at least 0.99999 at its pilot reading, and the
    control fails with power 1.0. The family-wise chance of a false red is about 3e-5.
  - The red-cell reading is applied by code: `gating_findings` covers the 14 gated cells,
    which fixes the Part A and Part D S1 gap up front.
  - One minor finding, m1, needs no change to the declaration. On these laws the study cannot
    tell a per-arm fit from a pooled one. The fast-tier witness carries the option's evidence,
    and the page should say so.

## Gated cells

Probabilities come from `repeated_sizing` at the declared R.

| cell | role | n | R | rule | pass probability (perfect / pilot) | control power |
| --- | --- | --- | --- | --- | --- | --- |
| `interval_calibration/in_sample_binary__correctly_specified` | positive | 2,000 | 6,400 | SE-ratio 99% CI in [0.93, 1.07] and coverage CP CI in [0.92, 0.98] | 1.0000 / 1.0000 (SE ratio 1.006) | - |
| `interval_calibration/stacked_binary__correctly_specified` | positive | 2,000 | 6,400 | same | 1.0000 / 0.99999 (1.009); **the smallest margin** | - |
| `interval_calibration/in_sample_continuous__correctly_specified` | positive | 2,000 | 6,400 | same | 1.0000 / 0.99999 (0.990) | - |
| `interval_calibration/stacked_bounded__correctly_specified` | positive | 2,000 | 6,400 | same | 1.0000 / 0.99999 (0.991) | - |
| 8 derived controls (shrunken SE, noise) | control | 2,000 | 6,400 | SE CI below 0.93 | - | 1.0 |
| `double_robustness/treatment_correct` | positive | 2,000 | 1,600 | bias equivalent, SE in (0.1, 10) | 1.0000 at the limit 0 / 1.0000 at the pilot's 0.026 SD | - |
| `double_robustness/both_wrong` | control | 2,000 | 1,600 | bias beyond 0.25 | - | 1.0 (exact 3.434 SD; pilot 3.34) |
| primary truth rows | gated by the registry | 2,000 | 2,800 | coverage floor and bias | about 1.0 | - |

At the pilot readings the product of the four K cells is 0.913 at R = 2,800, 0.961 at 3,200,
0.9928 at 4,000 and 0.99997 at 6,400. Under perfect calibration it is 0.969 at 2,800, which
matches the plan's floor. The family-wise false-red chance is about 3e-5.

## Independent recomputations (B)

Script `/tmp/claude-0/fix8-B-review/work/indepB.py`. It uses its own 60-node Gauss-Hermite
grid, scipy `quad` for the truths and an analytic stacked Jacobian for the DR positive. It
calls no study code.

| quantity | declared | independent |
| --- | --- | --- |
| truth ATE, `LB` (and `LB-b`) | 0.0683914 | 0.06839136 |
| truth ATE, `LB-c` | 0.3 | 0.3 (closed form) |
| `both_wrong` limit with the declared mechanism +0.4 W2 | 3.4338 SD | 3.43382 SD |
| `both_wrong` limit with the plan's sign −0.4 W2 | 0.16 SD (pinned below 0.2) | 0.155 SD |
| DR positive: limit bias and exact SE ratio | 0 and 1.0424 | 1e-16 and 1.04244, with E[U(theta0)] = 0 |
| exact SD gain of the per-arm fit over the pooled fit (study code) | "about 0.2%" | **0.19% binary, 2.36% bounded** (m2) |

**Positivity.** The mechanism's logit has SD 0.57, the same as the plan's, and the bounds
(0.01, 0.99) carry negligible mass. No finding.

## Decisions judged

- **Mechanism sign flipped to expit(0.4 W1 + 0.4 W2): accept.**
  - Confirmed: under the plan's sign the two arms' confounding cancels, so the control limit is
    0.155 SD, below the 0.45 floor. The plan's "≥ 0.45 SD by construction" is false.
  - The new sign gives 3.43 SD with the same overlap.
  - This is a design-bug fix made before any run, not gaming. The declaration records it in
    the `regenerate.py` docstring. Please also add a line to the plan or progress as a
    deviation from plan 5.3.
- **Bounded stacked cell on a third law, `LB-b`: accept.**
  - `LB-c` has unbounded noise, so it has no support to declare, and the `T02` key needs a
    declared support.
  - `LB-b` (Beta(24m, 24(1 − m)), per-arm fractional logit, `q_bounds=(0, 1)`) has `LB`'s means
    and therefore `LB`'s truth.
  - The fractional-logit learner is correct for the mean, which is all that targeting needs.
- **Study-local Newton learners: accept.** sklearn's `LogisticRegression` applies an L2
  penalty (C = 1) by default. The study's "correct GLM" claim needs the unpenalized MLE, and
  Newton also gives exact, deterministic limits. The `T53` rows put no restriction on learners,
  just as `T01` does.
- **Pooled comparison at R = 6,400 on K's draws: accept.**
  - It is reported only, with role `diagnostic` and exact limits.
  - It about doubles the fits, but the budget stays near 0.5 CPU-h.
  - See m1 for how little it can show.
- **Asymmetric witness law: accept.** On the symmetric law the pooled fit's two arm errors
  cancel and the witness would read 0. That is the same cancellation as the sign issue above.
- **Calibration R raised from 2,800 to 6,400 by the pooled predictive rule: accept. Shared
  draws do not drive it.** I reran the rule at several correlations between the two binary
  cells:
  - The result is 6,000 at a correlation of 0, 0.5 or 0.9, and 6,400 at 0.99 or above
    (declared 0.9988).
  - The driver is the heterogeneity bound, tau = 0.015, which comes from the spread between the
    binary readings (1.006, 1.009) and the continuous and bounded ones (0.990, 0.991).
  - The two shared-draw binary cells are one reading but enter the product as two cells. That
    is mildly conservative and costs one step (+400).
  - It does not matter: K's 51,200 extra fits cost about 0.1 CPU-h. Unlike Part A, the
    over-conservatism here is one budget step, not a large factor.
- **`T53` rows, hooks and both condition deletions deferred to registration: accept** (Part A
  and D precedent).
  - The key-only tests show that deleting a condition changes no label until `T53` exists.
  - The source mutation that makes the key record `outcome_by_arm=False` fails the 4 support
    tests.
- **Reversal on the effect-modification axis (`T49`/`T50`): accept.**
  - On this axis the measured fit is the per-arm one, and a pooled projection matches no row.
  - The witness tests this with and without the preflight conditions, so deleting the
    `_option_support.py:92-106` condition at registration cannot relabel a pooled projection.
  - The new sentence in `conditional-effects.md` is accurate.

## Findings

### Blockers

None.

### Should-fix (major)

None.

### Minor

**m1. No study cell can tell whether the option was honoured.** The K and DR cells would read
the same if `outcome_by_arm=True` were silently ignored:
- With the correct mechanism, the pooled fit is unbiased in the exact limit, and its SE ratio is
  1.0001 (binary) and 1.0010 (bounded). The pilot correlation of the by-arm and pooled
  estimates is about 0.999.
- The DR pair uses intercept-only outcome fits. In pooled form they give the same consistent
  positive and the same difference-in-means control.

I checked whether an outcome-correct branch (per-arm GLM with an intercept-only mechanism,
pooled fit as the contrast) could expose it:
- On `LB` the pooled limit is only 0.018 SD.
- On four alternative mechanism and outcome-index laws it is 0.00 to 0.11 SD.

A main-terms logistic fit stays nearly ATE-unbiased on these smooth laws, so there is no cheap
gated contrast, and I do not ask for one.

What ties the study's fits to the per-arm path:
- the exact witness;
- the spy test `test_each_arm_learner_reads_the_arm_s_rows_and_the_covariates`, which checks
  the study's own `law.fit`;
- the source mutations: mine and the implementer's each fail the witness.

**Smallest fix:**
- On the evidence page and the `T53` limit text, say the study measures the calibration and
  double robustness of the per-arm fit.
- Say that the option's effect on the estimate is evidenced by the fast-tier exact witness.
- Say that on the study laws the pooled fit is just as calibrated, so the reported pooled rows
  are not evidence that the option helps.

**Declaration unchanged.**

**m2. The efficiency number on the page covers only one law.** `point-treatment-tmle.md` says
"On this law the per-arm fit gains about 0.2% of SD in efficiency", right after quoting the
binary and bounded SE ratios. The exact gains, computed with the study's own
`stacked_variance`, are 0.19% (binary) and 2.36% (bounded), and the pilot agrees (0.2% and
2.1%). **Fix:** "about 0.2% of SD on the binary law and 2.4% on the bounded law". Docs only.
**Declaration unchanged.**

### Nits

**n1. The DR positive's pilot SE ratio is 1.007 against an exact 1.0424.** That is 2.2 MC SE,
which I confirmed independently. The cell is gated only on bias and the (0.1, 10) screen, so
nothing turns on it. Do not narrate the conservative SE ratio from the 1,600-draw run as a
finding without 3,000 draws (`guide/studies.md`, "Coverage readings").

## Checks with no finding

**(A) Witness.**
- Exact finite law: 128 rows, P_n = P0, per-arm logistic correct, pooled main-terms wrong,
  intercept-only mechanism.
- The per-arm fit returns EY1, EY0 and the ATE at 1e-10.
- The pooled fit's error equals `targeted_limit` at 1e-10 and exceeds 1e-3.
- The correct mechanism rescues both fits.
- My mutation M1 makes each arm fit on all eligible rows (`eligible = {arm: mask}` in
  `_fit_outcome_by_arm`). It fails 3 tests, including the per-arm truth and the spy.
- My mutation M2 makes each arm fit on the other arm's rows (`treatment != arm`). It fails 3
  tests.
- The shipped mutations (option ignored in `fit_nuisances`, swapped `_gather_by_arm`) fail as
  the report says.
- Baseline run: design and witness tests, 70 passed in 22 s.

**(A) Docs.**
- The remainder-and-product paragraph matches plan 2.2.
- The `evidence.md` row and the roadmap say "declared, not yet run".

**(A) Compatibility and docstrings.** No migration code. numpydoc fields are documented under
`Parameters`.

**(B) Laws and truths.**
- Truths: 80- and 120-node grids agree at 1e-12, and my `quad` agrees.
- The per-arm GLM limits equal the law, and the pooled GLM is misspecified (design test).

**(B) Design test.**
- E[U(theta0)] < 1e-10 on the misspecified settings, so the stacked-variance offset defect of
  Part D does not recur here.
- The stacked variance of a correct fit equals the efficiency bound, and the noise arms use the
  exact bounds.

**(B) Pre-read.**
- K coverage is 0.9456 to 0.9525, every cell at least 0.937.
- The pilot draws 0 to 7,999 are recorded in the CSV (`first_draw`, `last_draw`), so the
  8,000-draw pilot is an extension, not a re-roll.

**(B) Seeds.** Each family has its own `seed_key`. Only the reported pooled cells share K's
draws, and no gated cell shares draws with another gated cell of the opposite role. The two
binary K cells share a law, and the rule accounts for their correlation.

**(B) Clause bindings.** All 7 are bound.

**(B) Budget.** About 0.5 CPU-h of fits (8 fits per K replication), about 1 CPU-h with the
harness, against the plan's 2.

## Runner commands

```bash
cd <cleverly-tmle checkout at the pushed commit>
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python tests/canonical/option_outcome_by_arm/regenerate.py --output /path/outside/repo/oba-run-1 --jobs 16
```

- The run guard needs a clean tree with HEAD equal to its upstream, so push first.
- Outputs: the artifacts, `manifest.json` and `run.log`, written to `--output` and then copied
  into `tests/canonical/option_outcome_by_arm/`. Commit all of them.
- Resume: rerun with a **new** empty `--output`. Checkpoints are reused and `run.log` records
  what was reused. `--fresh` discards them.
- Before a relaunch, move any untracked files out of the study directory and check that
  `git status -s` is empty.
- No comparator. About 1 CPU-h with the harness.
- Order: rebase onto Part A and Part D first, or run after they land. The one-line
  `UNCOMMITTED_MODULES` and `SYNTHETIC_MODULES` edits conflict trivially, and the run key hashes
  the tree, so run from the commit that will merge.
