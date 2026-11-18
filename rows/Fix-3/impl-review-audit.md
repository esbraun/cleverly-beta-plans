# Fix-3 PR 3 audit and sensitivity-harness review (`origin/claude/fix3-pr3` @ 2aa594a1, since 3c7d6474)

Ran: test_asymmetric_audit, test_sensitivity_limit_coverage_design, test_omitted_variable_bound_harness,
test_x26_crossfit_bias_reading, test_missingness_tilt_targeted, test_marginal_reference_and_default:
150 passed, 1 failed (`test_no_study_awaits_its_refits`: 7 studies `refits`/`absent`, expected until
their scope runs land). I ran mutations on a scratch copy, not on the repo.

## Blocker

**B1. The screen reads the four sensitivity-limit studies `neutral` from records that could not see their
limits.** `tests/canonical/asymmetric-refit/{ovb-limit-coverage,omitted-variable-bound-se,
omitted-variable-bound-plugin-se,marginal-bound-limit-coverage}/scope.csv` were written at 1ef658e7
(Nov 14). That predates the `bound_limits` hook (asymmetric_refit.py:283-305, commit 0ad3cef7). Every row
reads `own` (44/12/96/8 rows), so the screen says "scope refit: no unsettled group takes MOVER or the
skew-widened t". The plan (`sensitivity-studies-plan.md` findings 2-4) expects `mover` on the O1/O2/O3/O5
contrasts, `skew_t` on omitted-variable-bound-se and on SH1, and `mover` on SH2. The fast tier passes anyway.
Nothing ties a record to the recorder version that wrote it, so the neutral verdict is stale but stays green.
Fix: run the plan's runner commands (`scope --force` and then `refits` for the four slugs) before merge. Also
add a gate: a recorder version in `capture.json` that the screen requires, or a test that fails when a
registered study whose rows are bound ends has a scope made only of `own` rows.

## Major

**M1. The settle path's transport of an accepted mismatch has no test, and it is not exact for MOVER.**
asymmetric_audit.py:703-704 (`scale = se/refit_se`, `centre = estimate`). Mutation: replace both with
`1.0`/`psi` (use the refit's limits as fitted). All 8 settle tests still pass. In
`test_an_accepted_settle_mismatch_is_placed_on_the_committed_row` (test file :601) the shift is
uniform, the SE does not change, and replicate 0 may sit far from the limit. The rule also reuses the
refit's per-side multiples. For MOVER those depend on where the arms sit. The "exact" path keeps no 1.5
inflation, so a borderline replicate can be judged on a ratio that belongs to another fit. This is live:
4 transported records in canonical-stratified-drtmle and 8 in composite-missing-drtmle, and both read
`neutral`. Fix: add a witness where the refit SE differs (for example 1.1x) and a replicate sits between
the transported and untransported limits, so the mutation fails. Also, for `mover`, either refuse
transport (keep the group on its bound) or require the mismatched replicates to be clear of the limit by
the shift.

**M2. A power cell is never screened unless something else sends its study to the refits. This is older
than the diff, but the new power path depends on it.** asymmetric_audit.py:1008 builds `widened` only from
`_identity_consistent` groups. A cell whose `covered = 1 - rejected` fails that check, so it never enters
the widening screen, and `needs_refit` (:1026) ignores it. The skew-widened t lowers rejections, so power
can fall below a declared floor. The module docstring (lines 37-48) says only coverage and type I readings
are read, and those only improve, so this case is missed. The `settled_verdicts` null-coverage branch helps
only when the study already reads `refits`. Fix: in the widening screen, judge `_null_coverage` cells on
`rejected` at each factor, or count them in `needs_refit`.

## Minor

**m1. The recorder re-reads at a fixed 0.05.** asymmetric_refit.py:295 re-reads at `ROW_ALPHA`, not at
the study's `margins.alpha`. If a study has alpha != 0.05 and its bound reads two-sided, `match` (:551-557)
raises and the whole stage stops. That is loud, but it blocks a valid study. Fix: pass the row alpha into
the recorder (it is known in `run_study`).

**m2. `settle_groups` refits the flagged verdict cells, not the groups that move them.**
asymmetric_refit.py:677. A verdict from `_moved_verdicts` can be a cell judged against another cell. Its
own interval may not move, so it may not even be in `remaining`, while the cell that moves stays on its
bound. The result is conservative (the study stays `moved`), but the settle run spends CPU and settles
nothing. Fix: settle every remaining group of the flagged property family.

**m3. Settle records are matched on `group` alone, with duplicates dropped silently.**
asymmetric_audit.py:843 does not filter on `phase`, and :689 drops duplicate replicates with
`keep="last"`. A property `p/c` and a truth `scenario/estimand` with the same text would merge, and a
duplicated replicate (two runs appended) is hidden. Fix: filter on phase, and return `None` (or raise)
when a replicate has more than one row with different limits.

**m4. The `clustered` flag in `_shipped_limit` (marginal.py:1212) is witnessed only indirectly.** Reverting
to `df is not None` fails `test_a_normal_quantile_is_the_mutation_the_witness_sees`, but only because that
test monkeypatches `_reference_df`. No natural fixture has a fit that is clustered with at least 40 clusters
and whose estimate carries a non-None `reference_df`, which is the case the flag exists for. Fix: add one
such case, for example fold-evaluated CV-TMLE with J >= 40 clusters.

## Nit

- asymmetric_refit.py:289. A bound with `scale == "ratio"` is never logged, so its rows read `own`. That is
  harmless today, since `log` is not a new scale, but add a comment saying the skip depends on that.
- `bound_flips` (asymmetric_audit.py:647): dropping the `key not in settled` filter fails no test. The only
  effect is cosmetic duplicate flips.
- `_bound_entry` puts `margin` into the normal limits. Under a stopping rule, `settled_verdicts`' normal
  check then fails against the committed `+/- z se` rows, and the group stays on its bound (conservative).

## Checked and sound

- MOVER order and sign in `_tilt_targeting.finish`: the arm is the minuend and versus the subtrahend, which
  matches `psi_arms[i] - psi_arms[r]`. Dropping the components fails the off-zero test.
- `_read_alpha`: one-sided level 0.95 maps to two-sided 0.10. The harness guards use `sided="one"` at
  `bounds.level`, and the rows stay two-sided `z_0.975`, as the plan says.
- Provenance rows: the current hashes match the files (26e3e876..., f22d38aa...), the recorded hashes are
  unchanged, and the manifest-field corrections are added.
- Corner logic, settled groups held at their exact values at every corner, alignment by replicate (the
  rotation mutation is caught), the null-coverage substitution (its mutation is caught), `;` cells,
  `owner()`, and `settle_targets` excluding `REGENERATE` and `@settled`.
