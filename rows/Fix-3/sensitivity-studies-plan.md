# Fix-3 PR 3: the three sensitivity-limit studies under the shipped rule

Head examined: `esbraun/cleverly-tmle` `claude/fix3-pr3` at `adcbc8e7`. The audit records of these
studies were written at `1ef658e7`, whose code predates `6fb0dd94` (the sensitivity limits read
`interval_reference`). Their `neutral` verdicts therefore do not cover the new limits.

## Findings (smokes at head, about 20 CPU-seconds in all)

1. **The committed `std_error` is the bound's own SE.** For each end,
   `sqrt(influence_variance(curve +/- strength * psi_max_bias))` (from
   `omitted_variable.sensitivity_elements`) equals the committed `std_error` of primary replicate 0
   to within 2.2e-15 relative, on all 20 rows of ovb-limit-coverage. With that SE and the end's
   curve, `interval_reference(estimate, level=bounds.level, sided="one", psi=end, std_error=se,
   influence_curve=end_curve)` reproduces `bounds.ci_lower` and `bounds.ci_upper` exactly (difference
   0.0). The two-sided 95% read about the end equals `omitted_variable_bounds(..., level=0.975)`.
2. **At head the harnesses that back the SE out of the limit are wrong.** ovb-limit-coverage's
   `bound_values` now returns the shipped half-width over z_0.95. O1 `ate_lower` gives 0.029918
   where the committed value is 0.029602, and O1 `ey1_lower` gives 0.021569 where it is 0.021915.
   Only O4 (`identity`) still matches. Each end's scale: `ate`, CDE and contrast rows take
   `mover` (the estimate's own MOVER multiples); `ey1`, `ey_regime[coin]` and `ey_policy[+1]` take
   `range_logit`; the O4 MSM coefficients take `identity`. omitted-variable-bound-se (`linear`,
   `skew_t`) **raises on every key**: its own guard ("the rebuilt lower standard error of 'att' is
   not reported") rejects the backed-out SE. No fast test runs the harness, so this went unnoticed.
3. **marginal-bound-limit-coverage does not back out anything.** `end_values` reads
   `row.lower_std_error` and `row.upper_std_error`, which PR 3 leaves unchanged. SH2 replicate 0
   replays (SE 0.0106721985549794 against the committed …299). The rows are valid normal-rule rows
   at head. The shipped limits differ (SH2 `mover`: 0.018191 where the normal limit is 0.018286),
   and SH1 takes `skew_t`.
4. **The recorder logs nothing for these rows.** Inside `asymmetric_refit.logging()`, the
   ovb-limit-coverage and marginal keys log **0 entries**. `bound_limits` goes to
   `interval_reference`, which goes to `endpoint._interval_limits`, and none of the three hooks
   (`_wald_interval`, `_plugin_wald_test`, `delta.skew_widened_ci`) sees that path. Every row
   therefore matches `own`, at head as at `1ef658e7`.
5. **Range-logit rows are already settled exactly.** For the bounded-mean ends (O1 `ey1`,
   O3 `coin`, O5 `plus1`; bounds `(0, 1)`), `interval_audit.logit_interval(end, se)` equals the
   two-sided 95% `interval_reference` read about the end (difference 0.0). The committed `se` is the
   bound SE, so the committed `interval-audit-screen.csv` rows (all `neutral`) are the exact verdict
   for those groups. Only the `mover` and `skew_t` rows need the refit route.
6. `omitted-variable-bound-plugin-se` follows the same pattern. PR 3 already fixed its harness, so
   that its SE is the bound SE through a unit-SE `interval_reference`. But its audit records are
   also `own`, written at `1ef658e7`. Its rows are `mover`, so it rides along at small cost.
7. `tests/diagnostics/x26_crossfit_bias/run.py:143-145` backs the SE out the same way. It is not
   registered, and its committed `rows.csv.gz` and `reading.csv` predate PR 3 and stay valid. Fix
   the code and do not rerun it.

## 1. What each study measures, and which columns hold it

Each registered row interval is the two-sided 95% interval about one bound end, at that end's own
SE. That is the pair of one-sided limits at level 0.975, and the study's rule judges it. That rule
stays. The R_a ratios are per side, and the screen judges each corner, so each end's lower and
upper one-sided limit is judged on its own. The package's level-0.95 limit was never the row
interval, not even before PR 3. Gating it directly would be a new registered rule, which would need
a plan, a regeneration and new floors. This plan does not need one.

- **Replicate rows (schema unchanged):** `estimate` = the end; `std_error` = **the bound's own SE**,
  rebuilt as in finding 1 and never backed out; `ci_*` and `covered` = `estimate +/- z_0.975 *
  std_error`, the normal rule. These are the committed rows' columns and meaning, so the committed
  rows stay valid normal-rule rows.
- **Shipped and normal limits** go in the audit records (`scope.csv`, `refits.csv`, `settle.csv`:
  `scale`, `effective_df`, `acceleration`, `shipped_*`, `normal_*`), read at the row's alpha
  (`margins.alpha` = 0.05). `RECORD_COLUMNS` stays unchanged, because
  `test_every_committed_refit_record_names_a_scale…` requires it.
- `SensitivityBounds` exposes no SE. Adding `lower_std_error` and `upper_std_error`, as
  `MarginalSensitivityRow` has, would be a package change, and this plan does not need it.

## 2. Result-neutral harness edits; no regeneration up front

- `ovb_limit_coverage.bound_values` and `omitted_variable_bound.bound_standard_errors`: report the
  rebuilt SE. Guard: the one-sided `interval_reference` read at that SE and the end's curve must
  reproduce `ci_lower` and `ci_upper` to 1e-12·max(1, |limit|), and the fit must have one draw,
  or the harness raises `RuntimeError`. In `omitted_variable_bound`, invert the existing guard: the
  rebuilt SE is reported and checked against the limit. The `without_share_term` control is
  unchanged. marginal: no code change. x26: reuse `omitted_variable_bound_plugin`'s unit-SE reading.
- Update the `CONFIGURATION["primary_row"]` strings, the two evidence pages' "primary standard
  error" rows, and `tests/canonical/omitted_variable_bound/README.md`. On both evidence pages,
  state that the committed rows are normal-rule rows, judged under the shipped rule by the PR 3
  audit (link `asymmetric-audit-screen.csv`).
- `tests/canonical/provenance-revisions.md`: add one row each under "Study module edits after a run"
  for `tests/studies/ovb_limit_coverage.py` and `tests/studies/omitted_variable_bound.py`, with the
  recorded and current hashes. Judgement: result-neutral. The reported SE is the same quantity, the
  bound's influence SE, which the run read back off a limit that was then `end -/+ z_0.95 se`.
  Evidence: findings 1 and 2, and every head scope record replaying `ok` at 1e-9. Add rows under
  "Descriptive manifest text" for the two `configuration.primary_row` corrections.
- The row interval stays normal until a regeneration. Should a study ever move `@settled`, that
  regeneration also switches `ci_*` and `covered` to the shipped two-sided read. That edit is
  result-determining, and `properties.control_row` needs explicit limits for it.
- **No regeneration is unavoidable.** One is needed only for a study whose verdict moves
  `@settled`.

## 3. Extending the audit's capture and match (`asymmetric_refit.py`)

- `install()`: wrap `bound_limits` where the bounds call it (`cleverly.sensitivity.omitted_variable`
  and `.marginal` both bind the name at import, so patch both). The wrapper returns the original
  read unchanged and logs, under `_GUARD`, an entry built from the `IntervalReference`: `psi`,
  `std_error` = `plugin_se` = `read.std_error`, `scale` = `read.interval_scale`, `effective_df` =
  `read.df`, `acceleration`, `alpha` (two-sided: `2(1-level)` when `sided="one"`), `shipped_*` =
  `read.lower`/`read.upper`, `normal_*` = `psi -/+ (z(alpha)·se + margin)`, and `source="bound"`
  (in the log only). When the call's alpha is not `ROW_ALPHA = 0.05`, the wrapper also logs a
  second read with the same `psi`, `std_error`, `influence_curve`, `components` and `margin`, at
  `sided="two"` and `level=0.95`. The ratios depend on alpha (t and MOVER multiples, and the logit
  slope), so ovb's one-sided 0.95 reads cannot be rescaled to the row's interval.
- `match(row, log, alpha=None)`: among the `source="bound"` hits, keep those at the row alpha.
  Matching of other entries is unchanged, so no other study's committed records move.
  `records()` passes `record.margins.alpha`, and `run_study` refuses a study whose `margins.alpha`
  is not `ROW_ALPHA` once a bound entry is matched.
- Expected scopes: ovb-limit-coverage gives `mover` on O1, O2, O3 and O5 contrasts, `range_logit`
  on bounded-mean ends (dropped; finding 5) and `identity` on O4. ovb-se gives `skew_t`. marginal
  gives SH1 `skew_t` and SH2 `mover`. plugin-se gives `mover`. The settle path's precondition holds,
  because each refit's `normal_*` is the committed interval at the replayed SE.
- **Use a fresh `--cache`.** The checkpoints do not record the code that wrote them, and the old
  `seconds_fit` (0.5 s for 10 keys) shows that the `1ef658e7` scope came from cached checkpoints.

## 4. Costs (CPU-seconds per key from each `capture.json` scope: `seconds_fit·jobs/keys`)

| study | s/key | scope | R_a keys → CPU-h | worst-case settle | regeneration |
| --- | --- | --- | --- | --- | --- |
| ovb-limit-coverage | 0.8 | 10 keys | 4 scen × 20 × 2 phases = 160 → 0.04 | 22,400 keys → 5.0 | 28,000 keys → 6.2 (≈6) |
| omitted-variable-bound-se | 2.8 | 2 keys | 40 → 0.03 | 20,000 → 15.6 | ≈16 |
| marginal-bound-limit-coverage | 81.5 avg | 4 keys, 0.1 h | 80 → 1.8 | SH2 alone 8,800 × ~2 s → ~5; SH1 8,800 × ~160 s → ~390 | ≈400 |
| omitted-variable-bound-plugin-se | 1.6 | 48 keys | ≤960 → ≤0.43 | n/a unless flagged | n/a |

The smokes are faster than the capture figures: about 0.1 s per key for ovb and 1.3 s per key for
SH2, so the projections are upper bounds. `project --settle` charges the mean of SH1 and SH2 to SH2
keys, so it overstates an SH2-only settle; quote the per-scenario figure. **The audit route costs
about 2.4 CPU-h** (scope, R_a and two screen passes) against **about 422 CPU-h** to regenerate all
three. A full settle of ovb, ovb-se and SH2 would add about 26 CPU-h at most. Only an SH1 flag
costs near a regeneration. With n = 8,000, effective df is large and the acceleration small, so an
SH1 flag is unlikely, but that is a judgement and not a measurement. If SH1 is flagged, stop and
put the settle-or-rerun choice to the user.

## 5. Tests to add

- `tests/unit/test_asymmetric_audit.py`, next to `test_the_recorder_names_each_interval_a_fit_reads`.
  (a) Use a small continuous and a small binary `make_linear_ate` fit with explicit learners. Call
  `omitted_variable_bounds` inside `refit.logging()`. A row at (end, bound SE) matches `skew_t` and
  `mover` respectively, with `alpha == 0.05`, and its `shipped_*` equal the two-sided
  `interval_reference` read about the end. **Mutation control:** a row at the backed-out SE
  (shipped half-width / z_0.95) matches `own`. (b) Run the same check on a binary
  `marginal_sensitivity_bounds`, at small n, with `LogisticRegression` and one gamma. (c) Synthetic
  logs: `match` prefers the 0.05 bound entry over the 0.10 one, and non-bound matching is unchanged.
- `tests/unit/test_sensitivity_limit_coverage_design.py`: draw one small sample per cell (n ≈ 400),
  and check that `bound_values` returns the rebuilt SE. **Nonzero witness:** an O1 `ate` and `ey1`
  end where `|half-width/z_0.95 − se| > 1e-6`, so a revert to back-out fails. Raising the SE by
  1e-6 must make the guard raise.
- New `tests/unit/test_omitted_variable_bound_harness.py`: `cleverly_rows` runs on one draw at
  n = 300 (it crashes at head), its SE equals the rebuilt SE, and a `skew_t` witness differs from
  the back-out.
- `tests/unit/test_x26_crossfit_bias_reading.py`: `parameter_values` reports the rebuilt SE on one
  small draw.
- Gates already in place: `test_no_study_awaits_its_refits` and the screen-recompute test cover the
  new records once they are committed.

## Runner commands (run after the code lands; no study regeneration)

```
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
W=/path/to/worktree; PY=/home/user/cleverly-tmle/.venv/bin/python; export PYTHONPATH=$W/src:$W
CACHE=$(mktemp -d)/refit-sens; S="ovb-limit-coverage omitted-variable-bound-se marginal-bound-limit-coverage omitted-variable-bound-plugin-se"
cd $W && $PY -m pytest -q -n auto --dist loadgroup tests/unit/test_asymmetric_audit.py \
  tests/unit/test_sensitivity_limit_coverage_design.py tests/unit/test_omitted_variable_bound_harness.py \
  tests/unit/test_x26_crossfit_bias_reading.py tests/unit/test_marginal_bound_coverage_design.py
$PY -m tests.studies.evidence.asymmetric_refit scope --force --jobs 16 --cache $CACHE $S
$PY -m tests.studies.evidence.asymmetric_audit --jobs 4 $S      # the four read `refits`
$PY -m tests.studies.evidence.asymmetric_refit project $S        # check against section 4
$PY -m tests.studies.evidence.asymmetric_refit refits --force --jobs 16 --cache $CACHE $S
$PY -m tests.studies.evidence.asymmetric_audit --jobs 4 $S
# only for a study the screen lists `moved`:
$PY -m tests.studies.evidence.asymmetric_refit project --settle <slug>
$PY -m tests.studies.evidence.asymmetric_refit settle --jobs 16 --cache $CACHE <slug>
$PY -m tests.studies.evidence.asymmetric_audit --jobs 4 <slug>
$PY -m pytest -q -n auto --dist loadgroup && nox -s docs && $PY -m tests.prose
```

Commit the four `asymmetric-refit/<slug>/` directories and the refreshed screen row together. A
`@settled` move is the only trigger for a targeted regeneration (section 2, last bullet). No rule,
threshold, floor, `INFLATION`, `QUANTILE` or `REFIT_REPLICATES` changes.
