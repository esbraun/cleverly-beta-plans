# X8 implementation review (opus, high effort)

Reviewed: `git diff agent/beta-f20...HEAD` on `agent/beta-x8`, restricted to the X8 commits
(e06bb743 goldens, 47c0ee7b engine, a3082e60 docs, a5731cf9 study declarations, 846f2453 X18 merge,
f9d5475e roadmap). Worktree `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x8`, own venv,
`cleverly.__file__` confirmed under the worktree. No repo file was edited; every mutation was an
in-process monkeypatch (`_x8_rev_mut_plugin.py`), and every probe lives in this directory.

Severity: **Blocker** (cannot merge or run), **Major** (fix before the study run / merge),
**Minor** (precision, bookkeeping, witness gap with no wrong number found).

## What I verified (no change needed)

- X8 test files (11 files, `-n 4`): 258 passed in 32 s.
- Bit identity: `_x8_bitid.py ... compare` at HEAD (after the X18 merge) against the pre-edit
  `before.pkl`: **MAX ABS DIFF 0.0** on all 19 golden fits. Code reading agrees: `_blocked(None, ·)`
  is the identity, and `_armwise_width` with width 1 slices `h[:, j:k:k]`, which is column `j`.
- Theory of each construction, read in code: incremental outcome and mechanism blocks via injected
  builders (`solve_with_mechanism`), marginal submodel rebuilt at the targeted tilt; link MSM nested
  blocks-only alternation (`solve_with_stratified_projection`) is literally the expanded-design MSM;
  DR stratum blocks on (8), (9), (10) and the D&vdL tilts, reductions per stratum inside
  `_reduced_column` (both pooled and nested reach it), companion strata mapped by label;
  `_stratum_estimates` reads `stratum_source(fluctuation)`; `_stratum_natural_course` for the
  joint PAR/PAF route. All consistent with the plan's rev 2 and the plan review.
- Weighted identities (not covered by the unit tests except W-M3), probed directly
  (`_x8_impl_review_probe.py`), random weights U(0.3, 2.5): stratified vs subset fit
  `ipsi` max |dpsi| 7e-12, DR (complete, max_outer=1) 1.2e-11, in-sample `ey_obs` 6e-14; SE ratios
  0.9987-0.9998 (n vs n_s denominators). Cross-fitted pooled `ipsi` and logit-MSM with strata run.
- My mutations (monkeypatch, X8 test selection): untrainable-fold check removed -> killed;
  marginal `ipsi` submodel at the initial tilt -> killed (W-I2 linearity curve); natural-course
  stratum weights mis-scaled -> killed (joint route); observation-drift score unblocked -> killed
  (missing-outcome routes); stratum probabilities unweighted -> killed (W-M3 only).
  One survivor: finding 7.
- Declared-cells equality tests exist for all three studies; seeds 2026880x/1x/2x are distinct and
  the stream-collision test passes; the dose grid lies inside the 1st-99th percentile in every
  `(W, V)` cell (mean +/- 2.3263); S2 stratum efficiency SD formula is correct
  (`E[Q1(1-Q1)/g + Q0(1-Q0)/(1-g) + (CATE-ATE_s)^2 | s] / P(s)`); the L2 reported-curve SD scales
  by `1/P(V=s)` correctly.
- Replay (W-S) refusals removed consistently in `_simulated_confounding_*`.

## Findings

### 1. Major - control characters in two reader-facing docs (collapsed backslash escapes)

Evidence: `grep -nP '[\x08\x0b]'` hits `docs/technical-reference/msm-projections.md:146,147,148,154,168`
and `docs/technical-reference/evidence.md:128`. `\beta` became BS + `eta` and `\varphi` became VT +
`arphi` (the heredoc trap in the agent memory). Introduced by a3082e60; absent on `agent/beta-f20`.
Sphinx `-W` does not catch it and the math renders broken. Nothing else in the X8 diff has control
characters (searched every X8 commit's added lines).
Fix: restore `\beta_s`, `(\beta_s)_s`, `(I(S=s)\varphi)_s`, `H(\beta_s)` in both files with the
Edit tool; add `grep -rlP '[\x00-\x08\x0b\x0c\x0e-\x1f]' docs src tests` (excluding `_build`) to the
handoff checks, or a fast test, so the class of defect cannot recur.

### 2. Major - the cross-fitted natural-course strata refusal states a theory gap that does not exist

Evidence: `tmle.py:1992-1996` refuses with "its second-moment variance term has no stratum form",
and F21 gains the row "a stratum form of the second-moment variance term". Probe
`_x8_impl_review_probe2.py` bypasses only that refusal: the cross-fitted stacked `ey_obs` fits
`strata=["V"]` (n = 3,000, 5 folds); each embedded stratum curve has mean 1e-13 (the block score is
solved), and `sqrt(mean(IC^2)/n)` equals the reported SE to 6 digits. The raw-second-moment rule
applied to the embedded curve `I(S=s) D_s / P_n(S=s)` *is* the stratum form; it is an indicator
reduction, a standard step, so under the generous rule the extension qualifies. What is actually
missing is a witness and registered evidence, not theory.
Fix (either): (a) lift the refusal in X8 with a W-N1-style cross-fitted witness (stratum curve
mean zero, SE equals the raw-second-moment rule, subset-fit identity with injected folds) and a
calibration cell (cheap: add to S1 or S2 on an MAR law, declared before the run); or (b) keep the
refusal but reword message, `point-treatment-tmle.md` refusal row, `scope-and-refusals.md` and the
F21 row to "qualifies (finite-partition step); needs a witness and a registered cell", not
"has no stratum form". (a) is the policy-preferred route.

### 3. Major - S1 `double_robustness` both-wrong control is sized in the wrong SD

Evidence: `test_the_both_wrong_msm_control_is_displaced` requires |displacement| >= 0.4 measured
in units of the *positive* arm's efficiency SD at n = 2,000; stratum 2 sits at 0.47. The verdict
(`robustness_verdicts` -> `bias_discriminated`) is the CI of the **control's own** standardized
bias excluding +/-0.25 (`Margins.standardized_bias`), at R = 1,200 (99% CI half-width about 0.075).
Intercept-only nuisances typically inflate the empirical SD; at an SD ratio of 1.5 the standardized
displacement is 0.31 and the lower limit about 0.24 < 0.25, so the gated control fails by design,
not by defect. The other declared controls use >= 1.0 SD.
Fix before declaration-run: compute the control's own population SD (its IC at the population
limit, or the 40-rep smoke) and require own-SD displacement >= 0.25 + MC half-width with margin
(e.g. >= 0.40); if stratum 2 does not clear it, drop the both-wrong cell (the exact-law tests carry
the blocks) or change the wrong model so the control is displaced >= 1 SD. Record the choice in the
declaration; do not adjust after a run.

### 4. Major - S1 dose calibration cells are not correctly specified and are gated

Evidence: `fit_dose` uses the package's binned density (`density_bins=6`) for `A | W, V ~ N(.,1)`
while the cells are named `__correctly_specified` and judged by `calibration_verdicts` (SE ratio
band 0.93-1.07, coverage 0.92-0.98) under `publication_policy="gated"`. With a parametric correct
`Q` and an inconsistent `g`, the estimator is consistent but its reported (EIF-form) variance is not
the estimator's variance; calibration is not implied in either direction. The plan's R6 flagged
this but did not size it. The S1 docstring itself concedes "the binned density ... is not the law's
density".
Fix before the run: either fit a correct conditional density (a declared Gaussian
location-model density learner on `(W, V)`; it is the law's model, not a swap after a run), or move
the dose cells to an `outcome_correct` robustness family (union-model rule) and keep only the
identity/logit band, or declare these cells under `reporting` now. Smoke the SE ratio of the dose
cells (40 reps exist in `_x8_smoke/`) and record it in the declaration.

### 5. Major - the marginal estimate of a stratified DR-TMLE fit has no registered cell

Evidence: `dr-tmle/supported-estimands.md` and `point-treatment-tmle.md` assert the marginal of a
stratified DR fit "is therefore valid, and it differs from the estimate of an unstratified fit";
it is a new estimator (reductions on `(g_n, S)`). S2 excludes the marginal names from pairing
(correctly; smoke utilization 1.46) and its property cells are `v<s>_ate` only. The only evidence is
the unit linearity identity, which checks assembly, not validity.
Fix: add `marginal_ate__{correctly_specified, shrunken_se_control, noise_control}` (and the four
robustness configurations) to S2, read from the same fits at zero extra fitting cost, with the
exact marginal truth and efficiency SD from `paper_truths`/quadrature; update `PROPERTY_CELLS`,
`declared_cells`, the design test, and the method-page claim.

### 6. Minor - X28 owner, theory and priority

Is it new theory? No; the row says so ("no new theory"), and the steps (fold average of per-fold
stratum plug-ins; `I(S=s) D_s/P_n(S=s)` curves) are a finite partition plus the shipped
fold-evaluated estimate. The refusal predates X8 and had no owner, so a new row is correct
bookkeeping, and it is not X8 scope (it applies to every stratified target). Priority 3.7 (after
beta) is defensible because no pinned comparator offers a fold-averaged stratified estimate
(`tmle3` CV-TMLE evaluates a pooled mean over validation predictions, which the shipped
`cross_fit=True` pooled fit already matches; RM36 pairs that). But the row does not say this.
Fix: (a) readiness column uses the roadmap vocabulary, "published support; finite-partition
extension", not "no new theory" (the grid admits only items with published theory); (b) add the
missing "objection search" row (five-part contract, X18 finding 16) and one sentence on why it
follows the beta (no comparator parity); (c) optionally list it in the verdict page's part (i)
row as qualifying. If the orchestrator prefers to minimise refusals before beta, 1.x is also
consistent with the generous rule; the cost is one stratum-indexed fold average plus one cell.

### 7. Minor - no witness for the companion's stratum-label mapping

Evidence: mutation `companion_raw_codes` (use `companion.strata` codes directly, skipping
`companion_stratum_codes`) survives: 217 passed. Codes follow first appearance
(probe: fit levels `((1,), (2,), (0,))`), so a companion whose rows first meet the strata in a
different order mis-assigns stratum models and blocks. The only companion test passes the fitting
rows back, so the codes coincide.
Fix: add a companion witness whose strata appear in a different order (e.g. the fitting rows
reversed or sorted by `V` descending) and assert the companion slabs equal the production arrays
on matched rows; and one that holds a subset of strata.

### 8. Minor - weighted stratified fits are witnessed only for MSMs

Evidence: only W-M3 uses `weights=`. My direct probes show the incremental, DR and in-sample
natural-course weighted subset identities hold (finding "verified" above), but no committed test
pins them; `targeting.stratum_probabilities` (DR blocks) and `tmle.stratum_probabilities`
(un-scaling) are two call sites whose divergence only a weighted DR test would see.
Fix: parametrize W-ID, the DR subset test (one route) and W-N1 over `weights=` (the probe code
can be lifted).

### 9. Minor - DR subset identity is pinned at `max_outer=1` only

Evidence: `test_stratified_drtmle_exact.fit(max_outer=1)`; progress deviation (c). Beyond one
round the global stop rule ends all strata together, so a stratified fit can take more rounds
than a subset fit. That is valid (every stratum's equations are solved at the closing pass) but it
is also a declared source of paired difference against R `drtmle` per stratum in S2 (R stops per
subset). `evidence.md` lists it under "what none can see". Acceptable; state it as a declared
comparator difference in the S2 `CONFIGURATION` and method page.

### 10. Minor - error text and diagnostics granularity

- A nested-reduction inner fold with no trainable rows inside a stratum raises the shipped
  `_nested_column` message without the stratum label (plan 2.5 said "with a stratum prefix"); the
  preflight covers only outer complements. Prefix the label in `_stratified_column` (catch and
  re-raise) or extend the preflight to inner folds.
- `ReducedFit.diagnostics[name]` now holds S x K x arms entries with no stratum index; the
  `drtmle.py` docstring tells users to inspect them. Document the order (stratum-major per arm) or
  key them by stratum.
- `refuse_untrainable_stratum_folds` raises `ValueError` (shipped type for the unstratified case,
  so consistent), but `scope-and-refusals.md` calls these "data conditions"; fine, no change.

### 11. Minor - S1 comparator description overstates "saturated"

Evidence: the S1 docstring says "Both sides fit saturated nuisances". For the five marginal rows
the runner passes `W` and `V` indicators to `SL.glm.interaction` (`Y ~ .^2`), which has no
`A:W:V` terms, so npcausal's marginal outcome model is not saturated over the 18 `(A, W, V)` cells
(it contains L1's main-terms truth, so it is correct, not saturated). Inside a stratum it is
saturated.
Fix: reword the docstring and `REFERENCE_METADATA["reference_nuisances"]`.

### 12. Minor - Kennedy (2019) locators (open item)

Evidence: `references.md` honestly says "The locators refer to arXiv v3. The published version's
locators were not read." But `point-treatment-tmle.md` ("Kennedy (2019), Section 6, lists ...",
"Kennedy (2019), Theorem 2"), the verdict page base-results column ("Section 3.1 and Theorem 2")
and the incremental exact test cite them unqualified while the bibliography entry is the JASA
article. The tandfonline full text returned 403 to this reviewer. Agent memory: preprint and
published locators and substance can differ; cite the published one.
Fix: read JASA 114(526):645-656 and replace the locators; until then qualify each in-text citation
as "arXiv v3" (the verdict page already does for Section 6).

### 13. Note - budgets moved from the plan

S1 now about 6 CPU-h (plan 17) after dropping `mechanism_requirement` and `projection_necessity`;
S2 about 25 CPU-h (plan 10) because R = 2,000 both-correct fits serve calibration and robustness.
Both are inside the brief's 6 + small + 25. Finding 5 adds no fits; findings 3 and 4 may change
cells, so settle them before the declaration is final (it is committed in a5731cf9 but not run, so
amend it now, once, with the reason recorded).

### 14. Note - roadmap edits

X8 row and section deleted, no renumber (follows F4's 5a2e400e); no `#x8-` anchor remains in
`docs src tests`; F21 table and count updated; verdict page part (i) marked shipped with the
Kennedy Section 6 reading. Correct, subject to findings 2, 6 and 12.

## Required before the study run

1, 3, 4, 5 (and 2 if route (a) adds a cell). Findings 7, 8, 10, 11, 12 can land in the same PR
without touching study inputs.
