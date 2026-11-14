# X103 implementation review

Verdict: **merge after fixes** (fix the blocker and the two majors; the blocker fix is local and
the witnesses already in place cover the rest).

Reviewed: `git diff 619ce112...HEAD` on `claude/project-thread-oa3wlu` (HEAD `53ea1557`), against
plan rev 2. Read only; scratch probes ran against copies under `/tmp/claude-0/x103-review/`
(deleted after the review).

Counts: 1 blocker, 2 major, 7 minor, 1 nit.

## Verified, no finding

- Tests run: `test_balance_over_time.py`, `test_plotting_balance_time.py`,
  `test_plotting_result_matrix.py`, `test_sweep_coverage.py`, `test_estimator_contract.py`,
  `test_summary_coverage.py`, `test_documentation_api.py`: 810 passed. `test_documentation_prose.py`,
  `test_summary_contract.py`, `test_documentation_runtime.py`, `test_documentation_links.py`:
  only the 12 known `survival_continuous:*` failures.
- Check 7 (matrix and sweep): the 19 `"X103"` cells became `draws`, the two MTP-censored cells carry
  the continuous-node DataError text, no `"X103"` cell is left, no exemption and no `KINDS` entry
  added. Refusal texts 1, 3, 4, 6 and 7 match the plan word for word; refusal 2 is unchanged.
- Check 8 (engine neutrality): `fit_continuous_survival` run on the branch and with main's
  `engine.py` swapped in gives bit-identical `psi`, `std_error` and influence-curve sums (compared
  as float hex) for every estimate. The field is computed from arrays already in memory, uses no
  RNG, and has one constructor (`engine.py:898`).
- Risk sets and strata (longitudinal): confounding rows at `A_t` are `uncensored_through(t-1) &
  event_free_through(t-1)` with a treatment code, strata `Ā_{t-1}`; feedback rows at risk before
  `t`, strata `Ā_{s-1}`, covariates `L_t` only, one treatment factor; censoring strata `Ā_t`. On
  `fit_hazard_multinode` node 2 has 435 at risk and 98 uncensored units with an earlier event, and
  no row counts them. Held designs read node 1 only. Treatment codes index the
  `treatment_observed` columns, as `_categorical_node` fits them (`sequential.py:2265`).
- Eliminated causes: the censoring row reads `retained` with `censoring_factor_observed`, the
  competing row reads the composite `uncensored` with `competing_observed` among those that passed
  the censoring node, prefix composite; test 4b's mutation fails as designed.
- Continuous time: status-known set, `followed` read from `retention_before[arm, i, k]`, events
  before `t_k` read `retention_at_time`, floor on `π Ŝ_c`; the engine reads
  `retention_before[A, i, searchsorted(grid, T, "left")]`, i.e. `Ŝ_c(T̃^-)` on the same side as the
  targets.
- Witnesses 2, 3, 4, 5a, 5b, 10a to 10c: thresholds and mutations as the plan sized them.
- Python 3.11 to 3.13 and numpy 2: `np.unique(..., return_inverse=True)` is reshaped; seeds use
  `default_rng`. Compatibility rules: no migration code. numpydoc forms correct.

## Findings

### B1 (blocker). The censoring and feedback weights bound a different product from the plan and the technical reference, and the censoring diagnostic then reports imbalance under the true model

`src/cleverly/sensitivity/balance_time.py:933` bounds `prefix_g · prefix_c · own`, `:967` bounds
`prefix_g · prefix_c · factor · own`, and `:888` bounds `g_s · prefix_c(later)`. The plan (section
2, "Which rows, which weights") and `docs/technical-reference/longitudinal-tmle.md` (the table
under "Covariate balance over time") bound only the prefix: censoring
`1 / (bound(Π_{s≤t} g_s Π_{s<t} c_s) · p(C_t))`, feedback `1 / (g_s · bound(Π_{u<t} c_u))`. `own`
for a censored row is `1 − c_t`, often small, so the clip lands on exactly the rows the contrast
needs.

Input that fails: law L′ of the test module (`_law_l(50_000, 20261114, strong_dropout=True)`),
the true mechanism, censoring row at node 1, covariate `L1`, weighted SMD:

| bounds | code | plan's form |
| --- | --- | --- |
| (0.01, 1), the default | 0.094 | 0.000 |
| (0.05, 1) | 0.352 | 0.000 |

Feedback `(A1, L2)` (truth 0.726): 0.723 vs 0.717 at the default, 0.761 vs 0.720 at 0.05. So with
correct models and the default bound the censoring row sits at the 0.1 threshold, and the doc's
formula does not describe the number. The witnesses run with `_OPEN = (1e-9, 1)` and the hand test
asserts only the observed group of the censoring row, so no test sees this.

Pattern search: the three lines above are every instance. `:857` (confounding) bounds the fit's own
cumulative prefix and is correct; `continuous_cells` floors `π Ŝ_c`, which is the fit's
convention, and its per-arm censoring row floors `Ŝ_c` alone; no instance there.

Smallest fix: bound the prefix and multiply the own factor outside, at `:933` `1/(bounded(prefix_g
* prefix_c, risk) * own)`, at `:967` `1/(bounded(prefix_g * prefix_c * factor, passed) * own)`, at
`:888` `1/(g[:, node-1] * bounded(prefix_c(later), rows))`. Add a control: the law L′ censoring
witness at `g_bounds=(0.05, 1)` with `|SMD| < 0.1` (the current code gives 0.35), and in
`test_hand_computed_cells` assert the censored group's weighted mean under the 0.2 bound.

### M1 (major). The panels view merges comparisons that share a node: half the averages are dropped and dots of two contrasts share one row

`src/cleverly/plotting/_balance_time.py:415-417` keys the history averages by `(exposure_node,
covariate_node, covariate)`, and `cell` (`:436`) selects rows by node alone. A
three-arm node (two contrasts at one node) or an eliminated-cause fit (`"censoring at t"` and
`"eliminated causes at t"` at one node) collides. `fit_hazard_mtp`, `view="panels"`,
`"confounding"`: 4 history averages, 2 diamonds drawn; `fit_eliminated`, `"censoring"`: 10
averages, 5 diamonds, and each diamond is the last-written contrast's average beside dots of both.
`hazard_mtp` is one of the matrix's `draws` cells the plan names; the structural test runs the
longitudinal fixture only, which has one contrast per node.

Smallest fix: key both the groups and the cells by `(exposure, contrast)` as well (one panel row
per exposure and contrast, as the summary view already does at `:201-204`), and add the
`fit_hazard_mtp` and eliminated cases to `test_the_panels_draw_each_stratum_signed_and_each_average`.

### M2 (major). Test 10d does not pin the engine field it documents

`tests/unit/test_balance_over_time.py:577-595` checks only `retention_at_time[beyond] >=
retention_before[..., -1]` and the range `(0, 1]`, and skips when an observed time equals the last
target. A mutation that reads `retention` (inclusive of the jump at `T̃`, i.e. `Ŝ_c(T̃)` instead of
`Ŝ_c(T̃^-)`) at `engine.py:802` passes the test (run on a copy). A flipped arm fails it. The plan's
test 10d asks for equality at each unit's own grid index and received arm, and for an RNG-neutrality
check; neither is there. The side is what the continuous status-known identity depends on.

Smallest fix: fit with target times equal to observed times (or pick units whose `T̃` equals a
target) and assert `retention_at_time[i] == retention_before[A_i, i, k]` to 1e-12 for those units;
add the same-seed estimate equality the plan names.

### m1 (minor). Multi-arm summaries do not pool the non-reference arms

Plan section 2 (Table 2, footnote c): the first summary pools over the non-reference arms within
`(h, τ, k)`, with person-time summed over all levels. `averages`
(`balance_time.py:480-545`) keys by `contrast`/`levels`, so a three-arm node never pools and its
`N` counts two arms. Fix: add the pooled level, or record the deviation in the plan and the
technical reference.

### m2 (minor). Strata with an undefined SMD are not counted in `dropped`

Plan section 2: such a stratum "is counted in `dropped`". `_cells` counts only strata with an
empty arm (`balance_time.py:646`). Fix: count them, or drop the sentence from the plan.

### m3 (minor). The technical reference claims a large-n witness for the retention prefix

`docs/technical-reference/longitudinal-tmle.md:2028` lists "the retention prefix" among the
factors checked at large n with a mutation. The plan says pre-exposure factors carry no witness by
design, and the module docstring agrees; only the hand test pins it. Fix: say the hand test pins
the prefix.

### m4 (minor). The technical reference names the exposure `eliminated <cause> at t`; the code writes `eliminated causes at t`

`docs/technical-reference/longitudinal-tmle.md:2014` against `balance_time.py:978`. Fix the doc.

### m5 (minor). `title=False` and the label options are ignored on a fit over time

`src/cleverly/plotting/_weights.py:782` passes `title or None`, so `title=False` draws the default
title, which contradicts `balance`'s own docstring; `subtitle=`, `xlabel=` and the other label
arguments are not passed to `draw`. Fix: pass them through, or refuse a non-default value on a fit
over time.

### m6 (minor). Tests 6, 8, 9 and 11 are thinner than the plan

Test 6 asserts a tautology (`difference_weighted == mean_group_weighted - mean_rest_weighted`) and
not the stabilized-versus-unstabilized equality of cell means; test 8 does not assert that units
with an earlier event are excluded (the mask is currently redundant with the treatment code and
the censoring indicator, so its removal changes no row, only `dropped`); test 9 asserts only that
some censoring node has rows, not every one; test 11 has no mixed-node refusal. Fix: one assertion
each.

### m7 (minor). `BalanceOverTime` has no `Examples` section

Plan section 4, "Docstring examples", names both `BalanceOverTime` and the longitudinal path of
`covariate_balance`; only the latter has one (`balance.py:465-491`). It is not on
`EXAMPLE_TARGETS`, so no test requires it. Fix: add the short example, or drop it from the plan.

### n1 (nit). User-guide wording

`docs/user-guide/results-assessment.md`, the feedback paragraph: "A difference there means the
treatment changed the covariate" holds for the weighted column under correct weights; the
unweighted column also carries confounding. One line there exceeds 100 characters.
