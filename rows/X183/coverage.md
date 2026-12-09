# X183 coverage (plan sections 2 and 3)

Pinned cleverly-tmle commit `828bb2c7`. Verdict per item: pass, finding id, or not applicable
(N/A) with the reason. Truth checks use the independent-simulator rule of `promises.md` (a gap
above 4 MC SE and above 1e-3, confirmed at a second seed), fixed before the runs. Probe outputs in
`probes/out/`; group tables in `probes/out/group-{A,B,C,D}-verdict.md`.

## C1 Promise inventory

| item | verdict |
| --- | --- |
| every promise of the `datasets/` docstrings and `docs/api/datasets.md` listed with a check | pass (`promises.md`, P1 to P42) |
| every symbol of the symbol map's `## X183` section named by a probe | pass (123 of 123: 113 in probe files, the other 10 `*_protocol` functions through the p01 tutorials) |
| tutorials: the 11 that build the shipped protocols | pass (p01, 11 of 11; one `SparseInfluenceWarning` in longitudinal-survival, owned by its row) |

## C2 Correctness

| item | kind | verdict |
| --- | --- | --- |
| every truth function against an independent simulation or quadrature (37 generators, 22 standalone truth functions, every option the docstrings name) | asymptotic | pass: no key above the rule; largest 3.40 SE with gap 5.8e-4 (`point_survival`, p43) |
| law check of every generator's frame against the docstring's law | asymptotic | pass (largest 3.29 SE, p45) |
| IPW / IPCW / AJ estimates on the shipped frame against the truth | asymptotic | pass (largest 3.05 SE, p41) |
| accuracy claims: `DGP.truth` ~1e-5, quadratures "well under 1e-10", doses "<1e-9", exact times GH | exact | pass (9.8e-6, p23; 1.3e-12, p87; 9e-15, p44), except the capped shift (1e-4, X183-F7) |
| identities (`ate = ey1 - ey0`, constant-effect equalities, `rr`, `or`, PAR/PAF, decompositions, separable effects) | exact | pass (p24, p25, p45, p61, p81) |
| `sample_*` keys | exact | pass on their definition; their documentation is X183-F5 and X183-F6 item 6 |
| docstring numbers | exact | X183-F6 items 1, 2 and X183-F7 (cutoffs); the clustered "1.0 at every covariate value" sentence checked correct (hidden mean-zero latent); all others reproduced (offers 0.072, pricing -0.1003, rules 0.7197, discharge chance ranges) |
| learned-rule and learned-regimen truths refit the fold rules identically | exact | pass (0 mismatches, p66, p68) |
| truth unchanged across seed and n; frames reproducible | exact | pass (p02) |
| arms 4 and 5 of `make_point_survival` | N/A: outside the documented `{2, 3}`; X183-F1 refuses them |
| clustered design-effect claims; node-convergence claims of population impact and discharge practices | N/A: claims about estimator fits, not truths; covered by the estimator rows' studies |

## C3 Input edge cases

| item | verdict |
| --- | --- |
| sizes 0, 1, 2, -1, 2.5, '10', True | X183-F3 |
| seeds None, Generator, -1, np.int64, 1.5, 'a' | pass (NumPy's `default_rng` errors name the problem) |
| NaN or inf parameters | X183-F3 |
| option values outside their documented sets | X183-F1 (point survival), X183-F4 (truth functions, policies, `nodes<1`); `contact_schedules_truth` refuses an unknown reference when tilts are given (pass); `nodes=1` gives a coarse truth (0.8345 vs 0.7804), user-chosen precision, N/A |
| backends pandas, polars, pyarrow | pass (p02, p05) |
| tiny n with selection (`make_longitudinal_weighted(n=1)` returns 0 rows) | X183-F3 |

## C4 Errors and refusals

| item | verdict |
| --- | --- |
| documented refusals (cluster size, family, layout, hazard scale, layout combinations, offers policy, exact horizons, tilt levels, `price_rise`, recovery offers, `grid_points`, home-support levels) | pass (p02, p03, p05) |
| undocumented inputs raise a documented type naming the argument | X183-F1, X183-F3, X183-F4; X165-F8 and X168-F2 fold into F1's fix |
| warnings | pass: none on the default path; a divide-by-zero warning only on `cluster_size=0` (X183-F1, F3) |

## C5 Support-label honesty

N/A: generators and truth functions carry no support labels. The protocols' fits are labelled by
their estimator rows; p01 replays them as the tutorials show.

## C6 Scale

| item | verdict |
| --- | --- |
| time and peak memory of every generator at n = 1e4 and 1e5 (team readmission 2e3, 2e4 teams) | pass (p04): largest 1.01 s (`make_sequential_pricing`), flat in n because the truth dominates; peak RSS 248 to 486 MB including 220 MB of import |
| scale cells of plan section 4 | N/A: the row feeds no scaling row (scope) |

## C7 API consistency and global state

| item | verdict |
| --- | --- |
| `seed` keyword-only and `backend` present on every generator | pass (p02) |
| global NumPy and `random` state untouched | pass (p02) |
| one size check across siblings | X183-F3 |
| `available()`, `GENERATORS`, `*_dgp` factories and standalone truths agree with `make_*` | pass (p05) |
| constants match frames and truths | pass (p05) |

## Findings

| id | severity | class | one line |
| --- | --- | --- | --- |
| F1 | minor | refusal, crash | `make_point_survival` does not check `arms`, `n_times`, `cluster_size`, `grid` (negative "risk" on a negative grid) |
| F2 | minor | docs | `make_point_survival` `grid=None` default and "no dropout at node 1" are wrong for some options |
| F3 | minor | api, refusal | sibling generators read bad sizes and non-finite parameters differently |
| F4 | minor | refusal | truth functions and policies accept impossible values |
| F5 | minor | docs | `make_biased_sample` `sample_*` and `ate_selected` semantics |
| F6 | nit | docs | six docstring numbers and comments |
| F7 | minor | docs | two truth-precision claims not met (`two_decisions` cutoffs 4e-5, capped shift 1e-4) |

No blocker or major: no fix-table entries. All seven go in one X183 minors PR to cleverly-tmle.
