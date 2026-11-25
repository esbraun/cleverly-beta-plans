# X108 progress

One dated entry per step, newest last.

- 2026-11-25: row opened.
- 2026-11-25: claimed by cloud thread "Add shared notebook upkeep and freshness checks". Plan rev 1
  (`plan.md`): six PRs. Measured on main `95b494c8`: 15 notebooks over the word budget, stamps
  0.2.3 to 0.2.6, the offline notebooks re-execute in about 25 minutes.
- 2026-11-25: `--check` on the 21 offline notebooks at main `95b494c8` (cloud). Every one moves
  only the `setup` version line and figure reprs, except: `plots` `exact-curve` (PL-S2: offered
  relapse t=1 interval 0.054-0.098 now 0.053-0.100), `point-treatment-tmle` `sensitivity`
  (gamma limits 0.1559/0.0755/0.0308/-0.0032 now 0.1557/0.0749/0.0298/-0.0044) and `odds-bounds`
  (one-sided limits move in the fourth decimal) (PT-S1), and `longitudinal-survival` `estimate`,
  whose stderr warning carries the kernel's temporary file name (`/tmp/ipykernel_<pid>/...`), so
  `--check` can never pass there. Figure reprs double (`700x450` to `1400x900`) because the cloud
  image ships `/etc/matplotlib/matplotlibrc` with `figure.dpi: 200`.
- 2026-11-25: PR 1 on cleverly-tmle `claude/project-thread-o1mq1s`: executor fixes (figure repr,
  kernel cell file, stream order, single-thread and bundled matplotlib defaults in the kernel),
  interval sentences on 16 pages, install line on 11, moved numbers (plots gamma, point-treatment
  sensitivity). 21 offline notebooks re-executed (0.2.8, clean); their fast semantic tests (21
  passed), artifact, narration, figure and link tests pass, `tests.prose` ledger unchanged,
  sphinx `-W` build passes. Implementation review `reviews/pr1-impl-review.md`: merge after
  fixes; fixes applied. TWINS re-execution running.
- 2026-11-25: PR 2 entry gate met: an in-process replay of the 21 offline notebooks' non-refit
  cells in one process (no pandas reset) reproduces every stored stdout and non-figure
  `text/plain` output under the draft comparator.
- 2026-11-25: PR 1 merged as cleverly-tmle #759 (84c3d521). Before merging, main was brought in
  (Fix-9 #748 and P1 PR 3), and the five notebooks those changes touched were re-executed on 0.2.8.
  PR 4 merged as #760 (508671ba).
- 2026-11-25: PR 2 merged as #768 (23324882). Implementation review `reviews/pr2-impl-review.md`;
  its findings are fixed (cell-scoped and derived decimals, union and property bindings, kernel
  display state). CI found machine noise in fitted cells (sequential-pricing effective sizes such as
  5325.470 against 5325.445, on Python 3.11 and in the slow tier), so the comparison allows a
  relative difference of 1e-4 in every cell, plus one last-place rounding change; integers stay
  exact. The intermittent `test_cde_projection.py::TestTheRefusals::test_a_missing_treatment_refuses_with_f33`
  failure (#760, #768) is outside this row and has been reported to the coordinator.
- 2026-11-25: PR 3 merged as #778 (86db1420). 19 notebooks are trimmed under budget; claim ledgers
  are in `claims/`. Reviews: `reviews/pr3-persona-round-1.md`, `pr3-accuracy-big.md`,
  `pr3-accuracy-small.md`, `pr3-accuracy-round-2.md`; all findings are fixed. After main was merged
  in, Fix-9 pushed interventions and sequential-pricing over budget again, and both were re-trimmed.
  The freshness guard caught a stale longitudinal-survival output after an X123 merge, which main
  fixed in #777.
- 2026-11-25: X124 closed on plans main, so PR 6 is unblocked. PR 5 and PR 6 are planned in plan
  rev 3.
