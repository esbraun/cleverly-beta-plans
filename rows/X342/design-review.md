# X342 design review, before the run

**Verdict: queue after fixes.** The laws, cells, sizes, seeds and gates of both studies are sound. Two code fixes in S2 are needed so that its result can pass the shared evidence tests when it is registered. Neither fix changes a law, cell, size, seed, threshold or row.

Reviewed: cleverly-tmle `e2bcbdb6`, against plan rev 3. Counts: 0 blockers, 2 should-fix, 4 nits. The probes are in `/tmp/x342-design-review/`.

S1 is `band-t-reference-stochastic`. S2 is `in-sample-design-width-clusters`.

## Pass probabilities, recomputed

I used my own exact (Clopper-Pearson) bounds, a normal law for the SE ratio and a beta-binomial law for coverage (`pp.py`). "Predictive" means that the pilot's own error is carried through.

| gated cells | replicates | pass probability when the estimator is right | control power | smallest cell size seen |
| --- | --- | --- | --- | --- |
| S1 `t` band | 5,600 | 0.989 predictive at the pilot's 0.944; 0.9997 with the plan's pilot pooled in | see the next row | 124 followers and 53 events or non-events in the smallest of the three constant plans; 6 rows in the smallest W, A1, L2, A2 cell (60 draws) |
| S1 pointwise control | 5,600 | 1.000 | 1.000. It passes at an observed coverage of 0.942 or less, and the plan's pilot read 0.652 | same fits |
| S1 primary, 13 rows | 2,800 | at least 0.989 when every coverage is 0.93 | none needed | same law |
| S2 `j40`, 5 targets | 28,000 | 0.9997 predictive | shrunken SE 1.000 | 40 clusters, 3,827 rows, 1,387 events or non-events per arm |
| S2 `j50`, 5 targets | 28,000 | 0.9999 | 1.000 | 48 clusters, 424 rows, 162 events |
| S2 `j68`, 5 targets | 28,000 | 0.9997 | 1.000 | 49 clusters, 598 rows, 219 events |
| S2 `j80`, 5 targets | 28,000 | 0.9999 | 1.000 | 40 clusters, 800 rows, 273 events |
| S2 `j110`, 5 targets | 28,000 | 0.9999 | 1.000 | 41 clusters, 820 rows, 344 events |
| S2 `j68_wide` | 8,000 | 1.000 | 1.000. Pilot ratio 0.781, ceiling 0.95 | the clusters of `j68`, with no redraw |
| S2 primary, 5 rows | 2,800 | at least 0.995 when every coverage is 0.93 | none needed | as `j50` |

The S2 sizes are the smallest arm over 150 unconditioned draws, of which I kept those that qualify (`probe.py`).

| study | sum of misses | joint pass probability |
| --- | --- | --- |
| S1 | 0.022 | at least 0.978 |
| S2, committed pilot | 0.005 | at least 0.995 |
| S2, the plan's less favourable pilot | 0.029 | at least 0.971 |

Both studies clear 0.90.

**The S1 primary at 2,800 is justified.** At 1,000 replicates one coverage floor misses with probability 0.022 at coverage 0.94, 0.091 at 0.935 and 0.245 at 0.93. The two registered source studies read 0.930 to 0.9525 on this law. So the 13 misses at 1,000 would sum to at least 0.29 if every coverage were 0.94. At 2,800 they sum to 0.011 at 0.93.

## Findings

### 1. Should-fix. The declared truth of the ten ratio cells is on the wrong scale

- **Where:** `tests/studies/in_sample_design_width_clusters_properties.py`, `DeclaredLaw.truth()` against `_fit_replication`.
- **What:** the rows of `rr` and `or` record the truth on the log scale (0.2231 and 0.4055). `DeclaredLaw.truth()` returns 1.25 and 1.5. The shared test `test_each_committed_truth_is_the_declared_laws_integral` (`tests/unit/test_method_evidence.py`, `_truth_findings`) compares the two for each registered study.
- **Evidence:** I ran `_truth_findings` on 60 smoke replicates per design. It reports 10 findings, one for each `rr` and `or` cell. S1 gives none.
- **Effect:** the rows and the verdicts are right, because estimate, truth and SE share the log scale. Registration would fail. The properties module would then change after the run that its manifest hashes.
- **Smallest fix:** return each truth on the scale that `law.reading` uses, for example `{t: float(np.log(v)) if t in law.RATIOS else v for t, v in law.TRUTH.items()}`. Add a design test that compares each smoke row's `truth` with `cell.dgp.truth()[cell.estimand]`.
- **Changes the declaration:** yes, the declared truth of ten cells. No row or verdict changes.

### 2. Should-fix. `NARROW_CEILING` is a number, and the shared verdict test indexes it by cell

- **Where:** `in_sample_design_width_clusters_properties.py:62` and `tests/unit/test_method_evidence.py:1512`.
- **What:** the shared test reads `declared.NARROW_CEILING[row.cell]` for every `narrow_past_limit` row. The three sibling studies declare a mapping. This study declares `0.95`.
- **Evidence:** `NARROW_CEILING["j68_wide"]` raises `TypeError: 'float' object is not subscriptable`.
- **Effect:** the test errors once the study is registered, so the control's published verdict is not rechecked.
- **Smallest fix:** `NARROW_CEILING = {"j68_wide": 0.95}`, indexed by cell in `summarize_properties`, `_narrow_rule` and the design test.
- **Changes the declaration:** its form only. The threshold stays 0.95.

### 3. Nit. No code turns the summary into the input of `studied_clusters`

`studied_clusters` reads one verdict per design. The step from `properties.csv` to those verdicts ("all five targets and the shrunken control") exists only in prose, in `regenerate.py`. A short function that groups the gated rows by the design prefix, with one test, would let code read the whole rule. It changes no rule.

### 4. Nit. The wide control differs from `j68` in more than its width

`j68_wide` also uses the constant propensity and no redraw. I checked that these do not cause its low ratio (`probe.py`, `probe2.py`):

| design on the clusters of `j68` | draws | ATE SE ratio |
| --- | --- | --- |
| 3 columns, constant propensity, no redraw | 1,500 | 0.958, standard error about 0.019 |
| 3 columns, constant propensity, redraw | 4,500 | 0.982, standard error 0.010 |
| 3 columns, logistic propensity, redraw, same draws | 4,500 | 0.995, standard error 0.010 |
| 21 columns, constant propensity, redraw | 1,500 | 0.809, standard error about 0.019 |

The width accounts for the shortfall. With 3 columns the control would not clear its ceiling, because the upper end would be about 0.98. One sentence in the docstring is enough. It does not change the declaration.

### 5. Nit. The design tests leave out clauses whose miss is close to 0

- The S1 sum omits the pointwise control.
- Both sums omit the 0.80 to 1.20 SE-ratio clause of the primary.

The pointwise control passes with probability 1.000. The source studies read primary SE ratios of 0.964 to 1.009, with a standard error near 0.014 at 2,800 replicates. So the totals do not move. Add the terms, or say in the docstring that they are omitted. It does not change the declaration.

### 6. Nit. The S1 declaration differs from the plan in two places

- The primary has 2,800 replicates and the plan says 1,000. This is justified above.
- A red pointwise control also narrows the row. The plan names only the band cell. The declaration is the stricter reading.

Record both in the plan or the progress log. It does not change the declaration.

## Checks with no finding

| check | evidence |
| --- | --- |
| S1 truths | My own g-formula sum over the 72 support points gives low 0.53125, standard 0.5, high 0.5, taper 0.484375 and mix 0.482421875. These five means and their four contrasts match exactly. I did not recompute `step_down` and `respond` |
| S1 positivity | The smallest treatment probability is 0.25 at each node |
| S2 truths | The uniform cluster risks have means 0.4 and 0.5 in both laws. So ATE = 0.1, RR = 1.25 and OR = 1.5 |
| S2 conditioning | The redraw uses treatment alone, before any covariate or outcome is drawn. Cluster risks are independent of treatment, so the truth does not move |
| S2 population | On 750 draws, `qualifies` agrees with "shares differ and the fit reads `T12`" every time. In `j40`, 8 of 150 draws have shares that do not differ. They read `T12` under the limit for equal shares and need no pair, so leaving them out is right |
| S2 designs rest on the pair | 3 columns on 40 to 110 clusters exceed 0.02. The design test logs the library's own width, and it passes |
| `ratio_miss`, `coverage_miss`, `ratio_spread` | Sound. My calculation agrees. The spread of about 0.71 also matches the committed interval widths of the parent study. The plan's sum of 0.062 used a larger assumed spread |
| pilot | I reran the 4,000 draws of `j80`. All five rows repeat the CSV. I did not rerun the other pilots |
| something to measure | The S1 gate reads the `t` band's own joint coverage, which is what the row licenses. It does not separate the two references, and the declaration says so. The S2 gates read all five targets |
| primary scale | The smoke run reads `rr` and `or` on the log scale |
| seeds | No seed repeats within a cell, and none is shared by run and pilot of a cell. S2 `j50` shares none with the S2 primary. The S1 run, pilot and primary share none. Pilot keys all have length 3 and a nonzero root, so no key is another one padded with zeros. No other study module declares the new roots |
| verdict code | Every declared cell gets a row and a verdict. The declared failure rules and the study's verdicts agree on 7 scalings of each study, with 0 disagreements |
| lost replicates | With 5 of 6,000 `j50` replicates lost, every clause of the six gated cells is read and holds. `label_supported` has no rule, as a reported family should |
| module lists | The provenance tests of both design modules pass |
| shared engine | Before and after the commit, the two registered studies have the same run and pilot keys, declared cells and records, and the same rows for the first replicate of each cell |
| driver | A 12-replicate smoke of each `regenerate.py` writes all primary artifacts and a manifest. It stops only on the performance gates, as 12 replicates must |
| red-cell reading | It matches the plan apart from finding 6. `studied_clusters` implements the prose for every pattern in the design test |
| nuisances | All arms use correctly specified parametric models or the observed share. No cell gates or labels a learner |
| tests | The two new design tests and `test_band_t_reference_design.py`: 103 passed |

I did not run the full suite, the shared evidence tests against registered copies of these studies, or either study at size.

## Remediation

At cleverly-tmle `26c1458e`. No law, cell, size, seed, threshold or row changed.

| finding | answer |
| --- | --- |
| 1 | adopted: the declared truths of `rr` and `or` are on the log scale, with a test of every row |
| 2 | adopted: the ceiling is a mapping by cell |
| 3 | adopted: `design_verdicts` feeds `studied_clusters`, with a test |
| 4 | adopted: stated beside the control |
| 5 | adopted: the pointwise control and the SE-ratio screen are in the sums or explained |
| 6 | adopted: recorded in [plan](plan.md), section 5 |
