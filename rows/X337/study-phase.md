# X337 study phase

Branch `claude/project-thread-31bgud` of cleverly-tmle, cut from the library branch and merged with it at `d91b0ea1`. It holds the study, the
screen and the label rows whose evidence they decide.

## State of each part

| part | code | state |
| --- | --- | --- |
| size pilot | `tests/studies/outcome_floor_targeting_pilot.py` | done, 16,200 samples and none lost, [brief](brief-pilot.md) |
| new study | `tests/studies/outcome_floor_targeting.py` | registered at `8ae8ec3f` of the study branch, [brief](brief-study.md) |
| derivative C-TMLE (plan 5.3) | `ctmle-derivative`, property cells at "auto" | rerun and registered at `e59fdeb8` of the study branch; 21 of 21 property cells, 6 of 6 truth tests and 3 of 3 comparisons pass |
| screen of the registered studies (plan 5.2) | `tests/diagnostics/x337_outcome_floor/screen.py`, list in `studies.csv` beside it | read, [brief](brief-screen.md); probe: [brief](brief-probe.md), three shards |

## Choices made here

- **No full replay.** Plan 5.2 replays every gated cell that shows no clip. That costs as much as rerunning every study. The screen instead fits
  the first draws of every cell with the library before the change (`1cc77dba`) and after it, and probes the cells that move. Every study that can
  move gets a row in `recorded-before.md`.
- **The start control** reads the mean of one named risk, the untreated one. In trial fits the start lies about one SD from the targeted estimate in all
  six tree laws. In `tree_causes` no trial walk converged at either floor, so the gates on convergence show little there.
- **`near_4000` reads the dropped clip, not the floor.** Its low arm has about six events, so the pair stays at the cap. `near_20000` reads the
  floor, and the pilot checks that 95% of its pairs lie under the cap.
- **The logistic hazard** of the `hazard` cells replaces the pilots' capped exponential, so that the fitted cell is correctly specified.
- **The rule is frozen in the declaration:** the pair, its cap, and the loss slack of .1% in the hazard walks.

## What the size pilot showed

- No fit of a tree hazard cell ran away, at either floor. Every control missed its limits as it must. The walks converged at least as often as with the old pair,
  but for `tree_onestep` (.454 against .461, 1,000 fits).
- **`cost_fitted` moved from 5,000 to 20,000 rows, before any declared draw.** At 5,000 rows the SE ratio of the untreated mean was .937 in the pilot's 2,000
  samples and 1.015 in 1,500 others. The few costly rows with a small propensity make both the SE and the spread erratic, so no count of samples
  settles a band of .07. At 20,000 rows the three ratios are .974, 1.015 and 1.032. The band did not move.
- More samples: `cost_fitted` 12,800, `hazard_fitted` 6,400, the six tree hazard cells 3,000, `near_fixed` 9,000. Every gate then passes with probability .988 or
  more.
- **`visits_fixed` is reported and not gated, and it does not cover.** With two visits and an outcome nearly fixed by a covariate, the ATE at the new rule has a
  bias of .36 SD and covers .78 of 100 samples. Without the residual term it is 1.37 SD and .52. Every such fit takes the few-events label, so it reads experimental.
  The page must say so.

## The rerun of `ctmle-derivative`

Its primary estimates repeat the committed ones, and its standard errors are up to 2.2% smaller. X337 is not the cause. Four fits, the three largest shifts and the
one whose coverage changed, were refitted at three commits. `daf64b25`, which wrote the old record, gives the old standard errors. `1cc77dba`, the library before X337,
and the study branch both give the new ones. The cause is the smaller leverage correction for sparse arms of X151, which `recorded-before.md` already named for
this study with factors of .978 to 1.000. That row is gone, since the study has now run.

## The declared study

Run, merged and registered on `claude/project-thread-31bgud` of cleverly-tmle at `8ae8ec3f`. Page: `outcome-floor-targeting.md`.

- Shards: `claude/project-thread-jxqnd9-ckpt` at `5d6c03b7` (28,274 keys), `claude/project-thread-ul14xj-ckpt` at `9a62506c` (28,265),
  `claude/project-thread-fogzoq-ckpt` at `3e353729` (28,261). Each stopped once or twice and resumed from its checkpoints at the same commit.
- 106 of 108 gates pass, and all 23 controls fail as declared. The two red gates are the SE ratio (.949) and the coverage (.9275) of one estimate, the untreated
  risk by visit 1 in `hazard_fitted`.
- **Diagnosis: few events, no defect found.** About 20 events, worth 13 under the inverse probability weights. The oracle has about half of the lost coverage
  on the same samples. Targeting adds .75 points, and its cost to the SE falls from .56% to .20% at four times the rows. At 80,000 rows the published
  fit covers .951. The floor moves the estimate by at most .001 SE. Tables and script: `tests/diagnostics/x337_outcome_floor`.
- **Published under `reporting`**, owner row `X337-few-events`. The shards ran under `gated`. The merge accepts a later commit that changes only that
  word and files that no fit reads (`policy_change` in `tests/canonical/primary_shards.py`), so nothing was refitted.
- Three independent reviews. The last one found no blocker or major.

## What the screen shows

All 4 shards are read (236 studies), all with the tool at `df7b4bcf` or later, which ignores wall-clock columns. Archives:
`claude/project-thread-0bl39l-ckpt` at `60f17fc1`, `claude/project-thread-34tmpl-ckpt` at `41219391`, `claude/project-thread-shyx50-ckpt` at `38318610`,
`claude/project-thread-bqifhe-ckpt` at `f49d03a4`.

- 27 studies have cells for the probe, 1,230 cells in all, about 60 CPU-hours: [the probe brief](brief-probe.md), in three shards.
- The largest shifts are in few-cluster DR-TMLE cells (1.03 SE at 5 clusters, .72 SE at 8), in the in-sample controls that are meant to fail (.65 to .97 SE), and in
  DR-TMLE projections with a declared treatment (.39 SE). Coverage changed on some draw in 61 cells, all but one of them with few clusters.
- `learner-assessment-longitudinal`, `long-horizon-sdr` and `long-horizon-categorical-ltmle` read "defect": some draws have no standard error, in both trees alike.
  The library withheld them before X337, and their rows in `recorded-before.md` say so.
- `learner-assessment-reassignment` reads "incomplete", since its own runner writes its cells. Read by hand: three samples of each of its 19 arms at both versions, with 10 refits a sample.
  One of the 57 changes, by less than 1e-6, and no verdict does.
- 32 of the 58 studies that move need no probe: no estimate moves by more than .002 SE there and no interval changes whether it covers. One of them was rerun already (`ctmle-derivative`), one waits in
  `reruns-pending.md` (`few-cluster-point-estimands`). The others have their rows in `recorded-before.md` and their page notes, at `60ba3cf3` of the study branch.
- `structural-nested-mean` reads "defect" as well: its six two-fold cells are refused in both trees alike, by a guard newer than the record. Its other cells do not move.
- **The screen fits the committed draws.** Each of the 15,101 primary estimates of the old tree with a standard error equals the committed one to 1e-6 SE, except in `blip-projection-ladder`. In 27 of 158 studies some
  property estimates of the old tree differ from the record, mostly in band cells and by at most .27 SE outside the studies with a missing standard error, `blip-projection-ladder` and `variable-importance`.
  X337 cannot be the cause, since the old tree has none of it.
- **Open, not X337:** in `blip-projection-ladder` the learned estimates of all 17 samples differ from the record by up to .35 SE, with no bias to one side. Its row in
  `recorded-before.md` says that no point estimate moves. Both trees of the screen agree with each other, within 2e-5.
- **Shard 4** (78 studies): 33 studies move, and 15 of them have cells for the probe, 264 cells: shards 4 to 7 of [the probe brief](brief-probe.md). The largest shift is 1.92 SE, in
  `longitudinal-mtp`. The coverage of one interval changes. `long-horizon-ltmle` reads "defect": five draws have no standard error in both trees alike, as its row in `recorded-before.md` says.
- `deep-ltmle-stack` was taken out of the screen, since the tool does not capture its property loop. Read by hand: five primary and five property samples at both versions. The primary estimates are
  equal to the last digit. Two secondary arms (`JS0`, `XS2`) move, by at most .00012 SE.

## What the probe shows

- Shard 1 (`claude/project-thread-2qhz8i-ckpt` at `a7d2637c`): every verdict stands in `canonical-ltmle-competing`, `canonical-ltmle-competing-crossfit`, `canonical-multi-arm-drtmle`,
  `drtmle-foldwise` and `drtmle-foldwise-n1500`. The rate and noise-control cells of the two competing-risk studies are derived from the fits. Their readings lie far from their limits.
- `few-cluster-arm-means`: every verdict stands (759 cells). Eight cells change status through one sample with four clusters and no event, whose estimate is now withheld as `constant_arm_cell_plugin`.
- Shard 2 (`claude/project-thread-f6xayy-ckpt` at `a9d8e516`): none of its 11 studies needs a rerun. Two verdicts lie so near a limit that a resample of the draws changes them, and the change moves them by
  less than their noise: the bias interval of `canonical-drtmle` `treatment_correct/ate` (.00492 against .00498) and the slope cell of `projection-methods` (read on 300 draws; 100 gave a false alarm).
- Shard 3 (`claude/project-thread-5amm8k-ckpt` at `ce4e9ac4`): none of its ten studies needs a rerun.
  - `few-cluster-floor-tmle`: the change withholds the `DRTMLE` interval as `separated_score_plugin` on five of 100 draws of `drtmle_known__equal10__j4__t_reference`, and the study counts a withheld
    interval as a miss. So that cell would likely fail its .90 bound. No rerun: the interval is withheld by design, the count of 4 already fails on the other size law, and the shipped floor is 9.
  - `survival-node-bounds` showed a library defect. 28 of 300 fits of the hazard model with node bounds no longer converged, against none before: the likelihood check (`loss_limit` in `hazard.py`)
    refused correct Newton steps. Fixed at `d6dc58b6` of the library branch. All 300 draws were refitted there: every fit converges and every estimate and standard error equals the one before the
    change. The fix changes no walk without node bounds, so the other probe readings hold.
- Shard 6 (`claude/project-thread-gec1dw-ckpt` at `4598f825`): `stratified-drtmle-foldwise` stands. Single estimates move by up to 1 SE, the mean by at most .007 SE.
- Shard 7 (`claude/project-thread-dugk8x-ckpt` at `5cc515c5`): 12 of its 13 studies stand, and **`longitudinal-mtp` needs a rerun** ([brief](brief-rerun-mtp.md)).
  - Its control `crossfit_overfitting/in_sample_control` must understate the standard error (ratio below .75) and cover at least .15 less than the cross-fitted fit. On 300 draws the ratio goes from .66 to
    1.18 and coverage from .65 to .96. The cross-fitted fit does not move.
  - Why: the learner reproduces every outcome in sample. The old fixed clip at .0005 turned that perfect fit into false residuals, and targeting then moved the estimate by about 1.7 standard errors. The
    resolved floor does not clip it, so the estimate is the plug-in. The control failed because of the clip and not because of overfitting.
  - The rerun will most likely publish the control red. No support row cites the pair: the `G10` rows cite `interval_calibration`. A control that shows overfitting under the new floor needs a new design.
- Shards 4 and 5 (`claude/project-thread-o2q9ek-ckpt` at `f6acb7e0`, `claude/project-thread-13sia1-ckpt` at `811c2a58`): `cumulative-bound-rate` stands. No estimate moves by more than .0012 standard
  errors. One fit of a draw writes every cell of this study, so both shards fitted the same draws, and their results are equal to the last digit. Split such a study by draw and not by cell.
- **All seven shards are read.** 92 studies move in the screen. 89 have their X337 row in `recorded-before.md` at `173c6ca0` of the study branch. `ctmle-derivative` was rerun, `few-cluster-point-estimands` waits
  in `reruns-pending.md`, and `longitudinal-mtp` was rerun.
- **Six studies that `main` added later are screened** at `768035f6` of the study branch (base `ad1a0f39`, head `3267dcb4`; 5 to 25 draws a cell, every cell). `learned-rule-fold-covariance`,
  `replicate-thin-projections`, `in-sample-design-width-clusters`, `snmm-few-rows` and `band-t-reference-stochastic` do not move. `few-cluster-longitudinal-msm` moves in 1 of 25 draws, by 4e-5
  standard errors, and is in `reruns-pending.md` already. No probe, ledger row or page note is needed. A study that `main` registers before the merge needs the same screen (minutes each).
- **The rerun of `longitudinal-mtp` is registered** at `70b16911` of the study branch (runner commit `922092f2`, about 5.5 hours, no failed fit). One verdict changes, as projected.
  - `crossfit_overfitting/in_sample_control` is red: SE ratio 1.199 (99% 1.177 to 1.221, ceiling .75), coverage .9604, paired coverage gain .009 to .020 (floor .15).
  - The cross-fitted cell is unchanged (SE ratio 1.162) and passes its own rule. It is red through the joint clause of its family.
  - Every other cell keeps its verdict. Truth is 44 of 44 and paired 22 of 22.
  - Owner: the roadmap row `X337-overfitting-control`, which closes with a new in-sample control. Margins unchanged. No support row cites the pair.
  - A cell that turns red also needs an entry in `tests/studies/evidence/support_dispositions.py`, which the ledger tests do not say.

## The few-events label

Set per estimate since `f48f605a` of the library branch. Counts at that commit for the marked cells with a positive or primary role in shards 1 to 3, 10 draws a cell, each study row
matched to the label of the estimate that wrote it. An earlier count (12-27) marked a cell when any fit on its sample took the label, so it read controls too. It is void.

- More than half of the draws: `boot_rmst_survival` (8 of 10) and `boot_risk4_survival` (6 of 10) of `full-refit-bootstrap-and-derived-contrasts`. The law has four
  visits and 1,000 rows, so the last visits have few events. The library thread decides how their support rows read.
- Fewer: `canonical-ltmle-competing` (up to 4), `canonical-ltmle-competing-crossfit` (up to 3), `canonical-stratified-incremental-msm` (3),
  `canonical-ltmle-survival` (1), and two cross-fitted bootstrap cells (1).
- None: `cross-fitted-longitudinal-msm`, `boundary-node-ltmle`, `survival-node-bounds`, `continuous-time-longitudinal`, and the five few-cluster studies. The estimates of the few-cluster studies
  match no support row, so they read experimental without this label.

## Label rows

- **C10** (derivative C-TMLE) matches the default and cites the property cells alone. The comparison with R keeps .995 and says that it does not cover the
  default. The rerun landed and passes.
- **G27** already had its interval cells at the default. Only the comparison with R sets .9999.
- **G39.ltmle.tau2, tau3, tau5:** the primary cells of `mtp-pricing` set .99999. The price_up calibration cells are at the default. The
  `policy_weighted` interval of tau2 and tau5 now rests on `pricing_2` and `pricing_5` at the default, which pass.
