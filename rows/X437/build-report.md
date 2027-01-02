# X437 build report

## Open questions and incomplete verification

- Can a registered survey or two-phase draw lose the last positive row of a required arm?
  The design audit found no ordinary design with an explicitly excluded arm. It cannot
  certify every internal refit. See `evidence/build/studies.py` and `studies.txt`.
- The static tier, final mypy, memory guards and broader regression run have no complete
  result. This build is not cleared for handoff by those checks.
- The subset refuter drops a failed draw. I did not establish the same behavior for every
  placebo, reassignment or sampled-baseline refuter. A fitted policy's destinations may
  depend on learning. The check conservatively treats those policies as needing all arms.
  I did not establish whether that can exclude a fit that never uses the arm.
- The three neighboring branches share `estimators/tmle.py`, `estimators/iptw.py` and
  `interventions/policy.py`. The functions to compare are `TMLE._preflight_fit_configuration`,
  `_repeat_draws`, `retarget`, `_retarget_detailed`, `_bootstrap_point_estimates`,
  `AdaptiveIPTW._retarget_detailed` and the discrete policy assignment helpers.
  X385 b3db01331, X413 be5b42774 and X417 5a454fbb3 were visible in history.
  Their blobs were missing in the filtered checkout. Function-level overlap is unverified.

## Departures and recovery

- The plan was written at BASE. No intervening merges or changed rules.
  Recent neighboring changes include X419, X421, X422, X423 and X427.
  The first fold probe initially drew the seed for two repeats and fitted one.
  Matching the fit's seed changed the witness to 27 rows and .42873. The plan was corrected.
- BASE returned all five subset estimates, including the unsupported one. The build
  skips that draw as requested. A private DataError subclass distinguishes it from
  unrelated data failures. Survey refits retain the existing failed-column status.
- Interrupting a blocked shell wait lost access to its temporary filesystem.
  I restored both pinned repositories, the environment, plan and edits in a replacement
  shell. All eight intermediate library patches matched their original hashes and sizes.
  BASE red results and both comparison files were regenerated. Other evidence includes
  transcribed summaries from the first run and reconstructed scripts, not complete raw logs.
- A queued test process survived the interruption. It overlapped the replacement run,
  exceeding the CPU budget and briefly the process limit. I stopped the test processes.
  No push, study, registered draw, threshold, law, support label or existing test change.

## Changes

Locations under `src/cleverly`, unless otherwise noted.

- `estimators/tmle.py:9083` checks positive mass on recorded treatments by original
  label, scope and training split. The arm must be present in the scope on zero-weight
  rows. Existing checks retain structurally missing arms and missing respondents.
- `estimators/tmle.py:5227,8955` calls the check for fit configuration and outer repeats.
  `estimators/ctmle.py:3282,3288` covers selection and nested training.
- `interventions/policy.py:3195` checks positive branches from supported inputs.
  `study.py:8159` uses the check for method availability without drawing folds.
- `estimators/tmle.py:10222,10431,13179` covers retargets, detailed replays and
  bootstrap refits. `estimators/iptw.py:1752` covers its separate retarget.
- `exceptions.py:179` identifies this failure. `validation/refute.py:7615` skips only
  this failure on a subset draw, with no replacement.
- `docs/user-guide/data-design.md:665`, `estimands.md:38`, `policies.md:27`,
  `refutation.md:86` explain the condition, remedy and subset behavior.
  `docs/technical-reference/point-treatment-tmle.md:645`, `adaptive-iptw.md:139`,
  `collaborative-tmle.md:370` and `scope-and-refusals.md:1396` give method details.
  Release note at `docs/development/releases.md:9`.
- No new library module. The new behavioral test defaults to the every tier.
  No docs map, tier list or budget exception needed.

## Tests and mutation controls

`tests/unit/test_point_arm_weight.py` passed 22 cases. BASE failed 18 and passed
the four controls. The initial 13 failures all reached the learner sentinel.
Each mutation below was removed. Evidence is in `evidence/build`.

| Test line | Mutation or control | Observed |
| --- | --- | --- |
| 63 | Bypass configuration check | Five engines reached a learner |
| 71 | Display code in place of label | Three failures, including the reference |
| 76 | Skip stratum check | Learner ran |
| 85 | Skip training or inspect first repeat only | First and later draw failures |
| 97 | Skip selection or inner training | Each reached a learner |
| 111 | Require both arms for ey0 or ey_obs | Each valid fit refused |
| 116 | Ignore assigned regime arm | Learner ran |
| 123 | Require every regime arm | Valid fit refused |
| 130 | Bypass guard | Availability wrongly true. Plan refused on intact build |
| 141 | Existing response check, no new mutation | Both trees refused before learning |
| 150 | Ignore assigned policy destination | Learner ran |
| 159 | Disable guard on retarget | No refusal |
| 168 | Disable guard or remove subset catch | Zero bootstrap drops or subset error |

The unrelated-error control propagated its DataError. The new tests use seeds
764309, 764311 and 764321. No shared tests changed.

## Behavior and comparisons

- The scope witness returned .415 to .579 for a true mean of .95 across five seeds.
  The independent probe gave .46995 for both TMLE and CTMLE. BASE divided by zero in
  AdaptiveIPTW and rejected binary arm fractions. These now name the arm and remedy.
- BASE already refused stratum S=0 at targeting and 59 positive rows without any
  observed outcome. It returned .42873, .45991 and .51448 in the two outer and one
  nested gap probes. The build refused all three. Unrequested ey0 and ey_obs stayed .51196.
- `compare.py` produced 63 fit records, 345 estimates, 296097 bytes per tree.
  Both SHA-256 digests are `de74522bd6ed4849b36c0f503991d5dfc68257939ec6020359af22b54b5c1222`.
  Raw double hashes cover estimates, variances, available standard errors, intervals and
  influence curves. Records include support, status, withheld errors and warning text.
- The 21 cases each used absent, positive and scattered-zero weights. They include binary,
  multi-arm, selector and OAT, DR, both AdaptiveIPTW forms, analytic and direct Riesz,
  CV, stacked repeats, strata, clusters, reference, MSM, modifier, regimes, policy,
  learned rule, missing outcome and bootstrap. TrialWithExternalData refuses weights.
  This was not the full Cartesian product of every option or method.
- `paths.py` checked 20 saved fits, refits and retargets. Eighteen replay sweeps ran.
  Both Riesz sweeps refused as designed. The unused-arm regime returned three estimates.
  Bootstrap dropped 6 of 20 versus zero on BASE, subset retained 4 of 5 versus 5,
  and JK1 kept replicate_refit_plugin on both trees.

## Registered cells

No changed registered cell identified. The static scan counted 253 registrations,
4260 summaries, 421129 property rows, 113 candidate expressions and 260 absent files.
Five registrations use internal zeros across 12 summary and 32 property rows.
They are replicate-weight-tmle, replicate-thin-projections, replicate-weight-ltmle,
two-phase-tmle and two-phase-tmle-small. The longitudinal design is outside this change.
A static screen cannot rule out random draw failures. No study or rerun was requested.

## Commands and last results

- `uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project` completed.
  Imports resolved to each worktree's own source.
- `python -m pytest -q --tb=line red_more.py` on BASE ended 18 failed, 4 passed.
- `python -m pytest -q tests/unit/test_point_arm_weight.py` ended 22 passed, 11 warnings.
- `python mutate.py` caught 14 mutations. `python draw_mutations.py` ended with zero
  failed bootstrap draws after disabling the check.
- `cmp base.jsonl build.jsonl` exited silently. `python studies.py` ended Candidate expressions 113.
- `python docscheck.py` limited Git diffs to source, docs and unit tests and ended PASS.
  `python -m tests.prose --path` ran for all nine pages. No new finding identified.
- `ruff check src scripts tests/unit docs` ended All checks passed.
  `ruff format --check src scripts tests/unit docs` ended 2342 files already formatted.
- `mypy` passed 418 source files before final edits. Final run unverified.
- `CLEVERLY_TEST_TIER=static pytest -q -n 0 tests/unit` last observed at 86 percent.
  Search found 706 modules. `nearest` names 40 selected files, `reviewed` lists 24,
  and `outside-focus.txt` names the other matches. Treat the broader run as incomplete.
  The replacement run completed the new module, arm_without_respondent, weightless_fold
  and training_support_counts without visible failure, stopping in point_memory_guard.
  No completed test showed a new failure. No full docs build or installed-package checks.
- `git diff --check -- src docs tests/unit` returned no findings.
