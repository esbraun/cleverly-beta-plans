VERDICT: clear — 0 blockers, 0 majors, 3 minors

# X395 registration reading

Thread `cmsg_013CscbJrJhves7imeu355zqThXM148TAG1tVD9GnjaAaf`. Reviewed `tmle` at `baa00fec98d2c532b10643c63a7837eecbbecf51` against `1ef352e7` and `plans` at `c6c8c82e42`. **All eight cells pass.** Every number in the new inference table reproduces. The three minor findings concern one test and two sentences in the plans reading. None changes a verdict.

## Findings

1. **Minor — `tests/unit/test_static_arm_rr_interval_design.py:134–136` and `tests/studies/static_arm_rr_interval.py:176–194`.** The hash catches a changed row. When I refreshed the hash too, the test accepted a lower limit of 2 above an upper limit of 0.998077. It also accepted deletion of `old_high`. The scorer reads stored indicators and factors. Require the four endpoint columns and check their ordering, flags and length ratios on shown rows before scoring. The committed endpoints passed these checks independently.
2. **Minor — `rows/X395/study-reading.md:12`.** “Moves every draw” confuses exposure with movement. Forced widening moved all 3,976 shown intervals. The other 24 were withheld. Say “moves every shown interval.” Rejections of 1 fell from 924 to 2 among those same 3,976.
3. **Minor — `rows/X395/study-reading.md:15`.** “The misses are fits without an interval” overlooks five shown misses. Say “Of 143 misses, 138 had no interval and five intervals lay below the truth.” All five were unswitched. The library page gives the correct counts.

## What held

I reconstructed both intervals’ coverage from the saved endpoints against the exact risk ratios, checked each row and compared all 22 fields per cell. Each law has two roles with exactly one production row for each index 1 through 4,000. Across 32,000 attempts there were 31,577 shown intervals, 423 withheld (`constant_arm_cell_plugin`) and zero failed fits. Losses count as misses and exposure, with neither tail incremented. A synthetic failure confirmed that treatment.

| Positive cell | Hits / 4,000 | Lower 99% | Base hits | Above / below | Shown / switched | Lost | Mean added log length |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary | 3,854 | 95.52% | 3,660 | 101 / 13 | 3,968 / 3,968 | 32 | 16.58% |
| Median | 3,839 | 95.11% | 3,612 | 119 / 14 | 3,972 / 3,972 | 28 | 16.72% |
| Fixed | 3,857 | 95.60% | 3,377 | 0 / 5 | 3,862 / 3,857 | 138 | 19.98% |
| Ordinary | 3,865 | 95.82% | 3,865 | 108 / 1 | 3,974 / 0 | 26 | 0% |

All positives clear 3,724 hits and at most 193 misses per side. The primary mean excess is 0.165822 against 0.25. High-risk controls rescue 218, 200 and 464 against 150 required each, with zero reversals. Ordinary exposure is 26 against a ceiling of 92 and 4,000 against a strict floor of 92 under forcing. No interval moved inward or changed both limits.

The lower limits use the .005 quantile of the exact two-sided binomial interval. Coverage and base coverage use all 4,000 attempts. Length factors, rejection and conditional coverage use shown intervals. Label counts include losses, while label coverage uses shown intervals of that label. The three positive supported groups have 3,963, 3,956 and 3,854 shown intervals. Their reported coverage changes reproduce.

**The furthest inference** is “so the interval is wide there” in `docs/technical-reference/inference.md:390–391`. The fixed law covers 3,857/3,862 shown (99.87%) and 3,857/4,000 attempted (96.425%). Selection affects the former. The direct width evidence is a 19.98% mean increase in log length over the paired base among shown intervals. Prefer that comparison. The table and “all but five” refer to positives. The treatment percentages are assignment probabilities. The learner statement follows from the laws and working regressions. These four designs establish no general result for other ratios or learners.

The grid at `docs/technical-reference/method-evidence/validation-grid.md:7–9` correctly separates the adjustment from the older base studies. The final X395 log entry agrees after rounding. The three X395 entries in `tests/canonical/recorded-before.md:146,174,189` agree with the earlier replay reading. Those legacy decisions and the earlier exploratory numbers have separate evidence.

## Provenance and test limits

The run record and brief agree on `71983abf7815ff5bd6b3acbac898b8c2d8cf2fa7`. The runner matches plan §5 on all four laws, assignment, risks, folds, repeats, pooled RR fits, learners, paired base and forced control, thresholds and the named seed coordinates (395701, law, role, index, data or split). The archive SHA-256 matches. The runner and library verdict files are byte-identical. Four timing entries of 8,000 fits sum to 0.842534 CPU-hours. The recorded environment differs from the review lock in NumPy, pandas, PyArrow and scikit-learn. The brief did not pin those versions.

Only `tests/unit/test_static_rr_interval.py` changed from the run to `1ef352e7` in the reviewed paths. Registration adds six files or edits across two commits and a merge, covering three artifacts, one test module and two pages. No library or study code changed.

The real test on scratch copies caught a changed count, .96425 rounded to .964, a false verdict, a changed failure reason, swapped records or roles, a deleted verdict column, label and status counts, label coverage, a bad hash and a changed endpoint. Even with a refreshed hash it caught a changed rejection flag, a gap and a duplicate. It accepted rounding conditional coverage to nine decimals within its relative tolerance of 1e-9. It also accepts edits to the run commit or seed root. Only the row digest is checked in `run.json`. Pin those provenance fields separately if they should be enforced.

## Commands and limits

The two audit scripts run from the workspace root under `plans/rows/X395/evidence/registration-reading/`. The pytest commands ran in `tmle` with `python -m pytest -q -p no:cacheprovider`, one numerical thread and a fresh base directory each. `cleverly.__file__` resolved to `tmle/src/cleverly/__init__.py`.

| Command or pytest arguments | Last line |
| --- | --- |
| `git diff --stat 1ef352e7 baa00fec` | 6 files changed, 73 insertions(+), 4 deletions(-) |
| `git diff --stat 71983abf baa00fec -- src tests/studies tests/unit docs` | 4 files changed, 153 insertions(+), 10 deletions(-) |
| `python read.py` | 32,000 rows, 8 cells, 22 fields each agree, all gates pass |
| `python edits.py` | Synthetic failed fit counted as a loss and miss, neither tail |
| `--basetemp=../tmp/x395design tests/unit/test_static_arm_rr_interval_design.py -k "not test_smoke"` | 4 passed, 1 deselected in 1.33s |
| `--basetemp=../tmp/x395method tests/unit/test_method_evidence.py -k "static_arm_rr_interval or static-arm-rr-interval"` | 18486 deselected in 48.62s |
| `CLEVERLY_TEST_TIER=static` with `--basetemp=../tmp/x395static --tb=line` | 15 failed, 12333 passed, 1 skipped in 266.34s (0:04:26) |
| `python tools/plans_check.py` in `plans` | plans-check: 0 error(s), 5 warning(s) |

All five plans warnings concern unavailable commits in `archive/INDEX.md`. There are no matching method-evidence cases. The dedicated test checks this study. All static failures match known local issues. Bash failed to start in 13 cases in `test_ci_scope_sites.py`. Two in `test_red_cell_ledger.py` need `continuous_time_longitudinal/longitudinal-rows.csv.gz`, marked `S` in the lean checkout. The skip was the checkout size check. These are outside X395. Installed-package checks in `test_package_metadata.py`, `test_plotting_diagnostics.py` and `test_refute_checkpoint.py` remain for CI.

I excluded the smoke test because it fits samples. No fit or protected stream was replayed. The rows lack seeds, standard errors and accelerations. They verify the observed changes but cannot independently establish the generating streams, the switch calculation, an uninterrupted single run or the original shard bytes. Full logs and raw shards were unavailable. The earlier replay was checked against its written record only.
