# Fix-8 Part F review: `markov_order=` (implementation and pre-queue design)

Reviewed 2026-11-13. Code: cleverly-tmle `fix8-part-f` at `0ff3bf8` (base `776e367`), read
from a snapshot at `/tmp/claude-0/fix8-F-review/src` and run with the main venv and
`PYTHONPATH=<snapshot>/src`.

Inputs:
- plan rev 2.1, sections 2.6, 3.7, 4 (row F), 5.0, 5.7 and 6;
- `plan-review-2.md`, its "Rev 2.1 review" section (the Part F law change and minor 1);
- the last Part F entry of `progress.md`;
- `guide/studies.md`, `guide/science.md` and `guide/linear-remainder-audit.md`.

## Verdicts

**(A) Implementation: pass.**
- The witness is exact at 1e-8 on the quadrature law, its order-0 term is nonzero, and each of
  my two mutations fails it.
- The support key keeps a windowed fit experimental, and dropping `markov_order` from the key
  fails the support test.
- The docs carry the tangent-space sentence, the testability sentence and the record of the
  discarded law, which satisfies review minor 1.
- Compatibility and docstring rules: no finding.

**(B) Study design: fix one major, then queue.**
- The K cells, the necessity control, the sizes and the red-cell gate are sound. The red-cell
  gate is `gating_findings` over the 11 gated cells.
- **The `order_double_robustness` positive is nearly vacuous on `LF2` (M1).**
  - I computed its exact limit with no information in the mechanisms: intercept-only treatment
    and censoring learners.
  - The ATE then sits at −0.167 SD, inside the 0.25 margin. A defect that drops `A_{t-1}` from
    the mechanism window sits at +0.204 SD, also inside.
  - The cell therefore passes with probability about 0.7 when the mechanisms carry nothing. It
    cannot show that correct mechanisms do the rescue, and it cannot support the regenerate
    docstring's reading that a red cell points at the mechanism window.
- The fix changes the declaration.

## Gated cells

Probabilities come from `repeated_sizing` at the declared R.

| cell | role | n | R | rule | pass probability (perfect / pilot) | control power or sensitivity |
| --- | --- | --- | --- | --- | --- | --- |
| `interval_calibration/order1_ey__correctly_specified` (EY(always), order 1) | positive | 2,000 | 4,000 | SE-ratio 99% CI in [0.93, 1.07] and coverage CP CI in [0.92, 0.98] | 0.9993 / **0.9935** (SE ratio 0.986); **the smallest margin** | - |
| `interval_calibration/order1_ate__correctly_specified` | positive | 2,000 | 4,000 | same | 0.9993 / 0.9988 (0.992) | - |
| `interval_calibration/order2_ate__correctly_specified` | positive | 2,000 | 4,000 | same | 0.9993 / 0.9973 (0.989) | - |
| 6 derived controls (shrunken SE, noise) | control | 2,000 | 4,000 | SE CI below 0.93 | - | 1.0 |
| `order_necessity/ate` (`LF1`, order 0) | control | 2,000 | 1,600 | bias beyond 0.25 | - | 1.0 (exact 1.366 SD; pilot 1.325) |
| `order_double_robustness/ate` (`LF2`, order 0) | positive | 2,000 | 1,600 | bias equivalent at 0.25 | 1.0000 at the limit 0 / 1.0000 at the pilot's 0.047 SD | **would still pass with probability about 0.71 under intercept-only mechanisms (−0.167 SD) and about 0.23 under the dropped-`A_{t-1}` defect (0.204 SD)** (M1) |
| primary truth rows (`lf1_order1`, 2,800) | gated by the registry | 2,000 | 2,800 | coverage floor and bias | about 1.0 | - |

At the pilot readings the product of the three K cells is 0.9896. The cells are positively
correlated, so that product is a lower bound. The family-wise false-red chance is therefore at
most about 1.0%, and about 0.2% under perfect calibration. The ≥ 0.90 calibration rule holds.

## Independent checks (B)

| quantity | declared | independent |
| --- | --- | --- |
| EY(always) and ATE truths (`LF1` and `LF2` share the outcome side) | 0.268365, −0.16635 | 0.268365, −0.16635 (my own recursion, linear in W, evaluated at W = 0.5) |
| order-0 `LF1` ATE limit bias | 0.05803 (1.3664 SD) | 0.0575 ± 0.003, the mean of two package fits at n = 200,000 (0.05654, 0.05844), seeds 101 and 202 |
| order-0 `LF2` limit | 0 | −0.0010 and −0.0005 (n = 200,000) |
| order-1 `LF1` limit | 0 | −0.0015 and +0.0014 (n = 200,000) |
| bias denominator: curve SD of the limit fit, n = 2,000 | 0.04247 | pilot empirical SD 0.0428 |
| `LF2`, order 0, intercept-only treatment learner, exact limit | not computed | ATE −0.172 SD, EY(never) +0.249 SD |
| `LF2`, order 0, intercept-only treatment and censoring, exact limit | not computed | ATE −0.167 SD, EY(always) −0.101 SD, EY(never) +0.205 SD |
| `LF2`, order 0, mechanism window without `A_{t-1}` (the shipped mutation), exact limit | "fails the witness" | ATE +0.204 SD, EY(never) −0.275 SD |

The witness's own g-computation check finds the order-0 outcome window on `LF2` misses by
0.014 (EY) and 0.025 (ATE). That is 0.42 SD and 0.62 SD at the pilot SDs, so a pure plug-in
would fail. After targeting, though, almost any mechanism brings the bias inside the margin.

## Decisions judged

**K raised from 2,800 to 4,000 by the pooled rule: accept.**
- I reran the rule. With the declared correlations it gives 4,000 (heterogeneity bound 0.006).
  Treating the cells as independent gives 3,600 (bound 0).
- So the shared draws add one budget step. The near-perfect correlation of the order-1 and
  order-2 ATE estimates (0.998) turns their 0.003 difference in SE ratio into apparent
  heterogeneity.
- The extra 400 × 3 fits cost seconds, so it does not matter.
- R = 4,000 is also what lifts the EY cell to 0.9935 at its pilot ratio of 0.986. At 2,800 that
  cell passes with probability only 0.950, so the raise is useful.

**Exact limits from weighted fits on the quadrature law, with the limit fit's curve SD as the
bias denominator: accept.**
- The package fits agree at n = 200,000, and 20 and 30 quadrature nodes agree (design test).
- The denominator is the plug-in curve SD, not the stacked SD of the estimator. For the control
  it is within 1% of the pilot's empirical SD. It matters only for the control's power, which is
  1.0, and for the K and DR limits, which are 0.
- A sentence saying which SD it is would help a reader (nit n1).

**Study-local Newton logistic learner: accept.** sklearn's `tol=1e-4` leaves about 3e-6 of the
DR limit error. The law's mechanisms are logistic in the window and its outcome side is linear
probability, so `LinearRegression` is correct for the outcome and pseudo-outcome regressions.

**The order-0 `LF2` DR positive: what it tests.** Each sub-question asked:
- *Is order 0 wrong for the outcome window on `LF2`?* Yes. Y reads L3, the order-0 window at
  node 4 holds only L4, and the g-computation check misses by 0.025.
- *Are the order-0 mechanisms correct on `LF2`?* Yes. At order 0, `history_design` holds
  `A_{t-1}` (`first = window_start(t) − 1`), and the `LF2` treatment reads (W, L_t, A_{t-1}).
  Retention reads (W, L_t). Both are main-terms logistic, so both are correct. The exact limit
  is 0 and the large-n fits agree.
- *Is it rescued only by correct mechanisms?* **No.** On this law the rescue is nearly free. See
  M1.

**Discarded rev 2 law record: accept.**
- It appears in the regenerate docstring, the study configuration (`DISCARDED_TREATMENT`) and
  `longitudinal-tmle.md`. All three give the same reading: the order-1 and full-history fits
  both covered 0.919. That satisfies review minor 1 and follows its rule: a law change only when
  the option-free fit shows the same shortfall.
- The design test checks that the declared law's always-path share is more than twice the
  discarded law's.
- At registration, carry the record onto the method-evidence page.

**`G57` deferred to registration: accept.** There is no `_option_support` condition, so the key
alone keeps a windowed fit experimental. The support test pins this, and the key mutation fails
it.

## The three questions asked

**Is history beyond order 1 truly irrelevant on `LF1`, on both sides? Yes.**
- What each factor reads: L_t reads (W, L_{t-1}, A_{t-1}); A_t reads (W, L_t, L_{t-1},
  A_{t-1}); C_t reads (W, L_t); Y reads (W, L_4, L_3, A_4, A_3). Every one lies inside the
  order-1 window: L_{t-1}, L_t, A_{t-2} and A_{t-1} for the mechanisms, plus the rule arms in the
  window for the outcome.
- Under a static regimen each iterated regression is linear in (W, L_{t-1}, L_t). Q_4 reads
  (W, L3, L4), and Q_3 = E[Q_4 | ·] is linear in (W, L3) because E[L4 | L3, A3, W] is linear.
- The exact witness confirms it: order 1, order 2 and the full history return the truth at 1e-8
  on P_n = P_0, and the large-n fit agrees.
- So order 1 is a valid positive.

**Does the truncation change the fit, and is the study non-vacuous? Yes, through the control.**
- On `LF1`, order 1 drops L1 from node 3 and drops L1, L2 and A1 from node 4. The K cells cannot
  tell windowed from full history, because both are correct and both are calibrated: the pilot
  full-history readings are 0.944/0.982 (EY) and 0.947/0.985 (ATE).
- An option that was silently ignored would make `order_necessity/ate` read about 0, so the
  control would fail to fail and the run would turn red. The control is the cell that sees the
  window.
- My mutation F1 lengthens the window by one node. It is invisible to the order-1 check, which
  is still correct, but the order-0 checks catch it (5 failures).

**Is a non-H1 cell with an estimated index needed under the linear-remainder check? No.**
- Every windowed nuisance regresses an observed or generated variable on observed window
  columns. None conditions on a fitted index, so the audit's pattern is absent. That agrees with
  plan 2.8 and the audit row for LTMLE.
- The one-sided violation (`LF2`) leaves the ordinary product remainder with the mechanisms
  correct. With parametric mechanisms its interval may be conservative (variance only). `G57`
  claims an interval only under the restriction, and the `LF2` SE ratio (0.990) is reported.

## Findings

### Blockers

None.

### Should-fix (major)

**M1. `order_double_robustness/ate` cannot tell correct mechanisms from none on `LF2`.**

*Evidence:* the exact limits above, all computed with the study's own `exact_limit` and
quadrature law.
- Intercept-only treatment and censoring learners give ATE −0.167 SD.
- An intercept-only treatment learner alone gives ATE −0.172 SD.
- Dropping `A_{t-1}` from the mechanism window gives ATE +0.204 SD.

All three sit inside the 0.25 margin. At R = 1,600 the cell passes with probability about 0.71,
0.69 and 0.23 respectively. The order-0 outcome error on `LF2` is real (0.62 SD for the plug-in),
but any targeting removes most of it. So a pass does not show double robustness, and the
regenerate docstring's reading of a red cell ("a defect suspect in the window of the treatment
and censoring mechanisms") does not hold.

*Smallest fix, either option (each changes the declaration):*
- **(a)** Strengthen the outcome-side violation on `LF2`, keeping the treatment mechanism.
  - For example, raise Y's L3 coefficient and lower the L4 one, within the linear-probability
    range.
  - Then add a paired gated control on its own seed stream: `LF2`, order 0, intercept-only
    treatment and censoring learners, with an exact limit of at least 0.45 SD computed in the
    design test. Plan 5.0 then gives power ≥ 0.9999 at R = 1,600.
  - Recompute the truths. `LF1` can keep its outcome side if `LF2` gets its own outcome law.
- **(b)** Declare `order_double_robustness` as reported (role `diagnostic`). Drop it from
  `GATED` and from the red-cell reading, and say on the page that `LF2` measures consistency,
  not double robustness.

I recommend (a), because the plan names the DR property as a claim of 2.6.

### Minor

None.

### Nits

**n1. Name the SD in the exact-bias denominators.** The `EXACT_LIMITS` denominators are the
limit fit's plug-in curve SD, not the estimator's SD. Say so beside "1.37 SDs" on the page and
in the docstring. **Declaration unchanged.**

**n2. The page's reason for the discarded law is narrower than the diagnosis.** The page says
the first law "had weak support for the always-treated path". Plan rev 2.1 diagnosed a
heavy-tailed cumulative ratio, with a skewed studentized statistic and an SE correlated with the
error. Both descriptions are true; the plan's names the mechanism. Docs only.

## Checks with no finding

**(A) Witness.**
- Quadrature law: 20 Gauss-Legendre W nodes times every binary path, with probability weights,
  so P_n = P_0.
- Order 1, order 2 and the full history return EY(always), EY(never) and the ATE at 1e-8.
- Order 0 on `LF1` misses by more than 1e-3.
- Order 0 on `LF2` is exact, and g-computation on the same designs misses.
- My mutation F1 lengthens the window by one node (`time − k − 1`): 5 failures, through the
  order-0 checks and the design-column check.
- My mutation F2 drops the current L_t from the window covariates: 6 failures, including both
  order-1 and order-2 truths and the `LF2` rescue.
- The shipped mutations fail: the window one node short, and the mechanism arm window starting
  at t − k.
- Baseline run: design and witness tests, 51 passed in 31 s.

**(A) Docs.**
- The tangent-space paragraph is right: the nonparametric EIF is a gradient of every submodel,
  and the cumulative ratio lies outside the restricted tangent space, so the page claims
  validity and no efficiency.
- The page says the restriction is "testable, not tested".
- The `evidence.md` and roadmap edits say the study has not run.

**(A) Compatibility and docstrings.** No migration code; numpydoc form.

**(B) Positivity.**
- `g_bounds=(1e-8, 1)` is effectively unbounded.
- Treatment probabilities lie in [0.18, 0.92] per node under persistence 2.0, and retention
  ≥ 0.92, so the cumulative ratio stays moderate on both static paths.
- The pilot coverage of the full-history fit (0.944) shows no weight problem left.

**(B) Pre-read.**
- 8,000 draws (0 to 7,999 of one stream, recorded in the CSV).
- K coverage 0.9454 to 0.9485, SE ratios 0.986 to 0.992.
- Every cell is above 0.937.

**(B) Seeds.**
- The three K cells and the full-history report share one stream.
- The control and the DR positive have their own streams.
- `PILOT_SEED` is distinct from the study seeds.

**(B) Clause bindings.** All 6 are bound.

**(B) Budget.** About 0.3 CPU-h of fits, against the plan's 1.5.

## Runner commands

After M1 is fixed and the branch is pushed with a clean tree and HEAD equal to its upstream:

```bash
cd <cleverly-tmle checkout at the pushed fix commit>
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python tests/canonical/option_markov_order/regenerate.py --output /path/outside/repo/omo-run-1 --jobs 16
```

- Outputs: the artifacts, `manifest.json` and `run.log`, written to `--output` and then copied
  into `tests/canonical/option_markov_order/`. Commit all of them.
- Resume: rerun with a **new** empty `--output`. Checkpoints are reused and `run.log` records
  what was reused. `--fresh` discards them.
- Before a relaunch, move untracked files out of the study directory and check that
  `git status -s` is empty.
- No comparator. Under an hour with the harness.
- Order: rebase onto Parts A, B and D first, or run after they land. The one-line
  `UNCOMMITTED_MODULES` and `SYNTHETIC_MODULES` edits conflict.

## Re-review of b252cb8 (2026-11-13)

I re-read the fix commit `b252cb8` from a fresh snapshot at `/tmp/claude-0/fix8-F2-review/src`.
The design and witness tests pass (60 in 34 s).

**Verdict: M1 is resolved. Queue.**

### What changed

`LF2` now has its own outcome, Y ~ Bernoulli(0.05 + 0.04 W + 0.9 L3), inside the
linear-probability range (at most 0.99).

- **Truths.** I recomputed them by hand from the L_t recursion at W = 0.5: EY(never) = 0.4453,
  EY(always) = 0.3283, ATE = −0.117. They match the code.
- **The DR pair now reads EY(never).**
  - Positive: correct mechanisms, exact limit 0, pilot 0.008 SD, coverage 0.96.
  - Gated control `ey_never_blind_mechanisms`: intercept-only treatment and censoring, on its
    own stream `lf2_order0_blind`. Exact limit 0.537 plug-in SDs. The pilot reads a bias of
    0.0282, which is 1.23 empirical SDs.
- **Mutation sensitivity.** The shipped mutation (a mechanism window without A_{t-1}) moves the
  positive's limit to −0.73 plug-in SDs.
- **Why EY(never).** With the ATE as the target, the blind control would reach only 0.42
  plug-in SDs, under the 0.45 floor. The pilot ATE reading is 1.64 empirical SDs, so the ATE
  would also have worked in empirical units.
- **Unchanged.** `LF1`, the K cells and the necessity control are untouched, and the gated
  cells now number 12.

The positive can now show that the mechanisms do the rescue. The control's power is 1.0 in
either unit: 0.537 plug-in SDs or 1.23 empirical SDs, at R = 1,600.

### The implementer's remark on units

The remark is **correct**. My M1 limits (−0.167, −0.172 and +0.204 SD) and the pass
probabilities derived from them (about 0.71, 0.69 and 0.23) used the plug-in curve SD of each
limit fit. The verdict reads the empirical SD.

For blind-mechanism fits the plug-in SE is far larger than the spread: the new pilot's SE ratios
are 2.3 (EY(never)), 3.9 (ATE) and 4.4 (EY(always)). On the old law, therefore, the
blind-mechanism ATE was probably around 0.5 to 0.65 empirical SDs, outside the 0.25 margin. The
old cell would then have failed under blind mechanisms more often than I stated. I did not
measure the old law's empirical SDs, so this is an estimate.

The correction weakens M1's evidence. It does not reverse M1's point: the old design had no
paired control, so nothing gated established the rescue. The fix supplies one.

The fix also has the plug-in limits of the controls and of the mutation pinned in the design
test, and its floor check runs in plug-in units. Both choices are conservative here, because
the plug-in SD exceeds the empirical one for these fits.

### Nits

- **n3.** The page says the blind fit "misses by 0.54 SDs". Write "0.54 plug-in SDs (about 1.2
  sampling SDs)", so a reader does not take it for the sampling miss. The page defines its SD
  as the plug-in one two sentences earlier, but the blind fit's plug-in is 2.3 times its
  spread. Docs only.
- **n1 and n2 of the first review** are done: the page now names the plug-in SD, and the
  discarded law's reason is the heavy-tailed ratio.

The runner command is unchanged.
