# X165-F10 fix plan: a learner-free effective-count floor on the SNMM's identifying cells

Rev 6, 2026-12-10: after the pilot gate ([review](pilot-gate-review.md)) the floor family is
gated on the 1- and 10-fold arms, and the 2-fold interval defect is split out as F10b; see "What
changed from rev 5" (wins over the Study section below). [Design review 4](design-review-4.md)
remediated; primary runner [brief 2](brief-primary.md).

Rev 5, 2026-12-09: the Study section now follows the declaration as it stands after three Opus
study design reviews ([1](design-review-1.md), [2](design-review-2.md), [3](design-review-3.md));
see "What changed from rev 4". Rev 4 answered [plan review 3](plan-review-3.md), rev 3
[plan review 2](plan-review-2.md), rev 2 [plan review 1](plan-review-1.md). Finding:
[X165-F10](../../../../external-review/library-audit-2026-12-06/findings/X165-F10.md). Builds on
[the F1 plan](../F1/plan.md) rev 3, which is cleverly-tmle #1090: the per-feature level count, the
cell rule (`_refuse_unidentified_cells`, joint across levels) and the identification-ratio warning.
Code: `src/cleverly/longitudinal/structural.py`. Severity: major, fix after the audit phase (Eric,
2026-12-09). Implementation and study: cleverly-tmle branch `claude/x165-f10`.

## What changed from rev 1

| review item | rev 2 |
| --- | --- |
| 1 (blocking) count on `phi_f != 0` | count on the identifying cells, one form: `k_eff` from the cell information matrix. The empty-complement case went to F1 and is refused there (#1090) |
| 2 K = 10 | candidates {5, 6, 8, 10}; the study fixes the smallest that passes |
| 3 open questions | refuse; no scaling with n or columns; fold count is a study factor; no continuous analogue |
| 4 HC3 arm | diagnostic arm is a t reference with `k_eff - 1` df, read below K; not adopted, reasons below |
| 5 study design | two records (n = 500, n = 2,000); c tuned per band; bands sized on kept fits; SE pilot; in-sample arm; the [K/2, K) band replaces the K = 1 control; complement and additive laws added |
| 6 fold witness | `refit(frozen_folds=...)`; training-fold check uses the same cells; exception types recorded |
| 7 weights | Kish effective counts per cell and level |
| 8, 9, 10 | over-refusal list, split evidence table, message names the cell |

## What changed from rev 2

| review 2 item | rev 3 |
| --- | --- |
| 1 below-K bands cannot fit | a private study hook turns the floor off; `k_eff` recorded for every rep, bands assigned from it |
| 2 sizing | [K, 2K) cells sized by the arm-pooled predictive rule after the SE-ratio pilot; [K/2, K) cells sized only to show failure |
| 3 compute | sequential K search from 5, shared draws, CPU-hour estimate in the declaration |
| 4 leaks | every larger candidate must pass too; half of each band's kept fits in [K, 1.5K); exact boundary rule |
| 5 balanced cells | a balanced-cell law joins the study; docs say what `k_eff` counts |
| 6 error type, fold rate | one type for F1's rules, the floor and the fold check: `DataError`; fold refusal rate reported |
| 7 crash scope | narrowed; witness that a history-design separation still raises the learner's error |
| 8 flexible learner | named: `LogisticRegression` on a spline basis of the history |
| 9 registered `k_eff` | computed (below) |
| 10 q01 exceptions | the crash claim cites review 1's `comp.py` |
| 11 refit paths | listed; one refit refusal test |
| 12, 13 | witnesses and message |

## Evidence (probe q01, this folder)

[q01_count_vs_coverage.py](q01_count_vs_coverage.py) runs the r04 law (n = 2,000, five folds, `GLM`
nuisances, `blip_features={2: ["A1"]}`, 300 reps per c) on 4a095621. There, k is the count of A1 = 1
rows at A2's minority level, which for this design is the identifying cell's count. Fits out of
reps, coverage (MCSE):

| k | c = 5.0 | c = 6.4 | c = 4.0 |
| --- | --- | --- | --- |
| 1 | 0 of 20 | 0 of 113 | - |
| 2 | 30 of 38, 0.57 (0.09) | 46 of 54, 0.70 (0.07) | - |
| 3 | 51 of 54, 0.86 (0.05) | 19 of 19, 0.74 (0.10) | 2 of 2 |
| 4 | 65 of 65, 0.92 (0.03) | 4 of 4 | 1 of 1 |
| 5 | 47 of 47, 0.94 (0.04) | - | 6 of 6 |
| 6-10 | 71 of 71, 0.96 (0.02) | - | 126 of 126, 0.95 (0.02) |
| 11-20 | - | - | 164 of 164, 0.95 (0.02) |

Coverage follows k, not c: it recovers from about 5 or 6. q01 records no exception
types; review 1's `comp.py`, which does, shows the failed fits are `GLM` separation `DataError`s
("information matrix is singular") in a training fold holding none of the k rows, and all 133 q01
reps at k = 1 fail, as the one row's fold leaves its training fold empty. The review's
`comp.py` moved the weak cell to A1 = 0 and saw the same failure (k 1-2: coverage 0.75, SE/SD
0.47/0.67) with every per-feature count near 345, which is why the count is now per cell.

## Change

1. **Effective count per identifying cell (refusal).** Before any learner, at each discrete node t,
   reuse the cells of F1's cell rule: one per pattern `phi_c` of the 0/1 blip features, with
   counts `n_{c,l}` of each level l. With `p_c` the cell's level shares over the non-reference levels,
   form the learner-free information `J = sum_c n_c kron(phi_c phi_c', diag(p_c) - p_c p_c')`. This
   is the g-estimation Jacobian when the propensity is saturated in the cells, the oracle the
   learners approach. F1's rule guarantees J has full rank on the discrete block. Define
   `k_eff = 1 / max_{c, l} (phi_c ⊗ e_l)' J^{-1} (phi_c ⊗ e_l)`, the maximum over occurring cells
   and non-reference levels: the number of minority-row equivalents behind the least-informed
   cell contrast. For a binary node in a saturated design, a cell's term is
   `1 / (n_c p_c (1 - p_c))`, so `k_eff` is about the smallest minority count of any cell when the
   cell is lopsided; for an additive design with an empty joint cell it reads the cells that
   identify it through additivity. One form covers both, so there is no saturated special case. If
   `k_eff < K`, refuse. The message names the cell and contrast that attain the maximum: "at node 2
   (A2), the rows with A1 = 0 hold about 2 rows' worth of information on the contrast of level 1
   against level 0; each cell needs at least K, so the blip at node 2 is too weakly identified for
   an interval".
   **Error type.** The floor, the training-fold check and F1's two rules (now
   `CapabilityError(INVALID_DECLARATION)` in #1090) all raise `DataError`, with the
   invalid-declaration wording kept. They read the sample, not the declaration, and the project
   rule is that data-dependent refusals raise `DataError` so a study pool records them rather than
   crashing; the model check's later splits (`_refit`) rewrap only `DataError`. F1's tests move with
   it in this fix.
   **Unit.** A cell's term is `(1/n_{c,l} + 1/n_{c,0})^{-1}` for a binary node, so a small balanced
   cell reads about half its minority count (6 against 6 reads 3). The study includes a balanced-cell
   law, and the docs say K floors this information, not the minority count. A coefficient that
   differences two cells (for example `psi_A1` with features {1, A1}) can carry less than either
   cell; K floors the cell contrasts, and the TR-S row says so. Alternative: "Drop the feature, merge treatment levels, or
   collect more data". No fold-count advice (X165-F9). K is a module constant the docs read, not a
   keyword: a tunable floor would let a fit buy `supported` by lowering it.
2. **Weights.** `n_{c,l}` is the Kish effective count `(sum w)^2 / sum w^2` over the cell's rows
   at level l with `w > 0`, and `n_c = sum_l n_{c,l}`. With equal weights this is the row count.
   Under strongly unequal known weights a cell of 10 rows carrying one row's mass reads about 1.
3. **Training-fold check (cross-fitting only).** With `n_folds > 1`, apply F1's cell rule to the
   complement of each realized fold, so every training fold can identify the coefficients. The
   refusal replaces the separation crash when the separating rows are a blip cell's ("the rows that
   identify ... all fall in fold j, so its training fold cannot fit"). `GLM` can still separate on
   the propensity's history design where every blip cell varies (an intercept-only blip with A2
   determined on A1 = 1); that crash stays the learner's, and a witness pins it. At `n_folds=2` the
   check fires often near K: with 5 identifying rows they all land in one fold about 6% of the time.
   The study reports the rate per arm. The learner's own inner CV (`learner_folds`) can
   still separate; that is the learner's concern and the plan does not claim otherwise.
4. **Ratio warning.** Unchanged (F1). It remains the only check for dose nodes and continuous
   features. Review 1 tried `1 / max leverage` on the doc example: it reads 9 to 22 and would
   refuse a registered, covering fit, so there is no learner-free analogue. The docs say coverage
   under weak positivity for a continuous feature is unverified.
5. **Variance.** Unchanged. The diagnostic arm (study) is a t reference with `k_eff - 1` df on the
   same SE, read on the [K/2, K) band. It is not adopted even if it covers there: no theory
   supports a t reference for cross-fitted g-estimation with estimated nuisances, it would move
   registered SEs or intervals, and a t reference drops the simultaneous bands
   (`has_t_reference`). A comparator would not replace that theory.
6. **Refit paths.** The floor and the fold check run in every SNMM fit, including the refits on
   subsets or placebo panels (`_level_placebo`, `_learner_assessment`, the model check's further
   splits in `_refit`). A refusal raised there names its refit.
7. **Docs.** TR-S refusals row (the floor, K, the training-fold check, the weights rule) and the
   Status/positivity paragraph; the `positivity_margin` docstring points at the floor; one UG-E
   sentence.

Expected refusal rates from q01's k (n = 2,000; k approximates `k_eff` for this design):

| K | c = 4.0 (k mostly 6-20) | c = 5.0 (k mostly 2-6) | c = 6.4 (k mostly 1-3) |
| --- | --- | --- | --- |
| 5 | 1% | 61% | 100% |
| 6 | 3% | 76% | 100% |
| 8 | 14% | 95% | 100% |
| 10 | 34% | 99% | 100% |

The c = 4.0 column is the cost of a large K on a moderately weak law that covers at 0.95. The study
states the realized rates at the chosen K.

## Witnesses and tests (targeted)

- Refusal at `k_eff` just below K and none just above, on: the binary law (weak cell at A1 = 1),
  the complement law (weak cell at A1 = 0, both `GLM` and `LogisticRegression`), a three-level law
  whose thin level is the reference, a product feature, and the additive law with an empty joint
  cell whose other cells are thick (must not refuse). Learners that raise if touched show the floor
  runs first, with `n_folds` 1 and 5.
- Additive law, must not refuse: both the empty (1, 1) cell and the occurring-but-determined
  one (review 2 reads `k_eff` 80 and 34 on its tables); the coefficient witness checks `psi_A1`'s
  standard error against the cells' information.
- Error type: F1's refusals and the floor raise `DataError` (F1's existing tests updated).
- A refusal in one refit path (the level placebo) names the refit.
- Scope of the crash claim: an intercept-only blip with A2 determined on A1 = 1 rows passes every
  check and still raises the `GLM` learner's `DataError`.
- Weights: the same rows with one cell's weights made unequal refuse; equal weights do not.
- Training-fold check: `refit(frozen_folds=...)` with the identifying rows forced into one fold
  refuses naming the fold; a deliberate mutation that drops the check brings back the `GLM`
  separation `DataError`. The check runs on the refit path.
- `k_eff` matches the minimum cell minority count within 10% on a lopsided saturated design, and
  reads the additive cells on the additive law (exact-value unit tests of the helper).
- No over-refusal: the doc example (`make_longitudinal(n=300)`, two folds; A1 × A2 cells hold 40 or
  more rows on seeds 0-4), the model-based-over-time tutorial bit for bit, and every registered
  `structural-nested-mean` law (below).

## What changed from rev 3

| review 3 item | rev 4 |
| --- | --- |
| 1 search vs rule | every [K', 2K') band for K' ≥ K runs, each with its own c; sequencing saves only lower candidates' [K/2, K) bands |
| 2 family size | the family is every cell the Rule reads jointly for the candidate; guide fallback for wide pilots |
| 3 balanced law | cell size tuned per band like c |
| 4 wording | boundary reads "below nominal" |
| 5 mechanics | kept fit, stopping rule, refusal accounting, fold-check conditioning stated |
| 6 weights | Kish note for S2W |

## Registered laws' `k_eff` (computed before declaration)

[registered_keff.py](registered_keff.py) evaluates `k_eff` at every discrete node of the 14
`canonical_structural_nested_mean` setups at n = 500 (the smallest rung; K's ladder starts at
1,000), 100 draws each on ad7acacc, 400 for SP and H.

| setup | min | 5th pct | median |
| --- | --- | --- | --- |
| S2, S3, M, S2W, LU | 115 | 116 | 121 |
| S2C | 114 | 118 | 121 |
| N | 119 | 121 | 124 |
| K | 67 | 72 | 78 |
| L | 46 | 50 | 54 |
| VB | 42 | 45 | 49 |
| P | 38 | 42 | 48 |
| H | 26 | 29 | 32 |
| SP | 8.6 | 11.7 | 15.1 |
| C | no discrete node | | |

SP at n = 500 is the only law near the candidates. The shares of its draws below K: 0 at K ≤ 8,
1.0% at K = 10, 6% at K = 12. So K ≤ 8 moves no registered study. K = 10 would refuse SP's n = 500
rung at its 1% failure bound (`FAILURE_BOUND = 0.01`); if the study picks K = 10, the SP n = 500
rung is rerun with refusals counted and the plan returns to review before that. SP is a 2K
neighbour for every candidate above 5, so the study reads the SP n = 500 rung's coverage by
`k_eff` band from its committed records as a cross-check. `registered_keff.py` counts rows without
weights; for S2W (weights 0.5 and 2) the Kish count is at least about 0.64 of the row count, so its
minimum of 115 is at least about 70, still far above every candidate.

## What changed from rev 4 (study design reviews 1 to 3)

The declaration is `tests/studies/snmm_cell_floor.py` with driver `snmm_cell_floor_run.py` and
design test `tests/unit/test_snmm_cell_floor_design.py` (branch `claude/x165-f10`, head 561b3cd6).
Where this list and the Study section below differ, this list wins.

- **Coverage is read from the shipped interval** (skew-t at max(Satterthwaite df, 5)), not
  psi ± z·SE. Wald coverage, the SE/SD ratio and the t(k_eff − 1) reading are descriptive only.
  Review 1 measured Wald 0.88 against shipped 0.93 at [5, 10).
- **Cell rule (on a card to Eric; recommended option implemented):** three outcomes. Pass: the
  exact 99% interval of shipped coverage lies inside [0.92, 0.98]. Fail: short, failure share
  over `FAILURE_BOUND`, or point estimate outside [0.92, 0.98]. Unresolved: anything else, which
  gets one declared top-up of 8,000 kept fits on a fresh stream; still unresolved returns the plan
  to review. K never advances past an unresolved band. Per-cell edge error is 0.009 (0.005 for a
  single look).
- **Laws:** product and balanced carry an `A1V` history column, so every arm is correctly
  specified at thick cells (review 1 measured bias/SD −0.5 without it). The design test gates
  thick-cell bias (n = 200,000, 4 draws, limit 0.229) and a mutation control hides `A1V`.
- **Spline arm:** unpenalized `LogisticRegression` with linear extrapolation.
- **Kept fits:** the lower-half admission (share ≥ 0.5) applies to own-band reps as well as credited
  ones. Only family-band reps are credited, and only to family bands. The tuner maximizes admitted
  yield, so every unit is tuned.
- **Failures:** data errors, no-estimate and crashes count against `FAILURE_BOUND`, gated on bands
  at or above the candidate. Boundary bands report refusal shares and bound coverage with refusals
  as misses and as hits.
- **Sizing:** per-(arm, law) pooled predictive rule on the final pass (with the top-up), floor
  2,800 (a calibrated pilot), cap 12,000. A pooled 99% interval wholly outside [0.92, 0.98] returns
  to review. A precise pilot that reaches no size with no departure extends the binding groups'
  pilots to 2,000 kept fits and is sized again (r04 at 0.935: 5,200). The guide's fallback applies
  when a pooled predictive SD reaches 0.015. Pooling cannot see one weak cell among calibrated ones;
  per-cell plug-in passes are reported and the top-up catches such a cell.
- **Boundary:** screened at 600 kept fits; a below-nominal reading is confirmed on a fresh stream at
  3,000 kept fits, lowest screened arm per unit, at level 1 − 0.01/12.
- **Resume key:** stage, the committed code (git tree hashes of `src` and `tests/studies`, so a checkpoint commit does not break a resume), arguments, smoke flag, a hash of any dirty or untracked file under
  `src` and `tests/studies`, and library versions; a declared run refuses a dirty tree.
- **CPU-h:** tune 0.3, pilot 7, primary 50 at R = 2,800 (71 at 4,000, 114 at 6,400), boundary
  screen about 4 per band, top-up 0.1 to 2.3 per cell.

## What changed from rev 5 (pilot gate, design review 4)

| item | rev 6 |
| --- | --- |
| pilot gate | rule `review`: only the 2-fold arms bind. Same draws, 2-fold fits have a larger true spread while the reported SE and df match 10-fold, an interval defect a floor cannot fix ([review](pilot-gate-review.md)) |
| family | the rule reads `glm_k1`, `glm_k10`, `spline_k10` only (144 cells at K = 5); K is calibrated at `n_folds` 1 and 10 (10 is the default). A post-pilot amendment; the primary's own seed stream keeps each cell's error rate |
| 2-fold arms | reported from the pilot (extended to 2,000 kept fits) as the baseline of F10b; not fitted in the primary |
| sizing | new `resize` stage sizes the primary from the committed pilot cells: pooled, R = 2,400, family pass 0.997 (`pilot/resized.json`); the primary refuses a sizing file not sized on the gated family |
| boundary | screen and confirmation read gated arms only; they read about 0.947 at [5, 10), so a boundary that does not confirm (return to review) is a live outcome |
| F10b | separate fix in X165: the shipped interval undercovers with 2-fold cross-fitting in thin cells. Its study re-reads the floor on 2-fold arms rather than inherit this K. Eric's card on the split is open; the declaration implements its recommended option |
| scikit-learn | branch merged main (port #1124); the spline learner uses the logistic helper with `C=inf`; runner venv from `uv.lock` (1.9.1) |

## Study (declaration from this rev; Opus design review before any run)

Purpose: fix K as the smallest candidate in {5, 6, 8, 10} above which coverage holds on every law,
and show the boundary sits there.

- **Hook.** A private module flag (not a keyword) turns the floor off in study fits, so below-K
  reps can fit. F1's rules and the training-fold check stay on in every arm. Every rep records its
  `k_eff`, and bands are assigned from the recorded value.
- **Laws:** r04 binary; complement cell (weak cell at A1 = 0); three-level node with a thin
  reference; product feature; additive design with an empty joint cell (identified through
  additivity, weak elsewhere); a balanced-cell law (a product-feature cell of about 2K rows split
  near 50/50, its size tuned per band like c: about 4K to 6K rows for [K, 2K), about 2K to 3K rows
  for [K/2, K)).
- **Records:** n = 500 and n = 2,000 are two records.
- **Arms:** `GLM` and `LogisticRegression` on a spline basis of the history (calibrated at these n,
  unlike a bare `HistGradientBoostingClassifier` below 10,000), cross-fitted at `n_folds` ∈
  {2, 10} (10 is the default); plus an in-sample (`n_folds=1`) `GLM` arm.
- **Sequential search.** At the tested K, every [K', 2K') band for K' ≥ K runs (at K = 5: [5, 10),
  [6, 12), [8, 16), [10, 20)), each with its own c tuned to its mass rule. Draws are shared between
  two bands only where both bands' mass rules hold. A failing [K, 2K) cell moves the search to the
  next candidate; sequencing saves only the [K/2, K) bands of candidates below the chosen K.
- **Sizing.** A pilot reads the SE-ratio spread (SE is heavy-tailed at small k: k = 2, mean 0.39,
  median 0.22). The family is every cell the Rule reads jointly for the candidate under test: all
  [K', 2K') bands for K' ≥ K, both records, 6 laws × 5 arms each (240 cells at K = 5). Its cells are
  sized by the arm-pooled predictive rule: the smallest multiple of 400 kept fits with family-wise
  pass probability at least 0.95 over that whole family. If the pilot's predictive SD of the SE
  ratio is near half the band, the guide's fallback applies (guide/studies.md, sizing): each arm is
  sized at target and weak pilots are extended. The [K/2, K) cells are sized only to show failure:
  a few hundred kept fits with a power statement in the design test. The declaration states the
  pilot's CPU-hour estimate and the designed false-pass chance at a true coverage of 0.92.
- **Kept fits and stopping.** A kept fit is a rep whose recorded `k_eff` falls in the band and that
  returns an estimate. A rep outside the band is credited to whichever declared band it lands in,
  or discarded if none. Each cell draws until it has its declared R kept fits, with a declared cap
  on draws per cell; a cell that hits the cap is reported short and fails.
- **Refusal accounting.** Floor-hook-off fits still run F1's rules and the training-fold check.
  Their refusals are counted separately and do not count against the declared failure bound
  (`FAILURE_BOUND = 0.01`); near K at `n_folds=2` the fold check fires about 6% of the time. Kept
  fits at `n_folds=2` therefore exclude clumped splits, so coverage there is conditional on the
  fold check passing, and the record says so.
- **Band shape.** c is tuned per (law, n, band) so that at least half of each band's kept fits lie
  in [K, 1.5K) (or [K/2, 0.75K)); coverage at the lowest integer `k_eff` is reported separately.
- **Readings:** coverage and SE/SD per (law, n, arm, band); the t-reference arm on [K/2, K);
  refusal, training-fold refusal and crash counts with exception types.
- **Rule.** K is the smallest candidate whose [K, 2K) cells, and those of every larger candidate,
  pass the guide's family-wise rule. Boundary check: on at least one law, the [K/2, K) band for
  that K reads below nominal, meaning the upper end of its exact 99% coverage interval is below
  0.95. If not, K is not where the boundary lies and the plan returns to review.
- Registered `structural-nested-mean` cells: none rerun at K ≤ 8 (table above); K = 10 triggers the
  SP n = 500 rerun and a return to review.
