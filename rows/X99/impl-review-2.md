# X99 implementation review 2 (PR 2 of plan section 8: the pre-node stage)

**Verdict: merge after fixes.**

Counts: blocker 0, major 4, minor 6, nit 5.

Scope reviewed: `git diff 38180c13..b4582910`, 15 files. fd71bfaa, the origin/main merge, is read
only to check that the findings still hold on the merged head. Plan rev 6.2: sections 2.4-2.7,
3.4, 4 (B8, B11 pre-node, B13, B18, B19, M9-M19) and 8. Implementer decisions: progress.md,
2026-11-30 entries 1-15. Draft body: `pr-body-2.md`.

## What I ran

All runs used `PYTHONPATH=src` and `-n 2` (another pytest was holding 3 workers), and none edited
the working tree.

- `test_blip_projection_prefix.py`, `test_blip_projection_stack.py`,
  `test_blip_projection_refusals.py`, `test_blip_subpanel.py`: **80 passed** (44 s).
- `test_blip_projection_exact.py`, `tests/e2e/test_blip_projection.py`: **37 passed**.
- `test_capability_row_sweep.py`, `test_sweep_coverage.py`, `test_assessment_contract.py` and
  `test_blip_projection_record.py`, filtered with `-k blip`: **41 passed**. This includes the new
  `blip_projection_censored` kind.
- In-memory mutations. A pytest plugin in the scratchpad recompiled one function's source with
  one anchored edit at configure time, as `_source_mutation.mutate` does. I ran the prefix, stack
  and e2e modules against each mutation. When a mutation hit a function that a test mutates
  itself (M11 and M15 mutate `target_prefix`), I deselected that test, because its anchor no
  longer resolves.

| mutation | what fails |
| --- | --- |
| stage-B curve residual on the untargeted `initial[s]` instead of `targeted[s]` (`_prefix.py:522`) | **only** `test_m16_..._at_the_right_retention`, and only incidentally: that mutation control's expected number changes. No non-mutation test fails. See M1 |
| the first curve term `R_1 - mean` on `initial[0]` (`_prefix.py:517`) | the same: only the M16 control |
| κ dropped from the post-node part of the curve (`blip.py` `post[rows] = ...`) | B2 on Q, B19 |
| stage-B pseudo-outcome carried from the untargeted fold-0 target instead of $F_n$ (`_prefix.py:471`) | M14's exact test and the pooled-score test |
| stage-B loss weight without $w^{obs}$ | B1 on Q, B19 |

Under branch (ii) (`WRONG_REGRESSIONS`, stage-B ε = 0.26), the largest $|P_n\,\mathrm{IC}|$ over
the coefficients is 2.5e-12 on the shipped code and **0.0134** under the first mutation.

## Verified, no finding

**Check 1: stage B against the plan's derivation.** I traced it against plan 2.4, 2.5 and 2.6.

- **The retention.** `fit_prefix_retention` fits each node $s \le t-1$ through the shipped
  `_retention_factor`:
  - The rows are those at risk before $s$: uncensored and event-free through $s-1$.
  - The design is `history_design(s, include_current=True)`, which includes $A_s$, as the
    shipped mechanism does.
  - The factors are cross-fitted on the outer split. A declared or tilted retention is composed
    as in `fit_mechanism`.
  - The cumulative product is bounded below by `g_bounds[0]`.
  - `through(s)` returns $\hat{\bar\pi}_s$, and `through(0) = 1`.
- **The initial fits.** `_fold_regressions` regresses fold $k$'s own
  $F^{(k)} = $ `_targets(..., fold_first[k])` down from $t-1$ to 1.
  - Node $s$ fits on `train & C̄_s = 1`, reads `full_history_design(s, include_current=True)`
    with the weights $w^{obs}$, and predicts every row.
  - The node above it is regressed clipped into $[0, 1]$.
  - Stitching takes fold $k$'s prediction on fold $k$'s rows.
  - No retention and no targeted value enter. In sample, the entry is the untargeted stage-A value
    (`cell.steps[0].initial` through `scaler.unscale_levels`).
- **The pooled targeting.** At each $s$ from $t-1$ down to 1:
  - The pseudo-outcome is $R^*_{s+1}$, scaled. It starts at $F_n$ (`full(targeted)`).
  - The initial is the stitched $R^0_s$, scaled and clipped into $[\delta, 1-\delta]$.
  - The fit is on the rows with $\bar C_s = 1$, with design `kron(I_q, 1_n)` (one ε per active
    component) and loss weight $w^{obs}/\hat{\bar\pi}_s$.
  - The update is kept on the rows with $\bar C_{s-1} = 1$ and carried down.
  - The targeted values stay inside the padded range, so each later pseudo-outcome lies in
    $[0, 1]$.
- **The pre-node curve.** It is $(R^*_1 - P_n w R^*_1) + \sum_s \bar C_s/\hat{\bar\pi}_s (R^*_{s+1} - R^*_s)$,
  with $R^*_t = F_n$, which is plan 2.4's $D_{pre}$ at the right index. M11 is its witness, and the
  weights' mean of one makes the first term $P_n w$-centred.
- **Assembly** (`_read_node`):
  - $b$ and $M$ are read from the stage-B means in `_components` order: $b$ by level, then
    `vech` by `triu_indices`.
  - $D_{pre}(F_\beta) = D_{pre}(b) - D_{pre}(\mathrm{vech}\,M)\beta$ through `_unvech`.
  - The post-node part is $\kappa w\varphi(D^a - D^r)$ on the rows at $t$, where
    $\kappa = 1/\hat{\bar\pi}_{t-1}$ (`through(node.time - 1)`).
  - Both parts are multiplied row-wise by the full panel's $w^{obs}$, then by $M^{-1}$. This
    matches the boxed curve.
  - The post-node residuals from `cell_terms` carry no observation weight, as PR 1 established.
- **κ reaches only the loss and the curve.** κ enters `_fit_node` only through the working-model
  weight `weight * kappa`. PR 1 showed that this weight reaches only the stacked fluctuation
  loss and the rank check. M18 shows that putting it into the learners' weights breaks fold
  purity, and the M14 tests show that it is in the loss.
- **Fold purity.** Stage A is PR 1's. Stage B:
  - The fold-$k$ initial fits read fold $k$'s training rows, plus the $2q$ range scalars (see m2).
  - The retention is out of fold.
  - The stage-B learners get the full panel's weights, which are not renormalised per node.
  - B13 passes at 1e-12, its controls M18 and M19 each break it, and the change it makes provably
    reaches the fit.
- **Constant components (decision 2).** For a component constant at $c$, every residual is zero
  and $R_1 - P_n w R_1 = c - c\,\overline{w} = 0$, because the weights have mean one. A zero curve
  is exact.

**Check 3: tests.** Every mutation in the PR fails for the reason it names:
- M9 equals the law module's complete-case projection to 1e-9, with its floor inline.
- M10, M11 and M13 assert gaps over 1e-3 at a support point.
- M14 and M15 equal the law module's gaps to 1e-8.
- M16 equals the recomputed curve gap to rtol 1e-8 and the wrong-π B1 gap to 1e-8.
- M18 and M19 break purity by more than 1e-6.
- The pooled-score test solves the brentq fold-local alternative independently and shows that
  it misses by more than 1e-4.

The law module imports nothing from `cleverly`. Its `prefix_stage` re-derives the stage from the
plan, and its Markov window agrees with the shipped one to 1e-8, which the M16 tests show.

**Refusals.** The PR 1 refusal is removed from `blip.py`, its test, `scope-and-refusals.md` and
the technical page. No other mention of it remains in `src/` or in `docs/` outside the verdict row
(M3).

## Implementer decisions

| # | decision | verdict |
| --- | --- | --- |
| 1 | stage-B regressions on the scaled components as real-valued targets; the prediction is stored unclipped; the next node regresses it clipped to [0, 1] | **accept.** Storing it unclipped is what makes `clipped_shares` measurable, and the targeting clips before the logit as the plan says. But the range now reaches the initial fits (m2) |
| 2 | a component constant over the rows at risk is neither regressed nor fluctuated, and has a zero curve | **accept.** It is exact (above) |
| 3 | the reference projection α under pre-node censoring is the κ-weighted IPCW point value | **accept.** It is a point value with no interval (plan question 1), but it is consistent only when $\hat\pi$ is right. Document this (m5) |
| 4 | the private `_prefix_always` class flag for B8 | **accept.** Same precedent as `_frozen_folds`. See n2 |
| 5 | `_inner_q_bounds` | **accept.** A declared `q_bounds` passes through. A binomial fit keeps its scale. In sample, a continuous outcome reads the full panel's range. A cross-fitted continuous outcome without `q_bounds` refuses in the inner LTMLE as shipped |
| 6 | the retention on the shipped windowed `history_design`; only the stage-B regressions are unwindowed | **accept.** This is the shipped mechanism, and plan 2.5 step 4 names it. The order-1 window is then the user's declaration about the censoring mechanism, and B19 places its wrong-π leg on the window. The technical page should say that `markov_order` windows the retention and not stage B (see M2's wording) |
| 7 | B19/M16 gaps recomputed with the shipped window (0.0016, 9.01) | **accept.** The shipped order-1 window at $s = 3$ keeps $A_1$ (`A_{s-2..s}`), so plan B19's "(W, L2, L3, A2, A3)" is a plan error. The implementation reproduces the law module's numbers to 1e-8. Amend plan B19's numbers |
| 8 | the `_CellMeans` exact cell-mean learner for Mk4 in place of saturated GLMs | **accept.** It is the saturated MLE of both families, used only as an oracle. An unseen cell falls back to the overall mean, which never arises on Mk4's full support (B1 and B2 hold to 1e-9 and 1e-10). The plan's 1e-10 curve tolerance is kept, not loosened |
| 9 | M13 as the post-node part scaled by $n_t/n$; M9 by patching `_censored_before` | **accept.** M9 reproduces the complete-case projection exactly, which is the plan's definition. M13 is the plan's mutation. See n5 for the likelier version of that bug |
| 10 | B11 both-wrong: the pre-node remainder identity and its halving rate, with stage A exact; the closed-form $\mathcal R_{post} + \mathcal R_\times$ not built | **accept as not hiding a first-order term**, with m1. Every single-nuisance direction has its own exactness test: $\hat\pi_{<t}$ (B11 (i)), $\hat R$ (B11 (ii)), stage-A $\bar Q$ with $\hat\pi$ and $\lambda$ right (M14's exact test), and stage-A $\lambda$ with $\bar Q$ right (exact by construction; PR 1's post-node branches). A term that is linear in one error and nonzero only when a second error is present is a product term. So the untested pieces, $\mathcal R_\times = E^\ast[(\bar\pi_0/\hat{\bar\pi} - 1)w\varphi(\gamma_0 - \gamma^*_n)]$ and $\mathcal R_{post}$ under a wrong κ, are second order. The plan's B11 text and section 8 say the closed form is built, so either build it (it is cheap, m1) or amend the plan |
| 11 | the unpadded-clip control with a gaussian saturated pseudo learner | **accept.** An unpadded scaled target reaches 0 and 1 exactly, where the logistic MLE does not exist. The cell-mean regression is the same fit |
| 12 | B8/B11/B18/B19 in `test_blip_projection_prefix.py` | **accept.** Amend plan section 4's module list. The module imports no study code, so it needs no tier entry |
| 13 | `nuisance_report` becomes `{"stage_a", "pre_node"}`; `score_report` gains `stage`; `support_report` gains `smallest_retention` | **accept the shape change**: no compatibility is kept, and `_blip_item` is updated. **The content falls short of plan section 6 (M4)** |
| 14 | sweep kind `blip_projection_censored`; the e2e fit is censored | **accept** |
| 15 | no support-label change for stage B's in-sample fits (X129/X130 Donsker gate not implemented) | **accept.** The gate belongs to those rows. The support key already records `pre_node_censoring` |

## Findings

### M1 (major): the stage-B curve has no witness at a nonzero stage-B fluctuation

`tests/unit/test_blip_projection_prefix.py:315-323` (B11 (ii)), `:418-424` (M14 exact) and
`src/cleverly/longitudinal/_prefix.py:515-523`.

- **What fails to be seen.** Every check of the stage-B curve (B2 on Q, B18, B19) runs at oracle
  stage-B regressions. There ε = 0 and $R^* = R^0$, so a curve built on the initial instead of the
  targeted values is invisible.
- **The evidence.** With the residual or the first term taken on `initial` (table above), every
  non-mutation test passes. Only M16's control fails, by accident.
- **Why it matters.** At a real fit, ε is never zero, so this bug would give every censored fit a
  curve with nonzero mean: 0.0134 on Q under branch (ii), against 2.5e-12 shipped. CLAUDE.md
  ("Exact-law checks are blind to terms that vanish at the truth") requires a nonzero witness,
  and impl review 1's m1 found the same gap in stage A.
- **Fix.**
  - In the B11 (ii) test and in the M14 exact test, assert
    `max |sum(IC)| / n < 1e-10` for every coefficient.
  - Assert that every stage-B score is under `tol` there.
  - Add the control: the residual on `initial[node - 1]` must push that sum above 1e-3.

### M2 (major): the remainder and the rate condition the intervals rest on omit the pre-node part

`docs/technical-reference/blip-projections.md:199-204`, referenced by the coverage statement at
`:9-13`.

- **What the page says.** The influence-curve section gives only the after-node remainder ("After
  the node the remainder is the shipped product ... They need that remainder to be
  $o_P(n^{-1/2})$ at each node"). The coverage sentence points to that section for "the rate
  condition".
- **What the theory says.** With censoring before $t$, plan 2.6 gives two more terms:
  - $\mathcal R_{pre}$: the retention error times the stage-B regression error.
  - $\mathcal R_\times$: the retention error times the stage-A blip error.
- **Plan 2.6's caveat is absent.** A correctly specified parametric $\hat\pi$ with a stage-B
  library whose limit misses $R_0$ leaves an $O_P(n^{-1/2})$ term that the reported curve omits.
- **Effect.** The interval's conditions are understated exactly where this PR adds the stage. That
  is the M1 pattern of review 1.
- **Fix.** Add a paragraph after `:200`:
  - The pre-node remainder and the cross term are products of the retention error with the
    stage-B and stage-A regression errors.
  - The interval also needs these to be $o_P(n^{-1/2})$.
  - A consistent parametric retention does not excuse an inconsistent stage-B library, because
    the curve then omits the $\hat\pi$ estimation term.
  - `markov_order` windows the retention model, which is then assumed Markov, but not the stage-B
    regressions (decision 6).

  Also say "the conditions after and before the node" at `:11-12`.

### M3 (major): the natural-extension verdict row still says that censoring before a node refuses

`docs/technical-reference/natural-extension-verdicts.md:82` (row (av) at b4582910; row (aw) at
fd71bfaa, line 83).

- **The stale claim.** The "missing" column reads "censoring before a declared node, survival,
  competing-risk and repeated outcomes refuse as `implementation_gap`". After this PR, that is
  false for censoring.
- **The missing step.** Plan 2.7's step "the chain rule for the pre-node stage (a composition with
  the censoring-only g-formula)" is absent from the steps column.
- **Why `docs_impact` passed.** `tests/docs_map.py:532-541` lists neither this page nor its own
  area's `see`.
- **Fix.**
  - Drop "censoring before a declared node" from the missing column.
  - Add the chain-rule step.
  - Add `TR + "natural-extension-verdicts.md"` to the blip area's `see` so that later parts
    (PR 3) are prompted.

### M4 (major): the assessment never reads the pre-node learners; the plan's nuisance content is missing

- **The gap against the plan.** Plan section 6, row nuisance_models, asks for "the stage-A learner
  diagnostics and the stage-B regression diagnostics". `nuisance_report`
  (`src/cleverly/longitudinal/blip.py:1797-1839`) reports clipped shares, the regressed names and
  the retention kind. It reports neither of these:
  - `PrefixFit.learner_diagnostics`, the stage-B regressions.
  - `PrefixRetention.diagnostics`, the retention fits, which no report surfaces at all.
- **The interpreter.** `_blip_item` (`src/cleverly/assessment.py:5748-5770`) interprets only
  `"stage_a"` for nuisance_models and only `"diagnostics"` for support. Its docstring says the
  pre-node record "is reported and not read". So:
  - A retention that hits the `g_bounds` floor (`smallest_retention`) never moves the support
    row.
  - A failed or degenerate stage-B or retention learner never moves the nuisance row.
- **Why it matters.** Under X129 (plan 2.6) the stage-B rate condition is the user's to check with
  these tools.
- **Fix.**
  - Add `"retention_learners"` and `"regression_learners"`, the `SuperLearnerDiagnostics` per $s$,
    to each `pre_node` record.
  - Have `_blip_item` run the nuisance interpreter over them as further candidates.
  - Have the support item mark `smallest_retention <= g_bounds[0]` as the LTMLE support
    interpreter marks a cumulative probability at its bound.
  - Extend `test_the_reports_carry_the_pre_node_stage` and the technical page's assessment table.

### Minor

- **m1. The both-wrong remainder with stage A wrong is not checked** (decision 10).
  `tests/unit/test_blip_projection_prefix.py:360-399`.
  - No first-order term hides there (see the decision table), but nothing checks the
    $\mathcal R_\times$ identity or the quadratic rate when the retention and stage A are both
    wrong.
  - The fit is ready to hand: `_Perturbed` retention + `_ShiftedW()` outcome + saturated stage B.
    The law module already has `m14_gap`'s stage-A solve, from which
    $\mathcal R_\times = E^\ast[(\bar\pi_0/\hat{\bar\pi} - 1)w\varphi(\gamma_0 - \gamma^*_n)]$
    follows.
  - Fix: assert error $= M^{-1}(\mathcal R_{pre} + \mathcal R_\times)$ to 1e-9, and the halving
    ratio. Otherwise amend plan B11 and section 8 to record the deferral, and keep the technical
    page's B11 row as worded.
- **m2. The scaling range reaches the fold-wise initial fits** (decision 1).
  - Where. `_prefix.py:420-423` computes `lower` and `span` over $F_n$ and every fold's
    $F^{(k)}$ on all rows at risk. `_fold_regressions` (`:323`, `:347`) regresses the *scaled*
    target and clips the carried prediction to $[0, 1]$ in those units.
  - Effect. Fold $k$'s initial fit is then a function of its training rows and of $2q$ scalars
    that read held-out rows. This holds whenever the learner is not affine-equivariant in its
    target (lasso at a fixed penalty, a clipped Super Learner) or the carry-down clip binds.
  - The premise this breaks. Plan 2.6 says the range "does not touch the unscaled initial fits
    that B13 compares". B13 passes only because the GLM is affine-equivariant and the clip does
    not bind on Q.
  - The argument still goes through as a fixed-dimension index, but the premise changed silently.
  - Fix: regress the unscaled component (the learner is already `task="regression"`), clip the
    carried prediction to fold $k$'s own training range of $F^{(k)}$, and scale only inside
    the targeting. Otherwise state the index argument for the initial fits in plan 2.6 and on
    the technical page.
- **m3. The stage-B gram is inverted unchecked.** `blip.py:539`, `:547`.
  - $M_n$ comes from separately targeted `vech` components and is passed to `np.linalg.solve`
    with no rank or conditioning check.
  - The refusal row "$M_t$ singular on the rows at $t$" (`scope-and-refusals.md`) is enforced on
    the sub-panel's κ-weighted design inside the MSM, not on the matrix actually inverted.
  - Fix: apply the shipped rank rule (`check_projection_rank`'s tolerance) to the stage-B gram,
    refuse as `invalid_declaration` naming the node, and add a B16 case.
- **m4. B13's uniform-weight leg is missing.** `test_blip_projection_stack.py:252-263`.
  - Plan B13 runs purity twice: with uniform $w^{obs}$ and any learner, and with non-uniform
    $w^{obs}$ and unpenalised GLMs. Only the second is built, on law Q's probability weights.
  - Fix: add the uniform leg on an expanded or `make_longitudinal` censored panel with a
    penalised (non-GLM) pseudo learner. Together with m2's fix, that leg would also witness the
    range.
- **m5. The reference projection under pre-node censoring is undocumented** (decision 3).
  `docs/technical-reference/blip-projections.md:119-121` says $\alpha_t$ is a point value computed
  "on the sub-panel rows". With censoring before $t$, it is the κ-weighted (IPCW) projection,
  consistent only when the retention is right. Fix: one sentence there, and in the
  `reference_projection` field doc.
- **m6. Plan section 7's `nuisance-learners.md` item is not done.**
  - `docs/technical-reference/nuisance-learners.md:47` lists the earlier-node pseudo-outcome
    regression and the censoring learner without the blip roles.
  - Neither of these blip roles is listed: `pseudo_learner` fitting the stage-B components as
    real-valued targets with no package clip, and `censoring_learner` (falling back to
    `treatment_learner`) fitting the full-panel retention before the node.
  - Fix: add the row. Then remove this page from the waivers, or check that docs_impact lists it.

### Nit

- **n1.** M14, M15 and M16 assert their law floors in separate tests (`:405`, `:446`, `:606`).
  Under `--dist loadgroup` the order is not guaranteed. Assert the floor inline in each mutation
  test as well (the gaps are cached), as M9 does.
- **n2.** `_always` (`test_blip_projection_prefix.py:269-275`) sets
  `BlipProjection._prefix_always` on the class by hand. Use `monkeypatch.setattr`.
- **n3.** `blip-projections.md:211` is one 146-column prose line; wrap it. The page's example
  (`:26`) still uses `censoring=False`, and it could now show a censored fit.
- **n4.** The halving check (`:394-399`) reads one β coefficient with a 1e-6 floor. Also assert
  the ratio of `stage.means - prevented`, which is the quantity the identity is about.
- **n5.** M13 scales by $n_t/n$. The likelier regression is reading the sub-panel's renormalised
  `sub.weights` in place of `data.weights[rows]` in the bracket (PR 1's code did that). Add it as
  a second B18 control.

## Remediation

| finding | resolution |
| --- | --- |
| M1 | The B11 (ii) test now also asserts a stage-B fluctuation above 1e-3, every stage-B score converged and under `tol`, and `max |P_n IC| < 1e-10` over the coefficients. Its value is 2.5e-12. The M14 exact test asserts the same. New `test_the_stage_b_curve_on_the_untargeted_values_has_a_nonzero_mean` is parametrized over the two mutations of the table: the residual on `initial[node - 1]`, and the first term on `initial[0]`. Each pushes the mean above 1e-3 |
| M2 | `blip-projections.md`, after the after-node remainder: a paragraph on the pre-node remainder and the cross term as products of the retention error with the stage-B and stage-A errors. It says both must be $o_P(n^{-1/2})$, that a consistent parametric retention does not excuse a stage-B library that misses $R_0$ (the curve then omits the $\hat\pi$ term), and that `markov_order` windows the retention model but not stage B. Step 1 of the censoring section says the same of the window. The coverage sentence now reads "the rate conditions after and before the node" |
| M3 | Row (aw) of `natural-extension-verdicts.md`: censoring removed from the missing column, and the chain-rule step for the pre-node stage added. The conditions row (aw) adds ignorable censoring before the node with positive retention, and the rate condition after and before it. `tests/docs_map.py` adds the page to the blip area's `see` |
| M4 | Each `pre_node` record adds `retention_learners` (`PrefixRetention.diagnostics`) and `regression_learners` (`PrefixFit.learner_diagnostics`), per $s$. `_blip_item` adds a candidate per node with a pre-node stage. For support it warns when `smallest_retention` is at the `g_bounds` floor. For the nuisance models it warns on a failed Super Learner candidate or a non-finite ensemble risk; otherwise the row completes. New `test_the_assessment_reads_the_pre_node_stage` covers a fit with no warning, a floored retention (`g_bounds=(0.6, 1)`) and a Super Learner with an always-failing candidate. The assessment table is updated |
| m1 | Built. `test_b11_with_all_wrong_the_error_is_the_closed_form_remainder` perturbs the retention (`_Perturbed`, δ), the stage-B regressions (`_Perturbed`, δ) and stage A's last-node outcome fit (`_ShiftedW`, shift 1.5δ, slope 2δ); stage A's mechanisms are right, so $\mathcal R_{post} = 0$. It asserts the means' miss $= \mathcal R_{pre}(F_n) + \mathcal R_\times$ to 1e-9. $\mathcal R_{pre} = E[(\pi_0/\hat\pi - 1)(R_0(F_n) - R^*_1)]$ uses the law's regression of the fit's own $F_n$. $\mathcal R_\times = E^\ast[(\pi_0/\hat\pi - 1)w\varphi(\gamma_0 - \gamma^*_n)]$ acts on the $b$ block. It also asserts $\hat\beta - \beta_0 = M_n^{-1}(\Delta b - \Delta M\beta_0)$ to 1e-9, which is exact in $M_n$. The halving ratios are in [3.7, 4.3] for both β and the means (β at δ = 0.2: (−0.00198, 0.00015, 0.00118), ratios 3.91, 4.05, 4.05). The halving-only test it replaces is removed |
| m2 | Fixed in the code. Each fold's regressions scale by `padded_range` of $F^{(k)}$ over the fold's own training rows at risk; a component constant there is held at that constant. Predictions are carried clipped into that scale and returned unscaled. Only the targeting uses the pooled range. The fold scale has to stay: `pseudo_learner` falls back to `outcome_learner`, often a binomial GLM that refuses a target outside [0, 1], so regressing unscaled components failed 14 tests. In sample the fold range equals the law module's range, so `prefix_stage` is unchanged. Witnesses (lasso, since a ridge is linear in its target and blind to the scale): `test_b13_with_uniform_weights_the_pre_node_fold_fits_hold_for_a_penalised_learner` and `test_b13_a_held_out_extreme_leaves_the_fold_fits_of_a_penalised_learner`. On b4582910's code the first fails by 0.18 and the second by 1.90; both pass now |
| m3 | `_read_node` applies `check_projection_rank` to the stage-B gram and refuses as `invalid_declaration` naming the node. The B16 case `test_a_singular_pre_node_gram_is_refused_and_names_the_node` makes the stage's vech means rank one. The refusal row and the module notes say this refusal and the pinned cell are the two found after fits start |
| m4 | Added. `test_b13_with_uniform_weights_the_pre_node_fold_fits_hold_for_a_penalised_learner` uses the censored `make_longitudinal` panel and changes fold k's outcomes and node-1 censoring, with a lasso stage-B learner (see m2) |
| m5 | One sentence in step 3 of the estimator on `blip-projections.md`, and in the `reference_projection` field doc: with censoring before $t$ it is the $1/\hat{\bar\pi}_{t-1}$-weighted projection, consistent only when the retention is right |
| m6 | `nuisance-learners.md` gains a row for the pre-node stage: `censoring_learner` (falling back to the treatment learner) fits the retention; `pseudo_learner` (falling back to the outcome learner, then the default ensemble) fits each term scaled by its fold's range, unclipped by the package. `docs_impact` passes |
| n1 | M14, M15 and both M16 mutation tests assert their law floor inline |
| n2 | B8 sets `_prefix_always` with `monkeypatch.setattr`; `_always` is removed |
| n3 | The wrapped refusals line is fixed. The page's example now fits the censored panel (`censoring=["C1", "C2"]`, gaussian `pseudo_learner`) |
| n4 | The all-wrong test asserts the halving ratio of `stage.means - prevented` too, at its largest component |
| n5 | `test_m13_the_sub_panel_weights_in_the_post_node_curve_break_the_curve`: the post-node part reads `sub.weights` in place of `data.weights[rows]` |

Plan amendments for the coordinator: B19's M16 numbers under the shipped window (windowed wrong-π gap 0.0016, curve gap 9.01; the shipped order-1 window at s = 3 keeps A1); section 4's module list (B8, B11 pre-node, B13 stage B parts, B18, B19 in `test_blip_projection_prefix.py` and `test_blip_projection_stack.py`); plan 2.6's sentence that the range "does not touch the unscaled initial fits", now true by construction through the fold-own scale.
