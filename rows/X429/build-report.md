# X429 build

## Open questions

None. No Google job. No registered draws or study reruns.

## Scope and decisions

- BASE 092e4c263b71fd4f8f2026e0cd2f21e4f752f5db, plans b6bf1a05b996f04e1ad515ee48c741e427eaaa61. From the plan's library pin, X415 added the shared battery and X422 split its origin and unit checks. No merged row changed the solver functions. All four evidence counts and the 200 BASE fits matched.
- The later instructions supersede the order in rev 1. X422 had already landed. **No X422 marks go.** BASE has no scale xfail. Its targeted_origin omission concerns addition, a different operation. The one-step shift and fourfold targeted checks remain. There is no raw_tilt field.
- No label, gate, setting, tolerance, floor, law or seed changed. Extremely small and large units can give different estimates after the repair. No claim of preservation at those extremes.
- A history summary of X422 caused Git to fetch three small objects automatically from the library remote after the clone. Further lazy fetching was disabled. No study data fetched.

## Changes

- src/cleverly/estimators/iptw.py:830,1685 divides each direction by its weighted mean absolute value every round, using 1 for zero mass. Divide the coefficient once by the same factor for storage and original-column fold replay. Clipping and the refitted outer score decide the result as before.
- tests/unit/test_adaptive_iptw_exact.py:221,274 checks normalization, replay and the public fit. test_adaptive_iptw_foldwise.py:250 fixes the physical coefficient when the fold data change. Solver-scale spies and raw pins still test their original interfaces.
- tests/unit/test_estimator_invariances.py:834,1038,1150 accepts a factor and shares the warning, split, label, tag and allowance checks across the four additional scale pairs.
- docs/technical-reference/adaptive-iptw.md:91,104 explains the distinction between units and origin. docs/development/releases.md:27 describes the numerical repair. Under technical-reference/method-evidence the four adaptive-iptw pages at line 3 describe what can move. tests/canonical/recorded-before.md:179–181,262 extends three manifest rows and adds the missing cross-fit row. Existing modules retain their map, tier and CI budget.

## Tests and mutations

| Check | Witness and result |
|---|---|
| test_iptw_units | At 1e-4 and 1e-9 both mechanisms capped on BASE. At 1e13 both missed the ATE tolerance without warning. At 1e6 both passed. All pass now, including restored known-mechanism SE and limits. A one-round cap still warns. |
| test_small_units | Only IPTW warned on BASE. Ordinary, ordered CTMLE, IPTW and adaptive TMLE all pass at 1e-4 now. |
| test_iptw_tilt | Removing input division failed tiny, few and blocks. Restored it, then removing output division failed the same three on replay. Restored both and compared source. Pinned is a negative control and retained bounds_pinned and residual 0.1. |
| Fixed directions | The 1e-100 column reaches the logit root. Three dominant rows solve below 1e-10. A zero-weight-only column has zero step while two live columns solve. The singular Hessian diagnostic matches the raw solver. |
| Fold replay and second paths | The nine-module suite passed 326 tests. Options and regime scripts checked weights including zero, strata, clusters, missing outcomes and treatment, static, rule, stochastic and natural keys, repeated splits, refit, serialization, cached retarget and bootstrap stability. Bootstrap inference remains refused. |
| Root smoke | 60 paired fits at 1e-4, 1 and 1e6 in 6.093 CPU seconds. At 1e-4 all 20 recovered, worst ATE gap 3.563e-13 oracle SE. These are fixed sample checks. |

## Bit comparisons

Separate imports resolved to the respective source trees. Evidence files base.txt and tmle.txt compare float bytes by SHA-256, statuses, support, stored and emitted warnings. IPSI, DR reduced and projection fits, both missing-data drift updates, ordinary TMLE, complete ey_obs and the armwise and multinomial solvers matched. The ordinary, ordered CTMLE and adaptive TMLE battery controls matched too.

Both one-step reports matched on values, curves, labels and statuses. The only differing lines were the stored and emitted false cap warning for the estimated one-step fit at 1e-4. Both forms run targeting, so this diagnostic follows the repaired loop. Genuine cap warnings remain.

## Registered evidence

No individual movement count is observable without the absent replicate files. In summary, properties, equivalence and agreement order the candidate counts excluding explicit one_step and untargeted names are 78/103, 130/158, 69/94 and 69/94. Stops can affect more rows.

| Study | Committed counts in that order |
|---|---|
| adaptive_iptw | 3 / 123 / 0 / 0 |
| adaptive_iptw_pairing | 94 / 0 / 94 / 94 |
| adaptive_iptw_regime_missing_crossfit | 3 / 6 / 0 / 0 |
| adaptive_iptw_repeats | 3 / 29 / 0 / 0 |

All four stand. Scaling preserves roots and clipping. The reviewed ordinary-scale probe found rounding differences, with no indication of reversal against the smallest of 57 targeted agreement margins, 9.78027e-5. The probe gives no bound. No change addresses a registered red cell.

## Commands and limits

- Both filtered no-checkout clones succeeded. Sparse checkouts and the comparison worktree reached the requested pins. The branch name was absent from the local facts, so the worktree stays detached. No push.
- `uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project` ended with `+ wcwidth==0.9.4`. Both source imports verified.
- `python probes/count.py` and `python probes/check.py` from the row, using the workspace root as working directory, reproduced counts and 0/0/6/20/0 caps for each mechanism. See count.txt and anchors.txt.
- `pytest -k 'small_units or iptw_units'` on the two edited modules went from 7 failed, 5 passed to 12 passed. `bash mutate.sh` gave 3 failed, 1 passed twice. Restored selection gave 17 passed.
- `python bits.py` on both trees differed at lines 81 and 85 only. `python options.py` and `python regimes.py` passed. `python smoke.py` ended with CPU seconds 6.092926342.
- `pytest` on the nine secondary modules gave 326 passed. On nearest.txt, 638 passed with 9 warnings. On test_estimator_invariances.py, 139 passed and 4 pre-existing xfails (X410, X421 and two X423).
- `CLEVERLY_TEST_TIER=static pytest` gave 9871 passed, 1 skipped, 4 deselected and 2 failures. Both test_red_cell_ledger cases for continuous-time-longitudinal require absent longitudinal-rows.csv.gz. No BASE comparison needed for that absence.
- `ruff check` ended with All checks passed! After formatting the call, `ruff format --check` reported 3473 files already formatted. Canonical tree excluded, edited ledger explicitly included for formatting. `mypy` succeeded on 418 source files.
- Path-scoped `tests.docs_impact` passed. Offline Sphinx stopped at missing myst_nb. The dev lock installation lacks the docs extra. No extra download or project install.
- Static exclusions were test_canonical_line_endings, test_canonical_runner_parity and test_harness_failures for unscoped canonical scans, and test_paired_studies_share_their_samples for registered draws.
- The search found 175 candidate files. Under the cutoff, evidence/build/omitted.txt names 99 omitted files. Shared modules ran selected nodes only, listed in shared.txt, plus IPTW sweep and plotting cases. The exact commands are in checks.sh and callers.sh.
- Excluded registered-key tests include the composite L3 seed comparison, pairing in-sample and fold defect controls, targeted agreement, subject leverage and fold-slab checks, cross-fit and repeats stream checks, sizing and shard executions. Only the independent capped-fit witness ran from adaptive_iptw_study_design. No registered evidence replay or broad method-evidence run.
- One API test launched two internal workers while other checks were active, exceeding the requested process limit briefly. Subsequent parallel checks ran in isolation. Numerical threads were limited to one.
- `pytest @shared.txt` gave 739 passed with 128 warnings. `pytest -k iptw` on capability_row_sweep and plotting_result_matrix gave 224 passed and 5247 deselected. No unexplained failure required a BASE rerun.
- `git diff --check` produced no output. The patch uses `git add -A -N` and `git diff --binary 092e4c263b71fd4f8f2026e0cd2f21e4f752f5db` in the library checkout.

## After the join with pull request 1413

The head of that request is merged in. One more commit loosens one check: `test_the_first_probe_draw_refits_to_its_committed_row` compared a refit with its committed row to 1e-12 of its value. The repair moves that estimate from 0.3550072532487 to 0.3550072532467, so the line is now 1e-9. The test passes at the old line without the repair. The other 128 tests of the four design files that read committed rows pass with those rows present.
