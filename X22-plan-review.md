# X22 / X33 plan review

Reviewer: plan reviewer (opus, high effort), 2026-10-07. Plan: `X22-plan.md` revision 1 with the
orchestrator decisions of 2026-10-07 (split accepted, Q2 accepted, Q12 accepted).

Baseline read: `cleverly-tmle-beta-x22` at `d7727727` (origin/main), `cleverly-tmle-beta-x13` at
`60a978bd` (carries X12), comparator sources in the plans folder, and the pinned images printed
live (`cleverly-tmle3-reference:ed72f8a`, `cleverly-drtmle-reference:538a3a2`).

## Verified as stated

| claim | evidence |
| --- | --- |
| tmle3 `initialize` defaults, `check_convergence` (`scaled_var` = `sqrt(var(IC)/n)/min(log n,10)`, `sample_size` = `1/n`, `n = length(unique(id))`, `all(abs(ED) <= thr)`), `update` (update_best after each non-converged step and once after the loop, then `set_best`; initial fit never a candidate), `update_best` (strict `<` on `sqrt(sum(ED^2))`, so first of ties), `fit_submodel` (Brent on `[0, delta_epsilon]`, or `delta_epsilon` itself), `bound(initial, 0.005)`, `collapse_covariates` | printed from the pinned image |
| tmle3 constrained-step risk is the **unweighted** `mean(loss)` | same print; the plan's weighted loss is a natural extension that equals tmle3 at unit weights. State it |
| roadmap correction 1: the shipped rule is `max_j |P_n S_j| / mean(|w h_j|) <= tol`, not variance-scaled | `fluctuation/_score.py:71-86`, `iterative.py:578-584` |
| roadmap correction 2: lmtp trims the per-node matrix at one pooled quantile, zeros included, then takes the row cumprod | `_x12_lmtp_src/R/density_ratios.R:21,61`, `utils.R:41-42`, `eif.R:8-15` |
| the Markov window table for `k = 0, 1` (treatment `W, A_{t-k-1}, L_{t-k}, ..., A_{t-1}, L_t`; outcome via `history("L", t+1)`) | hand-traced through `R/Vars.R` `parents_A`/`parents_L` |
| drtmle `stratify=TRUE`: per-arm fit on `trainA == a & include`, design `W` only, predicted on every validation row | `drtmle:::estimateQ` printed from the pinned image |
| ctmle patience counter (strict `>`, reset on `<=`, stop at `count >= patience`), `best_k = max(which(score == min))` | `_x16_ctmle_src/functions_discrete.R:626-650` |
| Hoffman et al. (2024) quote | `_x12_hoffman2024_arxiv.txt:895-899` |
| X12 `node_ratio` excludes censoring | `longitudinal/sequential.py:1706-1730` on X13 |

## Findings

### 1. High. The plan claims "(a), (b), (c) unchanged", but `score_check` fails these fits and the coverage bound is stated wrongly

Evidence:

- `validation/score.py:95,98-140`: `score_check` passes a score at most `1e-3 * se / sqrt(n)`.
  For a TSM with `se = 0.02` at `n = 1000`, that bar is `6.3e-7`. `scaled_var` stops at up to
  `sd/(sqrt(n) * log n)`, about `2.9e-3`. `sample_size` stops at `1/n = 1e-3`. So every fit that
  stops on a new rule fails the check: the one-step walk, a bounded step, and an alternation inner
  solve. `TMLEResult.summary()` then prints the failing verdict (`estimators/base.py:1646-1656`):
  "an interval whose score equation is unsolved ... the theory does not license". The status still
  reads `influence_curve`. The user sees two contradictory statements on one fit.
- Section 1.2 says the estimate "moves by at most 0.1 SE" with coverage "at least 0.9489". That
  holds only at `n_u >= 22,026`. The bound is `c = 1/min(log n_u, 10)` SE per score column:

  | n_u | c | single-column coverage bound | two arm columns, sqrt(2) c |
  | ---: | ---: | ---: | ---: |
  | 50 | 0.256 | 0.9425 | 0.9349 |
  | 100 | 0.217 | 0.9446 | 0.9391 |
  | 500 | 0.161 | 0.9470 | 0.9441 |
  | 1000 | 0.145 | 0.9476 | 0.9452 |
  | 22026 | 0.100 | 0.9489 | 0.9477 |

  For a contrast, the column residuals add: `|g . r| <= c * sum_j |g_j| se_j`. Arm columns have
  disjoint support, so a two-arm contrast is bounded by `sqrt(2) c`. Columns that share support,
  for example MSM columns, have no bound relative to the contrast's SE.
- `sample_size` is `o(n^{-1/2})`: `r/se <= 1/(n se)`, which tends to zero. That ratio is
  `1/(sigma sqrt n)`, which depends on the outcome's units. For a rare binary outcome or a narrow
  `span`, `sigma` is small. At `n = 100` the residual can then reach about one SE. Section 1.2 does
  not discuss `sample_size` at all.
- The package's own position (`estimators/targeting.py:173-200`) is that an `O` residual differs
  from an `o` residual, and that `score_check` decides "whether the fit is entitled to a Wald
  interval".

Required plan change: replace the 1.2 row for (a)-(c) with the per-`n` table and the per-column
scope. Then state what the result reports. Recommended route (D-a below): keep `influence_curve`.
For each estimand, `score_check` and `summary()` print the realised standardised residual
`b = |mean IC_est| / se` and the implied lower bound `Phi(1.96 - b) - Phi(-1.96 - b)`, in a pinned
line. The line names the active stopping rule in place of the generic "unsolved" sentence. The
estimand row already computes `mean IC`, so this needs no new quantity. Add a test that pins the
line on a `scaled_var` one-step fit. Docs state the table. Alternative: make `scaled_var` fits
non-inferential. That route loses tmle3 parity for the interval, but it is the more conservative
choice.

### 2. High. `replay_committed` cannot run the checks that 1.3 and 3.1.3 specify

Evidence: `tests/canonical/replay_committed.py` on X13 (lines 78-103 and 137-157). `replay` has
no `--rtol` and no `--ref`. It compares only against the committed `replicates.csv.gz`, by
absolute difference, and exits 0 only when `worst == 0.0`. Its own docstring records a
cross-platform drift of 1.7e-15 in committed rows. So `replay` exits 1 on a correct change.
"`--rtol 0` against `origin/main`" is not a mode of the tool. Also, `solve_fluctuation` sits on
every path, so "every touched study" means every registered study.

Required plan change:

1. Extend the tool. Add a relative `--rtol` to `replay`. Add an A/B mode: run `replay` in an
   `origin/main` worktree and on the branch with the same seeds, then compare the row frames bit
   for bit. Or state that the A3 hex-pin script is the A/B instrument.
2. Declare an explicit study list, one study per engine: canonical TMLE, ATT through `tmle3`,
   DRTMLE, a CTMLE selector, OAT, canonical LTMLE, LTMLE survival, cross-fitted LTMLE, SDR (X4),
   X14 hazard, an MTP or shift study, and an F1 policy study. Give the replicate count.
3. Record the exit codes in the progress file.

### 3. High. Study gate arithmetic: the plan names the wrong interval and gets the failure probabilities wrong

Evidence: `tests/studies/evidence/performance.py:191-194` and `property_verdicts.py:494-499`.
The framework uses a 99% Clopper-Pearson interval, not Wilson. A positive cell passes when its
lower limit is at or above the floor. A control cell passes when its upper limit is below the
floor. The default floor is 0.90 (`registry.py:41`). Computed for R = 2000:

| floor | true coverage | probability that one cell fails |
| --- | --- | --- |
| 0.925 | 0.950 | 0.025 (the plan says 0.005) |
| 0.925 | 0.945 | 0.175 |
| 0.925 | 0.940 | 0.513 |
| 0.90 | 0.935 | 0.0009 |
| 0.90 | 0.930 | 0.014 |

C1 and C2 gate 10 estimand cells. At floor 0.925, P(at least one red) is about 22% even at exact
nominal coverage. That is near certain at the 0.94 to 0.945 that rare-event TMLE usually shows.
The n-selection probe uses R = 200, whose SE is 0.016, so it cannot tell 0.94 from 0.95. The
probe is also a data-dependent design choice. If it shares the run's seed stream, it selects on
the first 200 replicates of the run.

X1 power at floor 0.925 (Clopper-Pearson upper limit below 0.925):

| true X1 coverage | power |
| --- | --- |
| 0.89 | 0.998 |
| 0.90 | 0.918 |
| 0.91 | 0.449 |

Required plan change:

- Use the framework floor of 0.90, or recompute every number for the floor the plan keeps.
- Size n in the pre-run design test from the exact law: events per node, C-cell SEs, and X1 bias
  in SE units (see finding 4). Do not size n from the probe.
- The X1 sizing must reach power of at least 0.99 on the Clopper-Pearson rule. At floor 0.90 this
  needs true X1 coverage at or below about 0.865, which may require a tighter invalid bound than
  `0.5 * min m_5`. The C-cell rule pushes n down, which is where X1 power is weakest.
- Probe seeds must be disjoint from the run's seeds.

### 4. High. The invalid-bounds control X1 cannot solve its score, so the plan's own failure rule fails the run

Evidence: with `u_5 < m_5` everywhere, `Ytilde = Y/u_5` among the node-5 followers has a mean
above 1. The quasi-binomial log-likelihood is concave, with second derivative `-p(1-p)` for any
`y`, but it has no maximiser. The score `sum H (Ytilde - p)` stays positive for every epsilon.
`_newton_logistic` then drives epsilon upward until the line search, the 50-step cap or
`max_iter` stops it. `_classify` reports `separation_suspected` or `max_iter_reached`
(`iterative.py:621-648`). Every X1 replicate is unconverged. Section 3.4's failure rule ("more than
1 per cent unconverged fails the run") then fails the run. Section 2.10.2 ("accept any real y")
omits the condition that a root exists only when the needed mean lies inside `[l, u]`.

Required plan change:

- Exempt X1 from the convergence rule, and declare that it reports unconverged fits by design.
- Compute X1's exact-law bias at the boundary limit: `Q*_5 = u_5` on followers. That limit gives
  the power of finding 3.
- Add a failure text that names a node bound that excludes the data, so the user does not read
  "separation". Pin it.
- State the root-existence condition in 2.10.

### 5. High. The W1 binding witness cannot pass as written

Evidence: the study's initial fit is the quasi-binomial GLM `l + (u - l) expit(x b)`. It is
strictly inside `(l, u)`. Clipping applies only to other learners. The share of predictions at
`u_t` is therefore 0 in every replicate, so W1 fails by construction. With `u = 1.5 * max m_t`,
the unbounded fit also rarely exceeds `u` at `n = 1000`.

Required plan change: redefine W1 as follows. On the same draw, the unbounded fit (C3) exceeds
`u_t` on some node-`t` follower in at least half the replicates. The bounded and unbounded
estimates also differ by more than a named absolute floor. The design test computes the expected
exceedance rate. If that rate is too low, tighten the valid bound, for example to `1.1 * max`,
while it still holds the truth.

### 6. High. The survtmle conventions in `survtmle_pooled.json` and P1 do not match LTMLE

Evidence:

- (a) `iterated_mean_estimate.R:70-81` fits each iterated mean on **every at-risk row of both
  arms**, with `trt` as a term. LTMLE fits on regimen followers with `W` only. With
  `glm.ftime = "trt + W1 + W2"` the two models differ, so the 1e-5 tolerance cannot hold. X13 used
  `trt*(W1 + W2)`, which equals per-arm fits (`X13-plan.md:415`).
- (b) `censoring_estimate.R:75-76` drops event rows before `t0` and censored-at-`t0` rows from the
  censoring fit. Lines 113-124 then predict at `t - 1` and set `g_dC = 1` at `t = 1`. With a
  numeric `t`, the pooled cleverly column must carry survtmle's **fit-row** `t` at the matching
  cleverly node, or the model's time slope is evaluated off by one. X13 sidestepped this with
  per-node indicators.
- (c) P1's "glm" is not specified.

Required plan change: use `glm.ftime = "trt*(W1 + W2)"` in the fixture and in P1. State the
grid-time mapping and the row-inclusion mapping. Test them first with X13's per-node indicator
equality, then with the linear-`t` pooled model. Probe the tolerance in A4 before writing it.

### 7. Medium. (h) The pinned identification text states the wrong condition for the main use of `Wg`

Evidence: `E[I(A=a) Y / g(a | Wg)] = E[E[Y | A=a, Wg]]`. This equals `psi` when
`A ⊥ W\Wg | Wg` **or** when `E[Y | A, W]` does not depend on `W\Wg` given `(A, Wg)`. The second
case covers instruments: the omitted covariates affect `A` but not `Y`. Excluding instruments is
the standard reason to declare `Wg`, as in ctmle's `Wg` and the C-TMLE literature. For that use,
the plan's text "A is independent of {W minus Wg} given {Wg}" states an assumption that is false.
In addition, the fit stays consistent through the full-`W` outcome regression. With a correct
`Q`, the curve `D(Q0, g_Wg)` is a valid IC and the interval holds. This matters because X18 (j)
then gives a single-candidate discrete C-TMLE with candidate `Wg` the `influence_curve` status.

Required plan change: pin a disjunctive text, for example: "the treatment mechanism conditions on
{Wg} only. The fit is consistent when the outcome regression is consistent, or when {W minus Wg}
holds no confounder given {Wg}: either A does not depend on them given {Wg}, or the outcome
regression does not depend on them given A and {Wg}." For a C-TMLE selector fit, state only that
the candidate pool is `Wg`, because collaborative selection never assumes a correct `g`.

### 8. Medium. (e) Markov order: what the restriction is, and what happens when it is false

Answer to the brief's question:

- A Markov order is a **statistical-model restriction** on the observed law. It is not a causal
  identification assumption. The estimand stays `E[Y^d]`. Identification still needs sequential
  exchangeability, positivity and consistency given the full history.
- A false restriction does not change the estimand. It makes the nuisance fits converge to window
  projections, so the estimator is generally **inconsistent** for `E[Y^d]` and converges to a
  quantity with no causal reading.
- The restriction can fail for one nuisance family only. Suppose a trial assigns treatment from
  the window: the mechanisms are then correct and the fit stays consistent through `g`, even when
  the outcome window is wrong. The converse holds too. The interval needs both families right.
- When the restriction holds, the shipped EIF is a valid IC. It is not necessarily efficient in
  the restricted model, whose EIF is a projection.

The pinned text "A wrong restriction misspecifies both and the interval does not cover" is
therefore inaccurate.

Required plan change: reword the pinned text along these lines. Place it in the identification
summary as a labelled "statistical-model restriction", not as an identification assumption. Keep
the status unchanged, as the plan does. That is consistent with how the package treats parametric
learners.

### 9. Medium. (e) The window covers only rule plans

Evidence: the shipped outcome design depends on the plan. `outcome_design`
(`sequential.py:1223-1275` on X13) adds policy-node arm blocks, continuous-dose columns and
`arm=` prediction designs. The mechanisms are evaluated at regimen assignments through
`history_design(time, treatment=plan.values, include_current=...)`, at `sequential.py:854-937`
and 996. The 2.8 table covers only `covariate_history` and the observed-arm `history_design`.
Under a static rule, the outcome window's `A` blocks are constant among followers.
`history_design`'s docstring says that a standardised GLM zeroes such a column, but an
unpenalised IRLS learner becomes singular. lmtp regresses on all at-risk rows, not on followers
(`tmle.R:34-41`). So the `history` fixture checks the column set only.

Required plan change: specify the window at every design call site: rule, policy, MTP, X19 tilt,
SDR, and X14 hazard (or refuse X14 hazard with a message). State the learner contract for
constant blocks, or drop constant blocks among followers. State that the comparator parity covers
column sets only.

### 10. Medium. (d) Composition with `g_bounds`, the zero set, and the status record

Evidence and required plan change:

1. The shipped clever covariate is `num / bound(cum, lower, upper)` (`sequential.py:322-347` and
   1471-1510). The plan's `min(trimmed, num/lower)` ignores `upper`. Use
   `min(trimmed cumulative ratio, shipped bounded value)`. That expression reduces to the shipped
   value when no trim binds, for any `(lower, upper)`. Update the R3 test.
2. lmtp zeroes entry `(i, t)` from **node t alone**: `followed` on `A_t`, `obs = C_t` and
   `at_risk(t)` (`density_ratios.R:55-61`). A unit that deviated at `s < t` and follows at `t`
   has a positive entry. If "does not follow" in 2.9.1 means "has not followed through t", the
   pooled quantile differs from lmtp's. Specify node-`t` following.
3. Make the R fixture test step 1 against lmtp. Route the supplied matrix through
   `check_supplied_density_ratios` (`tests/canonical/lmtp_crossfit_adapter.R:27-60`), which
   compares the supplied zero pattern with `cf_density_ratios`. Without it, step 1 is tested only
   by hand.
4. `StatusRecord` has six fields (`_inference_status.py:110-160`). The plan pins four. Pin
   `assessment_note` and `bootstrap_note` as well. Re-check the precedence after X15 through X32
   add their statuses.

### 11. Medium. The plan body was not rewritten for the split

Evidence: the plan places X33 work in the X22 PR:

- 2.0 and B1 put `ratio_trim`, `node_bounds`, `hazard_pooling`, `_POINT_LONGITUDINAL_ONLY` and
  R-d2 there.
- Section F adds F30 without naming which PR adds it.
- Q1 says the two PRs touch disjoint modules. In fact (a)-(c) change the LTMLE and SDR per-node
  solves and the X14 hazard walk (2.4, B2).

So X22 changes longitudinal code. It needs `longitudinal-tmle.md` text for (a)-(c), and its pins
and replay must include longitudinal studies.

Required plan change: split every list (fields, SHORTCUTS, refusals, docs, pins, replay list,
roadmap edits) into an X22 part and an X33 part. F30, `trimmed_ratio_plugin` and the
point-longitudinal-only list belong to X33. X33's A3 takes new hex pins on the post-X22 main.

### 12. Medium. (c) with the default `stopping="relative"` may never converge

Evidence: each bounded step resolves `t*` only to about `1.5e-8 + sqrt(eps) * |t|`. The ratio of
`max_j |P_n S_j|` to `mean(|w h_j|)` then plateaus well above `1e-10`. So with the default rule,
`step_bound` fits may always warn and report an unconverged fit, and (a) then picks an
unconverged iterate. The tmle3 runner pairs `constrain_step` with `sample_size`
(`run_tmle3.R:26-33`).

Required plan change: in A4, measure on the tmle3 fixture whether `relative` is reachable. If it
is not, decide before B3. Either document and pin the behaviour, or refuse `step_bound` together
with `relative` and name `stopping="sample_size"` as the route. Limit-refusal policy favours the
first.

### 13. Medium. Pairing margins "from the smoke's measured gap" amount to setting the margin from the observed result

Evidence: section 3.4 sizing and D10. A margin fitted to a measured gap is close to "buying a pass
with margins" (brief; red-cell policy).

Required plan change: declare the framework's default paired margins (`registry.py:58-62`) a
priori. Use the smoke only to check feasibility. If the smoke shows that a convention gap exceeds
the default, record D10 as a declared difference and route the P-cell under `reporting` before
the declaration. Do not widen the margin.

### 14. Medium. The bit-identity evidence in CI is weaker than 3.1 implies

Evidence: the committed literal pins in `test_option_defaults.py` are captured in the same PR, so
they guard only later changes. `fit(option=default) == fit()` is a tautology for value defaults.
Literal pins of lbfgs-fitted learners can differ by more than 1e-12 across platforms.

Required plan change:

- Record the A3 merge-base SHA and the baseline JSON hash in the progress file. That local
  evidence is the bit-identity proof.
- Restrict the committed literal subset to deterministic nuisances: closed-form GLM, saturated
  means and known mechanisms.
- Call the equality test a plumbing check for SHORTCUTS.

### 15. Low. A1 "check `shrink_probabilities` at `alpha=1`" is impossible

`utils/bounds.py:71-72` raises when `alpha` is outside `(0.5, 1)`. The runner's assertion that
`bound(., 0.005)` never binds already puts `Q` in `[0.005, 0.995]`. On that range the default
`alpha = 0.9995` shrink is the identity. Use the default `alpha` in the fixture.

### 16. Low. (b) "changes only converged, failure, n_iter and the warning" overstates

Suppose the shrink binds after step 1. The default rule then iterates again, and a looser rule
stops after one step, so the estimate moves. Reword the sentence to "usually".

### 17. Low. (a) One-step best can differ from last on exact ties

`one_step.py:112` rejects only increases, so steps of equal norm are accepted. Under first-of-ties,
"best" can then pick an earlier iterate. Either pin "ties take the last iterate" on the one-step
path, or state the rule and test it on a strictly decreasing fixture.

### 18. Low. (g) ctmle scores whole batches

Each `while` iteration scores every new term of one clever covariate. The counter loop keeps
scoring the rest of the batch after `DONE`, and `best_k` ranges over all scored positions
(`functions_discrete.R:600-650`). cleverly stops at the trigger position. Declare this as a
difference, or transcribe the batches. Choose the fixture so that the trigger falls at a batch
end, and say so.

### 19. Low. Citation

Benkeser et al. (2018) state the equal efficiency bound in **Section 3**
(`_x13_benkeser2018.txt:190`). The asymptotic equivalence appears in Section 5 (line 262), not
Section 4. Correct 1.2 (i).

### 20. Low (optional). D4 can be removed for the mean group

For the TSM, the full IC `w h (Y - Q*) + Q*_a(W) - psi_a` is available in the loop. Use it there
and keep the score column elsewhere. That gives exact tmle3 parity for `scaled_var` on the
fixture.

### 21. Low. (i) Bounds definition

- Define `u_t` as 1.5 times the maximum over `(a, W, horizon in {3, 5})` of the **at-risk**
  iterated mean at node `t`. survtmle bounds the at-risk regression
  (`iterated_mean_estimate.R:127-147`).
- P2 bounds the hazard. An iterated-mean bound is valid on the hazard scale but never binds, so
  give P2 its own hazard-scale valid bounds.

## Split boundary and ordering

- X22 after X32, and X33 after X22, are both correct. X33's bounded fluctuation must honour X22's
  stopping rules. X33's pins must be re-taken on the post-X22 main.
- The boundary is right as to scope: (a)-(c) and (f)-(h) without a study, and (d), (e), (i), (j)
  with the study. The plan text still has to implement it (finding 11).

## Decisions for the orchestrator

| id | question | recommendation |
| --- | --- | --- |
| D-a | how fits under `scaled_var` or `sample_size` report against `score_check` (finding 1) | keep `influence_curve`; print the realised standardised residual and the implied coverage bound per estimand, in a pinned line that names the rule; docs carry the per-`n` table. The alternative is non-inferential `scaled_var` |
| D-b | coverage floor of the `survival-node-bounds` study | 0.90, the framework default, with n and the X1 bound sized in the design test (findings 3 and 4) |
| D-c | `step_bound` with `stopping="relative"` | measure in A4; if the relative rule is unreachable, pin the warning and document `stopping="sample_size"`. Refuse only if the orchestrator prefers |
| D-d | (h) text | the disjunctive condition of finding 7 |
| D-e | (e) wording | a statistical-model restriction, with the one-family-suffices statement of finding 8 |
