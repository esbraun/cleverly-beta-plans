# X313 progress

## Current state

**State.** The implementation is merged into cleverly-tmle main (PR #1317, `9d282be41fe`). Only the rerun of `few_cluster_point_estimands` is open. The rule of plan section 2 is written, tested and documented. **`clustered-arm-reference` (plan 5.1) finished on 2026-12-24 as declared, so the rule ships.**

**Its result** (cleverly-tmle 1f9daa0e, merged into the row's branch at 837c7446). Every gate and control reads as declared but one, the red declared before the run: `below` on the `site24` ATT covers 0.9363 with a lower end of 0.9325 against 0.935.
It meets the declared diagnosis: at counts under 1.3 the ATT covers 0.911, at [1.3, 2) 0.967 with a lower end of 0.963, and the ATE and both arm means pass. SE ratios of the shipped rule are 0.974 to 1.032 on the three by-cluster laws, where the
former rule read 1.12 to 1.19.

**Branches.** cleverly-tmle `claude/project-thread-751ciw`, with main taken in after #1300 and #1301.

**Open PRs.** None in cleverly-tmle. The rerun of `few_cluster_point_estimands` opens the last one.

**Running jobs.** None on Google Cloud. The rerun of `few_cluster_point_estimands` finished on 2026-12-28 (branches `claude/x151-rerun-fcpe-1` to `-15`, 736 keys at 8,000 draws, 1,228 CPU-h). Its record is on cleverly-tmle `claude/project-thread-751ciw` (`fbc862c5c77`).

**Its result.** Red cells 11,121 to 6,381. The primary ATT covers 0.959 (was 0.981). At or above the package's entries every positive passes. Four `DRTMLE` entries rise (`par`, `rr` 9 to 10, `arms3_mean` 10 to 15, `stratum_arm_mean` 15 to 20). The 4,829 lost fits equal the previous run's, key by key.

**Open before the registration.** X319 and X336 merged after the run and hide a coefficient's interval that fewer than 3 clusters decide. The coefficient fits at and above the entries are read again on today's code under [this rule](rerun-fcpe/coefficients/raise-rule.md), in the cloud container of the row's thread (2 to 4 hours). The study then stays in `reruns-pending.md` for those coefficients alone.

The first launch (d20c8782) stopped before any fit: the module lacked `PRIMARY_N`, and its configuration used a key the record owns, which would have stopped the run at the manifest, after the last fit. Both are fixed, and
`declared_run.declared` ran end to end at 40 fits a cell, twice, the second from its checkpoints. Lesson: run the declared driver itself at a small size before a brief is pinned; a smoke of the module's own functions does not reach these.

**Sizing pilot** ([study/sizing.txt](study/sizing.txt)), 20,000 fits a cell. The planned sizes stand: the predictive misses of all gates but the expected red sum to 0.003 against 0.10. The expected red (`below`, `site24` ATT, 0.935)
passes with probability 0.11.

**Departures from plan 5.1, approved by the design review.** `whole` on `site24` and `arms` on the `site` ATT are reported and not gated, because the pilot puts them at 1.07 and inside 0.98. `coverage_high` reads the kept fits, because a lost attempt
counted as a miss would hide over-coverage there.

**Finding to carry.** On `site` the ATT covers 0.924 at cluster counts of 3 or more (0.910 in [5, 8)), hidden by the average; the former rule is as short there. `siteu` ATT 0.931. The study declares it before the run, and F44 (d) takes it with the evidence page.
`docs/roadmap.md` F44 (d) says that the clustered ATT "already covered" under cluster assignment: correct it then.

**Found while implementing.** Case-control fits refuse repeats and two-phase fits refuse clusters, so those plan items cannot be reached. The former rule, rebuilt in the study as a control, gives the interval of b19edeba bit for bit on 120 fits.
A post-fit ratio after repeated splits now equals the fitted one, so it reads `supported` where the study scored the ratio.

**Decided.** Eric, 2026-12-24 07:07Z: "Accept it, F44 owns the fix", recorded in the ledger at `03b22e46480`. The card asked: accept the declared red of `clustered-arm-reference` (the `site24` ATT, a gated study) as a named exception owned by F44? He accepted the sparse-arm label on 2026-12-24 05:25Z (plan section 9, question 1), which closes the 0.2.12 exception once the revision registers.
Questions 2 and 3 are settled as recommended, unless Eric says otherwise.

**Probes of plan 5.3** (200 replicates, former rule against new; [study/probe.py](study/probe.py), [study/compare.py](study/compare.py), [study/forecast.py](study/forecast.py)).

| study | reading |
| --- | --- |
| `clustered-tmle`, `mar-attributable-tmle`, `case-control-known-prevalence` | standard errors move by 1.2% at most, no verdict turns: stand |
| `score-assessment-compositions`, `adaptive-iptw`, `inverse-weight-calibration` | their clustered primary rows do not move: stand |
| `clustered-in-sample-tmle` | 90 of 135 cells move, no verdict turns: stands |
| `in-sample-design-width` | 27 cells move. The forecast red `names_width/whole_60` is false: its `covered` is an indicator of the reason text. Stands |
| `clustered-site-composition` | two new reds forecast, `in_sample-ey1` and `stacked-ey1` of `rare_equal__j26__reported_interval` (0.909 and 0.910 to 0.903): rerun, "invalidated". X238 owns that law |
| `replicate-weight-tmle` (60 replicates) | no cell moves: stands |
| `few-cluster-arm-means` (60 replicates) | the standard errors of the clustered arm means fall by 10 to 16% at 8 to 10 clusters, where its over-wide reds sit: rerun, "fix" (R3) |
| `refuter-sampled` | no cell moves: stands |
| `few-cluster-adaptive-learners` | reporting, no label moves: stands, probe dropped |

**Revision X313 of `sparse-arm-support`** (plan 5.2, [sas/declaration.md](sas/declaration.md)) is registered at cleverly-tmle `3bdec25cec2`. Every gate passes, so the 0.2.12 exception is closed. The carry proof holds on 39 cells and 798 refits with no difference.
`outranked_below_floor` is 0, which answers finding 7 of the cross-review. The carried units ran on Python 3.13.18 and the refits on 3.13.14 (all libraries equal), which answers finding 9. The units are on plans branch `claude/x313-sas-out` @ `93a14ac6fc78`, which must stay: `provenance.json` cites it.
Rule 4' files `M1_identity`, the mutation control, and gates nothing. The registration also fixed `without_count_floor`: since `726e3575ee8` the label reads the floor in `_arm_leverage`, so the control lifts it there too.

`clustered-arm-reference` is registered at `23796e78e4b`: page, grid, roadmap owner `X313-one-cluster-arm`, support dispositions, screens and clause bindings.

**Implementation reviews** (2026-12-24). A fresh Opus review at `b9ba557202e` (no blocker, 2 majors, both in the evidence text) and the [independent review](independent-review-check.md) (majors 1 and 3) are fixed at `726e3575ee8`:
a fold-evaluated PAF takes its own slope in each fold, and the sparse-arm label of a repeated fit reads every draw. The page and F44 (d) now state the short arm means at counts of 8 or more (0.936 to 0.940 on `site` and `siteu`) and the second law of the ATT shortfall.
A re-review of that commit found no blocker and one latent case (a NaN gradient dropped its arm), fixed at `10f2349c477`.

A third fresh review at `7d484b44515` found no blocker; its ten findings (disclosure of the changed share bar, stale prose, provenance) are fixed. When the open reruns are in, only their registration needs a review.

**Release check of `few_cluster_point_estimands`** ([rerun-fcpe/forecast.py](rerun-fcpe/forecast.py)). 30 audit draws of each of the 143 draw keys that hold an over-wide red control, refitted at `726e3575ee8`. It passes: 97% of the over-wide cells clear. The reading is in `rerun-fcpe/hold.md`, and the brief is released.

**Reruns of 5.3 taken in** (merged into the row's branch).

| study | result |
| --- | --- |
| `clustered-unequal-cvtmle` | all green. The covariate pair reads an SE ratio of 1.019 (1.048 before); its owner and its support limit are gone |
| `few-cluster-fold-variance` | every cell passes from 4 training clusters and every control works. Three positive cells at 2 training clusters are red, as in the first registered run. One reads a short variance (`cluster_covariate__v2_j4`, estimated propensity), which the declared route calls a defect suspect: diagnosed as the error of a propensity fitted on 2 clusters (ratio 1.00 with the propensity known on the same draws), owner `X313-fitted-propensity-floor` |
| `clustered-few-cluster-tmle` (`ltmle_few_cluster`, laptop) | 78 of 78 green. The one red control is gone (paired upper endpoint 1.12, 1.25 before). Reported intervals cover 0.939 to 0.957 |
| `clustered-site-composition` | 97 of 104 green (99 before). Seven reds, all predicted by X238's declaration: the two forecast here are new. The declared route reads all seven as defect suspects, because `se_corrected` compares with the replaced leverage factor and `as_predicted` (one cell, 0.8853 against 0.886) with pilots under it. Diagnosed as no defect: same estimates, and a hand simulation with a right variance covers no more in any of the 16 rare cells. Clauses and thresholds unchanged; the page states it and a test pins it. Lowest coverage 0.8662 (0.8756 before). **For a next declared run:** `se_corrected` needs a new clause |
| `few-cluster-floor-stacked` | 448 of 460 rows green (420 before). The 12 reds lie at 4 and 5 clusters, below the shipped floor, all `X54-cluster-floor`. The primary passes (coverage 0.954, SE ratio 1.05; 0.974 and 1.24 before). Reads floor 6 again, and the jackknife admissible from 10 again. On `equal10` the interval covers 0.927 to 0.933 at 6 to 9 clusters, a little short, inside the bound; the page says so. |
| `few-cluster-arm-means` | 1,305 of 1,428 gated cells green (1,182 before), primary 3 of 3. All 123 reds have an owner under the declared route (`X54-estimand-floor`): 38 below a floor, 80 controls unpowered by law (56 before, because the narrower positive raises the IID-to-cluster ratio), 5 transfer checks at 4 and 5 clusters. Reads floors 6, 7, 8, 15 and 6 against the shipped 15, 15, 8, 15 and 12; all kept. At the shipped floors the arm means cover 0.915 to 0.954, lowest for fold-evaluated `TMLE` at 8 and 9 clusters, and the page says so |
| `few-cluster-floor-tmle` | 859 of 918 gated cells green (801 before), primary 3 of 3. All 59 reds are `X54-cluster-floor`'s, none at 8 clusters or more but two kinds of pooled comparison. Reads floors 5, 5, 7, 8 and 6 against the shipped 9, 9, 8, 9 and 6, so the design test's strict xfail is gone, and `X313-few-cluster-width` keeps only the keys of `few-cluster-point-estimands`. The five-covariate control that was a study defect passes now. The two new pooled reds of (B) come from the lower start: its variance is undefined at 5 clusters with five covariates. |

**Noted, no row.** The in-sample jackknife is refused by the declared rule because it fails at 5 and 6 clusters. Every single count from 7 passes, and the shipped floor is 9. Lifting the refusal from 9 would need its own declaration.

**Main** was merged at `fe88d62e352` (eccc61e254d).

**Final review and tests.** A fresh review of the rerun registrations found no blocker; its 5 majors and 12 minors, all in text, are fixed. The [repeat of the independent review](independent-review-2-check.md) found nothing that blocks, and its optional patch is taken whole at `21a9e1e6db0` (a contrast whose mean slope cancels keeps its fold slopes, a gradient that is not finite is refused). The `full` profile passed on that head.

Lesson: a rerun can invalidate a study's clause-binding witnesses, its pinned readings in another study's design test, a tutorial's stored outputs and its memory allowance. None of these is in the study's own tests. Before the PR, run the witnesses of every rerun study (`tests/canonical/property_differential.py -k "binding_witness and <slug>"`), and execute the notebooks that fit the changed route.

**Next step.** Register `few_cluster_point_estimands` when its run ends, about January 2, 2027 ([hold.md](rerun-fcpe/hold.md)), in its own PR: drop its entry in `reruns-pending.md` and the `X313-few-cluster-width` keys that clear, and add the slug's readings to the page. Then close the row.
