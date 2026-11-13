# X91 part F: implementation review of `SurvivalDRTMLE`

Reviewed 2026-11-10 on cleverly-tmle `claude/project-thread-9h4v0k` (`git diff origin/main...HEAD`),
against `X91-F-design.md` rev 2.1 (sections 1-9) and `X91-sources.md` 6a-6a.4. The four eq. (9)
departures and the per-branch form of check 5 are taken as settled. I found no mathematical reason
to doubt them. The per-branch identity is also what the estimator needs: the targeted fit solves
$P_n D_A = P_n D_R = 0$, so in the g-wrong branch $P_0(D_A + D_R) = O(\lVert\hat h - h_0\rVert)$
is absorbed by the empirical process and does not have to sit inside the identity.

How I checked:
- `pytest -q tests/unit/test_survival_drtmle.py tests/unit/test_kernel_smoother.py`: 54 passed in 9 s.
- Mutation runs: each mutation was monkeypatched in a scratch script, then the test file was rerun.
- The finite law in `tests/survival_drift_law.py` was reused for one new remainder check.
- A small simulation: n = 8000, 4 seeds, truth by Monte Carlo with 2e6 draws.

Scripts: `/tmp/claude-0/-home-user/26855295-e998-5545-aeb6-1f462fe95998/scratchpad/{arm,sim2,mut,mut2,mut3,p1}.py`.

## Verified correct

These need no change:
- **Index map.** The container-to-source map of section 3: `paper_view` column m is node m + 1,
  `eligible_censoring` column m is $J_m$, `at_risk[:, t-1]` is $I_t$, and `_State.retention` gives
  $G(t) = \prod_{m<t}$ with no shift.
- **Reduction families.** Outcomes, indices and rows match 4.2, with $e_A$ and $q$ both on
  $S(\tau)$, which is $C_h(0)$.
- **Product ranges.** The forward-product ranges in `fit_coefficients` (drift.py:489-523) equal the
  ratios eq. (9) prints:
  - $H_A$: `u[0..t-1]`, `v[1..t-1]`;
  - $H_R(k)$: `v[k:]` is $m = k+1..t-1$ and `u[k:]` is $m = k..t-1$;
  - $H_L$ first sum: b over $k+1..t-1$, d over $k..t-1$;
  - $e_A$ term: $D_0(t) B_0(t-1)$.
- **Weights and scores.** The $H_R$ weight $\pi_k/(\pi_{k+1}\pi_t)$ equals
  $G(k)/(g_A G(k+1) G(t))$. Z, the EIF, the three scores, the signs and the risk sign flip are
  right. The risk difference is the rowwise arm difference.
- **Loop and cross-fitting.** All three submodels are fitted from one state. Reductions are fitted
  once, from the out-of-fold initial fits. ε is fitted on the full sample. The stop rule is the
  source's.
- **Replay refusals.** RMST, truncation curve and simulated confounding are refused. The only
  `_refit_bound` caller is `longitudinal_truncation_curve`.
- **Estimated censoring, end to end.** With estimated censoring and correct g models, the
  simulation bias is within about 1.5 SE (first column of the HIGH table).

## HIGH

### H1. Declared censoring with an estimated $g_A$ builds $H_A$ at the wrong arm, and the estimate is biased

**Where:**
- `drift.py:210-216`: `paper_view` sets `g_r[:, m] = 1 - mechanism.censoring[m][label]` at a declared
  node, and that array is the same observed-arm retention for every label (`fit_mechanism` hands one
  declared array to every plan).
- `drift.py:581`: $H_A$ is computed on every row.
- `drift.py:691`: submodel (14) is fitted on every row.
- `drift.py:803`: $D_A = -H_A(A - g_A)$ on every row.
- Design section 6 says "every term that divides by G carries $1\{A = a\}$". $H_A$ does not. It
  divides by $g_A G(t)$, and its $e_L$, $u$, $v$ fits are evaluated at the $C_g(t)$ of rows with
  $A \ne a$.

**Failure:**
- **Population check.** I used the h-wrong finite law with the censoring declared at the truth and
  $g_A$ estimated, so the curve keeps only $D_A$. I computed $\beta - P_0 D_A$ with $H_A$ built
  from the arm-a $G$, then from the observed-arm $G$ the engine uses.
  - Arm-a $G$: $\beta - P_0 D_A$ is zero to machine precision for every δ.
  - Observed-arm $G$: it is -0.062 at δ = 0.1, and the ratio $r(\delta)/r(\delta/2)$ is about 1.0.
    The term does not vanish as δ → 0, because $D_A$ is not mean zero at the true $g_A$.
- **Simulation.** Retention depends on A (+1.5 on the logit) and is declared through
  `censoring_probabilities=` at the received arm; $h$ is misspecified. Bias against the truth:

| seed | drift, censoring estimated (a1, a0) | drift, censoring declared (a1, a0, SE a0) | hazard LTMLE, censoring declared (a1, a0) |
| --- | --- | --- | --- |
| 0 | 0.007, 0.006 | 0.076, **0.057**, 0.023 | 0.006, 0.016 |
| 1 | 0.015, 0.004 | 0.017, **0.055**, 0.032 | 0.015, 0.001 |
| 2 | -0.012, 0.002 | 0.008, **0.044**, 0.013 | -0.009, 0.001 |
| 3 | -0.003, 0.007 | 0.008, **0.050**, 0.028 | 0.000, 0.013 |

  The SE is also inflated. Hazard LTMLE with the same declaration is fine, because its EIF reads
  $G$ only on rows with A = a.

**Affected rows of 4.5a:** row "estimated $g_A$, all censoring declared" (audit rows 5 and 6), and
any partial declaration with $g_A$ estimated. No test covers them: both declared-censoring tests
also declare $g_A$, and the observed-arm test that section 6 promises is missing.

**Fix:**
- **Short term.** Refuse an estimated treatment mechanism together with any declared censoring node
  (`implementation_gap`). The message should say that $H_A$ needs each unit's retention under the
  arm it did not receive.
- **Or, to support it:** let `censoring_probabilities=` take per-arm columns (grid time → {level:
  column}) and build `g_r` at the arm.
- **Either way:**
  - correct design section 6;
  - add the population check above as a test. Run with arm-dependent declared retention, it must
    give zero for $\beta - P_0 D_A$, and the observed-arm $G$ must fail it.

## MEDIUM

### M1. The held-factor masks of 4.5a have no witness: three guards can be deleted and every test passes

Each mutation below was run against the whole of `test_survival_drtmle.py`, and 47 of 47 tests
passed:
- `drift.py:796-798`: drop the `if view.held_censoring[m]: continue` in `corrected_curve`, so
  $D_R$ also sums declared nodes;
- `drift.py:378-379`: stop zeroing $e_R(k)$ at a declared node;
- `drift.py:392-393`: stop zeroing $e_A$ when $g_A$ is declared.

**Why they pass:**
- In the sampled data the only held node is node 1. There $R_0 \equiv 0$ and $g_R(0) = 0$, so its
  term is exactly zero.
- `test_partial_censoring_declaration_sums_estimated_nodes_only` checks only record labels
  (`censoring_terms`, `curve_terms`).
- `test_declared_treatment_and_censoring_are_held` checks only labels and that ε is zero.

**Design check 9 items not implemented:**
- the curve's $D_R$ equals the hand sum over node 3, and summing every node moves $\hat\sigma$ by
  more than 1e-6 relative;
- the zeroed $e$'s are exactly zero and $H_L \equiv 0$ in row 2;
- row 2's identity $P_0 D(\tilde\eta) + (\tilde\theta - \theta_0) = 0$ to 1e-12 with population
  reductions;
- the n = 500 fluctuation mutation.

**Fix:** implement those items. Read the curve's $D_R$ on a sample with a declared node that has
real censoring (grid time 1, node 2), and assert both the hand sum and the change in $\hat\sigma$.

### M2. Check 10 is vacuous: the product floor never binds in its sample

`test_floors_keep_the_covariates_finite` (`test_survival_drtmle.py:696`) asserts only convergence
and finite curves. On its sample (seed 8, sparse) I printed `denominator_hits`: B, D and q are all
0 for both arms. Setting `drift.DENOMINATOR_FLOOR = 0.0` passes the whole file.

**Fix:** build a sample that drives a $d$ or $b$ fit to one in some index region (for example a
covariate region where every arm row is censored at one node). Assert `denominator_hits > 0`, and
assert that the run without the floor returns a non-finite estimate or fails Newton, as design
check 10 says.

### M3. The order map (check 2) has no independent witness

- `test_paper_view_relabels_the_container` compares `view.eligible` and `view.censored` with
  `eligible_censoring(sampled)`, the helper `paper_view` itself calls (drift.py:217).
- Its inclusion check `at_risk[:, 1:] <= eligible[:, 1:]` still passes if `eligible` is shifted one
  node earlier.
- `test_retention_index_is_the_container_cumulative` compares `pi` with the same cumprod formula,
  then shows that a shifted array differs. That is not a mutation control: it never runs the engine
  with the shift.
- Missing from the design:
  - the same law encoded through `TimeToEvent` and through a wide panel with censoring at node
    m + 1;
  - the mutation $G(t) \to G_{t-1}$ failing $P_0 D(P_0) = 0$ by more than 1e-3.

The simulation above with estimated censoring is weak evidence that the map is right. A
deterministic test should pin it.

**Fix:** add the panel-versus-`TimeToEvent` equality. Also add an exact-law test that builds the
`PaperView` through `paper_view` from a container whose atoms carry the finite law's weights, and
check $P_0 D(\eta_0) = 0$. A shifted map must fail it.

### M4. A Newton failure is reported as a normal fit

`drift.py:1027-1041` and `drift.py:1307`. When `_logistic_epsilon` returns NaN, `fluctuate_once`
keeps the old state and the loop breaks. The result is still built from the previous iterate, with
status `influence_curve` and a Wald interval. The only signals are:
- a `ConvergenceWarning` that says "Raise max_iter", the wrong advice;
- `HazardFit.failure = "max_iter_reached"`, wrong for this case;
- a NaN row in `record.epsilon`.

**Fix:**
- Record a distinct failure (`"newton_failed"`) and say so in the warning.
- Consider setting `converged=False` with a status or refusal, so a curve from a half-targeted
  state does not carry the drift-corrected label silently.

## LOW

### L1. The exact-law checks cannot see which index a regression conditions on

In both branch laws every $C_g(t)$ is a function of s, and so is every $C_h(k)$, so every index
has the same level sets. Moving the b and d fits to $C_h(k+1)$ leaves the h-branch and g-branch
ratios unchanged to every digit. Only the split law reacts, through the $e_A$ term.

- **What pins the index choices today:** check 6. It caught the b/d, $e_R$ and $e_L$ index
  mutations. But check 6 is a mirror written from the same formula by the same author.
- **The m = 0 factor of U:** it is never exercised. $g_R(0) \equiv 0$ in every law and sample, and
  `u_from_1` changes nothing.

Suggest one exact law whose hazard indices separate across k, as a witness that the source's
$C_h(k)$ subscripts (6a.3) are right. Or state in the test docstring that check 6 alone pins the
indices.

### L2. Broken math in the module docstring

The module docstring is `r"""` (drift.py:1), but lines 37-42 write `\\sum`, `\\{`, `\\hat`,
`\\tau`. In a raw string these stay as double backslashes, and LaTeX renders `\\` as a line break.
Use single backslashes there, as lines 5-15 do.

### L3. Comparing two `DriftRecord`s raises

`DriftRecord` is a frozen dataclass with `epsilon` an ndarray (drift.py:860), so
`record == copy.deepcopy(record)` raises `ValueError: truth value ... ambiguous` (verified).
`LongitudinalResult.drift` is a compared field, so comparing two results also raises.

**Fix:** store `epsilon` as a tuple of tuples, or use `field(compare=False)`.

### L4. Numpydoc

- `SurvivalDRTMLE`'s `# numpydoc ignore=PR01,PR02` (drift.py:1400) hides parameters that can be
  documented (`survival_model`, `targeting`, `simultaneous`, the refused keywords). CLAUDE.md keeps
  that form for findings nobody can fix. Document them in one entry each, or a short "accepted only
  at their default" list, and drop PR01.
- `PaperView.n` and `PaperView.n_times` (drift.py:153-159) have no docstrings.
- `tests/survival_drift_law.py:39` writes `at_risk, events, eligible, censored : numpy.ndarray`,
  one comma-named parameter. It is outside the Sphinx build, but it breaks the house form.

### L5. Kernel fallbacks

`_kernel.py:187`: `ratio = sums[1] / max(sums[0], 1e-300)` returns 0 where the kernel mass
underflows, in a gap wider than about 37 bandwidths. That is not the convex combination the
docstring claims. It is harmless for $e_R$ and $e_L$; for $q$ it lands on the floor.

`_kernel.py:120-125`: in the leave-one-out error, `weight * ratio` with weight 0 and ratio NaN gives
NaN. A row sitting exactly on a grid node then scores as the worst fit, though its other bin plays
no part.

**Fix:** carry the nearest non-empty grid value, and use `np.where(weight > 0, weight * ratio, 0)`.

### L6. Unused $q$ fit and coarse hit counts

`drift.py:500-502` fits $q$ and counts its hits even when $e_A \equiv 0$ (declared $g_A$), so
`denominator_hits["q"]` reports floor hits on an unused quantity. Fit $q$ only when $e_A$ is live.

Hits are also counted per function, not per function and node as design 4.4 says.

### L7. `max_iter` silently rewritten in `methods.py`

`methods.py` (the new branch of `DRTMLEMethod.estimator_kwargs`): a user who sets
`Targeting(max_iter=<the default>)` on purpose gets 200. Compare against an unset sentinel instead.

### L8. Unhashable design

`study.py` (`TimeToEvent.__post_init__`) stores `censoring_probabilities` as a dict, so
`hash(TimeToEvent(..., censoring_probabilities=...))` raises `TypeError`. `causes` already does the
same, but `treatment_probabilities` is normalised to pairs. Store the new field as sorted pairs for
consistency.

### L9. A worse Newton step is accepted

`_logistic_epsilon` (drift.py:645-651) accepts the trial after 40 failed halvings, even when the
log-likelihood fell. It then exits on the tiny step as if converged. Return NaN, or keep `beta`, on
a failed line search.

### L10. Weak tests

- `test_reductions_are_fitted_once` is close to tautological: smoother calls and records are
  appended in the same cache-miss branch. Assert instead that the count per (arm, horizon) is the
  closed-form count and does not depend on `n_iter`.
- `test_design_refusals` covers only the binary-treatment refusal. Of the section 1 table, nothing
  tests these at the engine:
  - eliminate, causes, Separable, a rule or policy, a dose, weights, a panel;
  - `n_multiplier`, `node_bounds`, `msm`, `step_bound`, `iterate`, `pseudo_learner`,
    `update_order`.

  I spot-checked causes, rule, `n_multiplier` and `pseudo_learner`: each refuses correctly.

### L11. The $e_A$ outcome is not floored

The $e_A$ outcome $(A - \hat g_A)/\hat g_A$ (drift.py:394) divides by $\hat g_A$, which is clipped
only at 1 - alpha = 5e-4, not at `g_bounds[0]`. Outcomes can reach 2000. This is consistent with
the letter of 4.2, but it is out of line with the positivity floor of 4.4. Floor at
`g_bounds[0]` or record it.

### L12. Estimator state between two hooks

`_pending` is held on the estimator between `_hazard_block` and `_finish` (drift.py:1813, 1838), so
two fits cannot run concurrently on one instance. Return the records through the block instead, if
`_HazardBlock` can carry them.

## Response (code commit 837b2adc)

- H1 fixed by refusal: `DECLARED_CENSORING_REFUSAL` in `drift_design_refusal` (estimator and
  `available_methods()` agree) when any censoring node is declared and the treatment is not.
  Per-arm declared retention columns are a later extension (X62). Test
  `test_declared_censoring_with_an_estimated_treatment_is_refused`.
- M1: witnesses added (`test_curve_sums_d_r_over_estimated_nodes_only` with the sigma
  mutation, `test_declared_factors_zero_their_residual_regressions`,
  `test_every_g_declared_leaves_h_l_identically_zero`); deleting the D_R skip or the e_R guard
  now fails a test. Row 2 exactness and the fluctuation mutation stay with the study's
  `known_*` cells.
- M2: `test_product_floor_binds_and_keeps_the_fit_finite` forces exact-zero products through
  the `regress` hook; floor 0 then fails.
- M3: `test_time_to_event_and_wide_panel_give_the_same_fit` (two constructions agree). The
  G(t) -> G(t-1) mutation is not added; check 6 pins the retention products.
- M4: non-finite epsilon raises a recordable `LongitudinalError`.
- L2, L3 (eq=False), L4, L9 fixed. L1 noted (check 6 carries the index choice). L5, L6, L8,
  L10-L12 left as is; L7 kept (DRTMLEMethod's default max_iter of 20 maps to the source's
  uncapped loop, approximated by 200).
