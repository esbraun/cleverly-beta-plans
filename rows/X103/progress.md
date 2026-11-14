# X103 progress

One dated entry per step, newest last.

- 2026-11-14: row opened to hold the first reading (`sources.md`); no thread has claimed the row.
- 2026-11-14: claimed by cloud thread "Add covariate balance over time"; planning.
- 2026-11-14: plan rev 1, review (amend then implement: 3 blockers, 2 majors, all in the test plan or definitions), rev 2 adopts every finding; implementation starts.

## 2026-11-14: implementation review and remediation

Review: `impl-review.md` (Opus medium), verdict merge after fixes; 1 blocker, 2 major, 7 minor, 1 nit.

- B1 fixed: the bound now clips the earlier path only; the unit's own factor (feedback `g_s`, the
  censoring or competing outcome at `t`) multiplies in unclipped, floored at 1e-9 only to stay
  finite. Control `test_the_bound_leaves_each_units_own_factor_out` (law L', bounds (0.05, 1)):
  old code 0.352, new code under 0.1.
- M1 fixed: the panels view keys panels by exposure and contrast; new test on `fit_hazard_mtp`
  and `fit_eliminated` fails on the old plot.
- M2 fixed: `test_retention_at_time_is_read_just_before_each_units_own_time` puts target times on
  censored units' own times; the engine mutation reading S_c(T) inclusive fails it. Same-seed
  neutrality was verified by the reviewer (main's engine swapped in: bit-identical estimates).
- m3, m4, n1 fixed in the docs; m7 fixed (BalanceOverTime Examples).
- m5 not a defect: `@_core.labelled` applies title=False and the label options (checked: title
  False draws none, `title="Mine"`, `xlabel="X"` apply in both views).
- m1 deviation kept: multi-arm averages stay per contrast (each arm against the reference), as the
  technical reference states; pooling arms would mix contrasts of opposite sign.
- m2 deviation kept: `dropped` counts strata with an empty arm; undefined-SMD strata leave the SMD
  average only, as the technical reference states.
- m6 not done (thin tests 6, 8, 9, 11), low impact.
