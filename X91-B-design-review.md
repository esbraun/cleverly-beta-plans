# Review of X91-B design (rev 1): survival C-TMLE

Read against plan §5, sources §1, and cleverly-tmle `57024984`.

**Verified.** The §4 order argument holds. `from_time_to_event` refuses off-grid censoring, puts censoring at g_j into node j+1 and drops it at g_K, so c₁ ≡ 1 and the last node is harmless. Wide and long panels encode the container's order. The σ²_a algebra is correct.

## HIGH

**H1 (§2 hook).** `_fit_mechanism` runs at estimator.py:5378, before the hazard branch. Its result feeds `_parametric`, `_trimmed_status` and `result.mechanism`, which validation/longitudinal.py:1163–1360 reads. *Failure:* SurvivalCTMLE fits the default Super Learner mechanism (30–120 s), and the diagnostics report a g that no horizon used. *Fix:* make the hook span the mechanism fit through `_run_hazard` and return (mechanism, fits, initial, replay). Define `result.mechanism` for a per-horizon selection.

**H2 (§8 check 1).** A declared `censoring_probabilities` is one per-unit vector copied to every plan (sequential.py:1497–1499). It cannot express ĉ_k at A = a for the unobserved level, and the full-set g₂ contains A. *Failure:* equality at rtol = 0 holds only if the code evaluates g₂ at the observed A, so the test certifies that bug. *Fix:* compare against `_run_hazard` with a hand-built per-level `Mechanism`, plus a mutation that evaluates g₂ at the observed A.

## MEDIUM

**M1 (§5 CV).** Empty and full cells taken from the training weights hold logits at ±∞ for every row. A validation event in such a cell gives `xlogy(1, 0)`: every candidate's loss is infinite and `argmin` silently returns position 0. *Fix:* clip as point `_LOSS_EPS` does, or refuse explicitly.

**M2 (§5 penalty).** For "ate" the plug-in part is Var(F₁(W) − F₀(W)), not the sum of the two variances; "rr" has the same covariance term. *Fix:* compute the contrast's variance.

**M3 (§5).** For "ey[label]" the all-arm solve departs from the source. h₀ depends on the candidate's g, so the arm-0 fluctuation moves the loss on A = 0 rows. *Fix:* target only the selection arms during selection and report all arms from the selected g, or state the departure.

**M4 (sources).** The read does not record two things the note uses: "retry once, then force the addition" (point `_forward_path`'s rule) and the form of RR (6). *Fix:* add both to §11.

**M5 (§8).** Check 2 asserts only g₁, and the study's censoring (about 4.7% per interval, t = 2) leaves g₂ inert, so no g₂ move is ever witnessed. The `last_node` mask and the fold solve's weight mask have no mutation control (check 8 spies only on learners). *Fix:* add a g₂ witness law with a mutation that drops the selected g₂ term, a `walk_loss` hand sum with an off-by-one mutation, and a check that permuting validation outcomes leaves the fold's ε unchanged.

**M6 (§1 refusals).** `simultaneous=True` is LTMLE's default (estimator.py:6800), so "no band" silently drops a default. The table omits `selection_split`, `oat_design`, `loss="auto"/"loglik"`, `stopping`, `step_bound`, `iterate`, `q_bounds` and the bootstrap settings. `truncation_curve()` is refused after the fit, not before it. *Fix:* add those rows, and make the subclass default `simultaneous=False` and refuse True.

**M7 (§8 study).** Gate (b) does not name the Q specification. At OR 10 an RMSE ratio ≤ 1 at the binding bound may be unreachable. The scenario-2 cell with Q misspecified sits where the source itself undercovers. `selection_estimand` is not set per target (ψ₁ needs "ey[1]", the RD needs "ate"). *Fix:* gate (b) with Q correct at OR 15 only. Declare the estimand per target. Report scenario 2 with Q misspecified unless the pilot supports a gate.

## LOW

- **L1 (§9).** The longitudinal support key takes its engine from `estimator._estimator` (_support.py:879), which also drives status branching. Use a separate field that includes the strategy, as point C-TMLE does.
- **L2 (§3).** Handle a fold node with no censored training row (as `no_censoring_folds` does), a node where every eligible row is censored, and collinear binarized terms. Pass `warn=False` inside selection solves and record non-convergence.
- **L3.** The plan asked for the selector to be tested under both orders, and for a penalty "among A = a per fold". The note substitutes a check of h and the source's reading of the penalty; say so.

## Verdict

**Ready after fixes.** Resolve H1–H2 and M1–M7 before code.

## Rev 2 re-check

**Resolved.** H1: `_hazard_block` spans the mechanism fit through `_run_hazard`, and `result.mechanism` is defined. H2: check 1 now uses a per-level `Mechanism` with an observed-A mutation. M1: the held cells come from the full data, and a recorded clip backs them up. M2 is moot under per-arm selection, and the contrasts are derived from (5)–(7), not the printed (22) and (23). M3, M4, M5 (checks 3, 6 and 8), M6, M7 and L1–L3 are each addressed as §12 says. Rev 2 matches §1.1 on M₀, Q̂₂, the per-fold CV sum, per-arm selection, RR (6) and the strict rule, and it states its departures.

The rev-2 changes bring in no new problem in the fold solves. `replace(inputs, weights=w*train)` is sound: `scores` and `scale` shrink by the same factor, so the relative score is unchanged; `levels` uses `np.average`; the `_newton` maximizer does not depend on scale; and the held cells from the full data are a superset of the training cells.

**N1 (MEDIUM, §5 penalty).** The formula divides by ĝ₁(a | W)·G_k(a, W), and then calls G_k "the candidate's bounded cumulative product, the one the TMLE divides by". That bounded product already contains g₁ (`bound(g₁∏c)`). *Failure:* g₁ is counted twice, or g₁ and G are bounded separately, which is not the TMLE's denominator. *Fix:* use `inputs.inverse[i, k, a]` (one over the jointly bounded prefix) as the factor. Add a check-5 case where the bound binds.

**N2 (MEDIUM, check 8).** Q̂₂ and the held cells now come from the full data, so permuting the validation outcomes changes both. *Failure:* the fold's ε moves and the test fails, or it gets loosened until it is blind to the weight mask. *Fix:* hold Q̂₂ and `empty`/`full` fixed (inject them) and permute only `events` on the validation rows.

**N3 (LOW).**
- In the assembled `result.mechanism`, `treatment[t]` must hold ones at nodes 2 and later, and the regimen and level labels must both be filled, because `_cumulative_with_unbounded` multiplies every node under every label.
- The signature defaults to `n_folds=10`, while the source and `G50.in_sample` are in sample. Default to 1, or state the choice.
- `_variant_roadmap` returns F5 for every longitudinal functional (study.py:3706). Its change for the X62 rows needs a line.
- `long_row`'s `engine` is a `str` today.

**Verdict: ready after N1 and N2.** The N3 items can be settled in the PR.
