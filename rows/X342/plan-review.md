**Verdict: amend then implement.**

# X342 plan review

Read: plan rev 1 at plans `2957f1a3` (the plan's own commit), code at cleverly-tmle `36006ebb`, scope test at `1bc3063d`.
Counts: 0 blockers, 3 majors, 6 minors, 0 nits.

No decision is reversed. The five scopes are right on the numbers, and no fit that I found breaks a label that the plan keeps.
The three majors are a false step in the argument for `T12`, an S1 fit that cannot see the `t` reference, and replacement
numbers for the `T12` limits that the shipped code does not produce.

## How the numbers were made

Commands run from the cleverly-tmle root, with `OMP_NUM_THREADS=1`, `PYTHONPATH=/tmp/x342-review:.` and `.venv/bin/python`. The
reviewer's main scripts are in [pilot/review](pilot/review/) and [pilot/g08_13.py](pilot/g08_13.py). "Ratio" is the mean SE over the empirical SD. Its Monte Carlo SE is about 0.013 at 3,000 draws.

| ref | command | what it runs |
| --- | --- | --- |
| R1 | `rows/X342/pilot/{pp,c11,t31c}.py` | the plan's own scripts |
| R2 | `misc.py` | registry fields, `licenses()` after the narrowing, clusters treated whole at unequal shares, 40-cluster draws |
| R3 | `runb.py` | unbalanced clusters treated whole, and the parent `T12` study's laws on current code, 3,000 draws each |
| R4 | `g08b.py` | S1's fit, the static study's fit, and one fit with all their plans (13 members), n = 2,000 |
| R5 | `hardrun.py R cell` | other laws that `T12` labels with 3 columns |
| R6 | `t31.py`, `c11b.py`, `c11g.py`, `g08a.py`, `ctlrun.py` | attempts to break the "same numbers" rule, the `g_bounds` control, the band labels, the S2 control |

## Verified plan claims

| claim | result |
| --- | --- |
| `ctmle.py:982`, `results.py:2071`, `cluster.py:1929`, `_support_rows.py:3988` | correct |
| `C11.binary`: same numbers with and without P4 | holds. R1 gives a largest difference of 0. R6 adds 20 fits at n = 60 to 200 with rare or common outcomes: 0 differ, and the 6 that raise do so both ways |
| `T31`: same ATE and percentile limits with P2 and P3 added | holds. R6: 15 of 15 fits identical at n = 60 to 400 and event rates from 3%, with 200 of 200 refits usable each time |
| the rule must exclude a band | correct. The critical value reads every member |
| `G08.cross_fitted`: no label changes | holds. R6: a fit with a stochastic plan reads `experimental` today, and a static one `supported`. R2: the new `kind_families` keeps static fits and drops stochastic ones. A band that `CausalStudy` narrows to a subset is always experimental (`study.py`, `_NARROWED_BAND`), so no static-only band of a mixed fit loses a label |
| the `T12` limits are stale, and the committed minima are 0.953, 0.959, 0.956 and 1.047, 1.056, 1.020 | correct as a reading of `properties.csv`; see finding 3 |
| S2 conditioning reads no outcome | correct. The tier reads `_effective_cluster_count` (weights, clusters, arms) and not `df_count`, which reads the curve. Shares are independent of the outcome risks, so the truth is unchanged |
| 40 clusters of 20 or 60 rows never qualify | R2: 0 of 300 and 0 of 300; at 200 rows, 266 of 300 |
| S2 misses sum to 0.078, and to 0.19 at 12,000 | R1: 0.0782 and 0.1943 |
| S2 control 0.782, coverage 0.884 | R6: 0.7821 and 0.8835 |
| S1 pass probability above 0.999 | R1: 1.0000 |
| costs, S1 0.5 and S2 2 CPU-hours | consistent with the pilot timings |

## Findings

**1. Major. The edge of the `T12` row does not stop at 80 clusters.** Section 2 says that the edge runs from 40 clusters with equal
shares to 80 clusters treated whole, and that S2 measures the rest of it. This needs a mean treatment share of 1/2. The count is
the smaller arm's, so clusters treated whole at a share `p` stay in the row down to `40 / p` clusters. The pair matters up to 149
clusters, because 3 columns are inside the .02 limit from 150.
- Evidence (R2): 60 of 60 fits read `T12` and `supported` at each of 110 clusters (41 treated), 140 (41) and 149 (42). All rest on the pair.
- They look sound (R3): ratios 0.971 to 0.996 at 41 of 110, and 0.981 to 1.006 at 40 of 140; coverage 0.944 to 0.951.
- So the label survives, but neither study measures this part of the edge and the stated reason is false.
- Fix: state the edge as `J / (1 + v)` in the smaller arm, with `v` not bounded by 1. Add a fourth gated cell with 41 of 110
  clusters treated whole, five targets, sized with the others. It needs no redraw. Do not only reword the text: the pair would then
  keep a label that no cell covers.

**2. Major. S1 cannot see the `t` reference it is meant to license.** Its fit has little for the reference to correct.
- Evidence (R4): the median smallest df is 108 in S1's fit and 64 in the static study's fit. In the plan's pilot the normal
  reference reads 0.9508, so it passes S1's gate with probability 1.0000. The `t` band's pass would say nothing about `t`. In the
  static study the normal reference reads 0.9371 and `t` 0.9461.
- The harder fit is one a user would run: the static study's five plans with `mix` and `taper` added. `G08.in_sample` labels its
  `t` band `supported` (R6). At 2,000 draws (R4), 13 members, smallest df 63: `t` 0.949, normal 0.940, pointwise 0.652.
- Fix: gate that 13-member fit at n = 2,000, and keep the plan's fit as a second cell or drop it. At 5,600 draws the pass
  probability is 0.9997 from my pilot, and the cost is about 0.8 CPU-hours. Report the paired gain of `t` over normal with its interval, as
  `band-t-reference` does. Repeat the pilot on the study's own streams.

**3. Major. The new `T12` limits would quote numbers that the shipped code does not produce.** Item 5 of section 3 copies the
lowest SE ratios 1.047, 1.056 and 1.020 from a run that `recorded-before.md` (line 110) marks as older than X313, whose probe moves
the clustered SE by factors of 0.951 to 1.
- Evidence (R3), the same laws on current code at 60 clusters, 3,000 draws. Lowest ratio of the five targets: 0.984 (equal), 0.982 (informative)
  and 0.978 (cluster-randomized), against 1.047, 1.056 and 1.020. The lowest coverage on equal clusters is 0.944, against 0.953.
- The old text is wrong too, but it does not claim that the interval errs wide. The new text would, and so does the study page.
- Fix: keep the recorded coverages only with the words "recorded before X313, which narrows the interval by up to 5%", and do not
  call the interval wide. The test that reads `properties.csv` should also require this note while the ledger holds the entry. The
  study stands and needs no rerun, because no verdict turns.

**4. Minor. The 80-cluster fallback rests on the ATE alone.** Section 5 says that the pair answers for five targets and that the
parent study gated the ATE alone, yet a red `j68` sends the pair to 80 on that study. Its arm means there are reported only
(coverage 0.945 and 0.944). Fix: with the cell of finding 1 in place, declare what the pair becomes for each red pattern, and add
`whole_80` with five gated targets or drop the pair when no gated cell is left.

**5. Minor. Some labelled laws are harder than every S2 cell, though none fails the gate.** R5, `rare`: 55 clusters of 20, shares U(.1, .9),
cluster risks averaging 1/15 and 1/10, 5,000 draws, all labelled. Coverage of `ey0` is 0.932 and of `ey1` 0.941, against 0.943 for the lowest
S2 pilot reading. With no covariates in either model, `ey0` still covers 0.935, so the width is not the cause and the pair is not at fault. Other
laws (stronger clustering, unequal sizes, confounded shares, a low mean share) gave ratios of 0.975 or more wherever I ran 4,000 or more draws.
Fix: the limits name what S2 fitted: equal clusters, risks near 0.4 and 0.5, covariates that affect neither treatment nor
outcome. The existing limit "No observed cluster-level covariate" also becomes false for S2 and needs a rewrite.

**6. Minor. The `C11.binary` control may not differ.** R6 (`c11g.py`): on two draws, `g_bounds` of `auto`, (.01, .99) and (.02, .98) give
bit-identical results, because nothing is truncated. (.05, .95) and (.2, .8) differ. Fix: name (.2, .8) in the plan, and assert that
the fit with P4 does report `ey_obs`, `par` and `paf`, so the test cannot pass on two equal requests.

**7. Minor. S2 omits a clause and part of its sizing input.** The parent's calibration rule also requires the bias inside .25 SD
(`in_sample_design_width_properties.py`), and section 5 leaves it out. The control readings (0.782, 0.913) are in no committed
file, although the design test is to size "with the controls" from the committed pilot. Fix: declare the bias clause, commit the
control output, and add the primary and `supported`-share readings to the sum or say that the share is not gated.

**8. Minor. The red branch of S1 touches the default band too.** `kind_families` has one entry for the `band` kind, so narrowing
it on `G08.in_sample` also narrows the default band, whose own cell fitted stochastic plans. The label stays experimental through
the shortfall, but the scope test would then differ at `G08.in_sample normal`. Fix: say so in the red reading, with the `KNOWN`
entry or a separate scope for each reference.

**9. Minor. Missing from the edit list.**
- `test_band_cell_mapping.py` needs more than a pin: `t_mapping_problems` accepts only the directory `band_t_reference`, requires
  its slug, and compares the table with that study's `CELLS`. Each must read the study that a cell names, with a control that a cell of an uncited study fails.
- The builder needs a map from a cell's directory to its slug.
- The `G08.in_sample` shortfall text cites `band-t-reference` alone, and so does the `band-finite-sample` entry of `docs/roadmap.md`. Both should name S1.
- `inference.md` says "eleven plain fit shapes" and lists arm means and ratios as not measured. Both change.

## Checks with no finding

- **Nuisance standard.** No learner ships, no key or label reads one, no gate certifies one, and no page recommends one.
- **Slug change.** Only `G08.in_sample` gains evidence. The scope test reads cited studies, so S1 must be registered in the same change, as planned.
- **Scope decisions.** `C11.binary` and `T31` are earned by equality, not by argument. Narrowing `G08.cross_fitted` costs no label.
  No decision trades quality for study time.
- **Plots and assessment.** No new estimator, target, option or key value, so no new entry is owed.
- **S2 red reading.** The cells and thresholds are fixed before the run, apart from finding 4.

## Remediation, rev 2

| finding | answer | section changed |
| --- | --- | --- |
| 1 | adopted. The edge is stated for the smaller arm, with no upper bound, and `j110` (41 of 110 clusters treated) is gated on five targets | 1, 2, 5 S2 |
| 2 | adopted. S1 fits the 13-member set and drops the five-member fit | 5 S1 |
| 3 | adopted. The limits quote recorded coverages with the X313 note and no SE ratio, and the page is corrected where it says "errs wide" | 3 item 5 |
| 4 | adopted. `j80` is a gated cell on five targets, and the pair goes when no cell is left | 5 S2 |
| 5 | adopted | 3 item 6 |
| 6 | adopted | 4 |
| 7 | adopted. The share is reported and not gated | 5 S2 |
| 8 | adopted, with a `KNOWN` entry | 5 S1 |
| 9 | adopted | 3 items 1 and 7, 7, 8 |

With 25 gated readings the size rose from 20,000 to 28,000 replicates per cell.
