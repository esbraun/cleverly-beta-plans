# X356 build report

## Open question

Should table 2a.2 describe three existing refusals? BASE rejects `cluster_variance="jackknife"` and `replicate_variance="refit"` for guarded DR-TMLE, and `simulated_confounding` for projection coefficients. X359 rev 6 explicitly retains the jackknife and simulated-confounding refusals. I left all three decisions intact. The default linearized replicate variance works. No statistical rule remains unresolved.

Run this from the workspace root to reproduce the three decisions and the working replicate route.

```powershell
$env:PYTHONDONTWRITEBYTECODE = "1"
$e = "plans/rows/X356/evidence/build"
foreach ($tree in "base", "tmle") {
    $env:PYTHONPATH = "$PWD/$tree/src;$PWD/$tree"
    & env/Scripts/python.exe "$e/routes.py" $tree
}
```

## Result

Implemented the weighted, constant-first QR transform in `tmle` against BASE `e49b9c952b3026de6be2016a69c40fd1f954fa05`. Fresh `qr` and `gr2` predictions return to the declared columns on the rows and every slab. The transform skips arm means and empty guards. It leaves `gr1` and carried predictions alone. No threshold, support label, interval policy or public option changed.

The first runs used BASE's own `DRTMLE` on 1,000 continuous-outcome `score` rows. Only the basis changed. The table gives absolute slope movement in centered-fit standard errors between 0 ± 1 and 98.2 ± 0.9.

| Learner | Seed | BASE | Changed |
| --- | ---: | ---: | ---: |
| Boosting | 9 | 0.978285 | 5.82e-11 |
| Tree | 5 | 1.894979 | 1.28e-11 |

Both exceeded 0.5 on BASE. The ten-seed fallback was unnecessary. Both coding assertions failed before the library edit.

## Differences from the plan and merged X359

- Merged `drtmle.py` passes a basis at two sites, lines 1694 and 1774. Both reach `fit_reduced`. Merged `solve_projection_once` fits the estimated form's `qr` on the bounded initial probability, whereas X359 section 2a.4 describes an untruncated index. I preserved the bounded index. The existing technical reference already required the fold sum for the shared outcome coefficients. I extended it to include the transform.
- The three refused routes above have refusal tests. Linearized replicate weights, cluster influence curves and cluster bootstrap remain available. Strata, missing outcomes and missing treatments stop before the projection transform, so those combinations have no saved or bootstrap projection to replay.
- The merged hand calculation in `test_drtmle_projection_once.py` that needed revision uses a constant predictor. It now independently maps 0.2 back to 0.2 and `0.2 * (mean(W) + SD(W))`. The derivative check remains. In `test_reduced_projection.py` the two saturated constant-column comparisons use the planned absolute `1e-12` tolerance with zero relative tolerance. The `gr1` comparison stays exact.
- The witness rewrite is in `evidence/build/witness.py`. I recovered the original draw from local plans history before X359 closed and kept the prototype intact. The probe and test-list reductions follow the requested time and file limits.

## Files changed

Under `tmle`, the only library changes are `src/cleverly/effect_modification.py` and `src/cleverly/estimators/reduced.py`.

- `tests/unit/test_drtmle_projection_coding.py` is new. The two shared test files above also changed.
- `docs/technical-reference/conditional-effects.md`, `docs/user-guide/conditional-effects.md`, `docs/technical-reference/nuisance-learners.md`, and `docs/technical-reference/dr-tmle/{index,supported-estimands}.md` describe the construction, limits, shared parameters and kept learner keys.
- `docs/technical-reference/method-evidence/{projection-methods,few-cluster-point-estimands}.md` and `tests/canonical/recorded-before.md` record the compatibility check.

Under `plans/rows/X356`, `build-report.md` and `evidence/build/` contain the report, scripts, declared cells, file lists, draft body and outputs. BASE stayed clean. No study was registered or rerun. No commit or push was made.

## Section 4 checks

All 54 final coding tests passed. `mutations.py` changed one function in memory at a time, restored it in a `finally` block and reran the check. Every named mutation failed and every restoration passed.

| Check | Result and mutation |
| --- | --- |
| Transform | Weighted zeros, sorted and cycled factors through 60,000 rows, row permutations, triangular recodings, near copies, constant last and constant-only arm equivalence passed. Ignoring weights, keeping the constant last and omitting positive diagonals each failed. Singular, zero, empty and too-wide bases raised `ValueError`. |
| Coding | Both mechanisms, two and three arms, trees and boosting, the requested origins and units, signed units and products after factors passed. Mapped points, SEs and available interval ends agreed within `1e-6` SE. Labels, interval status, exits and both checks agreed with scores below one tenth of the bar. Raw columns failed both fixed witnesses. |
| Limits | Product first moved the interaction by 0.0874 SE, within the strict bounds. Across 20 permutations and two origins the tied trial accepted only the two exact split predictions. Both capped units warned and exited at the cap. The estimated tilt solved with the third direction at `1e-6` and `1e-12`, retaining three and two directions respectively. |
| Monotone tree | Passed all positive recodings. No negative-unit claim. |
| Mapping | Three correlated terms matched direct linear fits within `1e-10` on rows and slabs. Using `T`, transposing the inverse, skipping slab restoration, remapping a carried family and ignoring order each failed. A direct triangular solve on permuted `T` raised `LinAlgError`. |
| Exact law | With shifted basis and wrong nonlinear predictions `0.2 + g²`, the row correction was nonzero and its exact-law mean vanished to `1e-12`. The point matched the transformed truth. |
| Unchanged paths | Empty guards matched ordinary TMLE bytes. Arm means bypassed the transform. The separate BASE comparison follows. |

The route checks also covered in-sample, pooled and foldwise training, partial refits, kept terms, weighted targeting, repeats, the repeated omitted-variable bound, learner swaps, refutation, silent deciding rows, retargeting and truncation curves. Both mechanisms ran bootstrap and saved-result replays with weights and clusters separately, together and absent, including zero weights.

## Byte comparison and probe

`bytes.py` matched **62 of 62** seeded fit fingerprints, covering 16,780 numeric fields and arrays. The checks used the repository's numeric result traversal and hashed field paths, shapes, dtypes and bytes. They cover empty guards, arm means and other estimator families. The source search found no caller outside DR-TMLE passing a basis. The comparison covers these fixtures and numeric results only.

Across 24 linear and cubic comparisons, the largest point move was **2.9983e-12 SE** (1.0966e-11 absolute). The largest SE move was 8.5536e-13 SE and the largest interval-end move was 7.1301e-14 SE.

The timing pass projected 12.662 hours on two processes. The authorized 20-draw run took about 66 minutes and refined the full projection to **10.982 hours**. `cells.json` declares 1,086 cells in seven projection groups and 147 few-cluster configurations, including the ladder, `dr_known_three_4k` and all `drtmle_known` options.

All **3,080 paired draws** passed. Of 27,320 estimates, 27,060 supplied intervals and 260 withheld them on both sides. Draw hashes, labels, inference statuses and exits matched. The largest movement was **2.2083e-13 SE** for projection methods and **4.8197e-15 SE** for few-cluster fits. The bar was `1e-6` SE, absolute at zero SE. The comparator rejected a `1e-4` SE coefficient shift and separate doublings of the reported and plug-in SE. No registered cell was lost. These linear reductions check compatibility. The nonlinear witnesses establish the repair.

Full command for 200 draws per cell and 20 above 4,000 rows, from the workspace root, using the two worktrees and `scratch` directory.

```powershell
& env/Scripts/python.exe plans/rows/X356/evidence/build/probe.py full
```

## Commands and last results

Commands used `env/Scripts/python.exe`, disabled bytecode, and put the chosen worktree's `src` and root first on `PYTHONPATH`. The fit and test scripts checked `cleverly.__file__`. Script names below are relative to `plans/rows/X356/evidence/build`. `check.py` invokes pytest with a fresh `tmp` basetemp and no cache provider.

| Command or invocation | Last result |
| --- | --- |
| `witness.py` on BASE and changed tree, `check.py base redbase red.py` | Both witnesses above, `2 failed` as required |
| `mutations.py` | `plain triangular solve restored PASS` |
| `bytes.py base` then `bytes.py tmle` | `byte differences []`, `62 16780` |
| `probe.py pilot`, `probe.py short`, `audit.py short` | All three controls rejected, maximum `2.2082591573971261e-13` |
| `impact.py`, `prose.py` | Docs impact `PASS` with path-limited Git reads. Remaining prose findings concern pre-existing passages. |
| `ruff check .`, `ruff format --check .`, `mypy` | `All checks passed!`, `4070 files already formatted`, `Success: no issues found in 414 source files` |
| `CLEVERLY_TEST_TIER=static pytest -q -n 2 --dist loadgroup tests/unit` | 12,163 passed, 1 skipped, 16 failed initially. BASE rerun of those 16 gave 15 failures and 1 pass. I restored the ledger link to the first paragraph and reran `test_recorded_before.py`, 583 passed. |
| `selection.py`, pytest on `selected.txt` | 254 search hits, 69 nearby files beyond static. 4,804 passed, 1 failed. The failed test also failed on BASE. |
| Final pytest on `test_drtmle_projection_coding.py` | `54 passed in 146.12s` |
| Path-limited `git diff --check` | Clean |

## What remains unchecked

No new failing test remains among the checks run. The 13 `test_ci_scope_sites.py` failures reproduced on BASE because Bash returned access denied. The lean-checkout size test skipped.

Two missing study files prevented three checks on both trees.

- `tests/canonical/continuous_time_longitudinal/longitudinal-rows.csv.gz` blocked two `test_red_cell_ledger.py` cases.
- `tests/canonical/ctmle_sequences/r_folds.csv.gz` blocked `test_in_sample_donsker_gate.py::test_no_registered_study_label_moves`.

The offline warning-as-error Sphinx build stopped at `No module named 'myst_nb'`. I could not verify the rendered site. The full probe, the broader suite and `test_method_evidence.py` were left out under the stated limits.
