# X337 study phase

Branch `claude/project-thread-31bgud` of cleverly-tmle, cut from the library branch and merged with it at `d91b0ea1`. It holds the study, the
screen and the label rows whose evidence they decide.

## State of each part

| part | code | state |
| --- | --- | --- |
| size pilot | `tests/studies/outcome_floor_targeting_pilot.py` | done, 16,200 samples and none lost, [brief](brief-pilot.md) |
| new study | `tests/studies/outcome_floor_targeting.py`, not registered yet | [brief](brief-study.md), three shards, commit `12fe60a9`, about 44 CPU-hours |
| derivative C-TMLE (plan 5.3) | `ctmle-derivative`, property cells at "auto" | rerun and registered at `e59fdeb8` of the study branch; 21 of 21 property cells, 6 of 6 truth tests and 3 of 3 comparisons pass |
| screen of the registered studies (plan 5.2) | `tests/diagnostics/x337_outcome_floor/screen.py`, list in `studies.csv` beside it | reviewed four times; [brief](brief-screen.md), four shards, commit `12fe60a9`, about 62 CPU-hours |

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

## What the screen shows so far

Shards 1 and 2 of 4 are read (79 studies). The rows stand on `claude/project-thread-0bl39l-ckpt` at `60f17fc1` and
`claude/project-thread-34tmpl-ckpt` at `41219391` of cleverly-tmle. `compare` now ignores wall-clock columns, which had marked four studies
that did not move, so read all four shards again with the tool at the branch head.

- The largest shifts are in cells meant to fail, the in-sample controls: .97 SE in `cross-fitted-longitudinal-msm` and .65 SE in
  `canonical-ltmle-crossfit`. Next come `canonical-drtmle` with the treatment model correct (.11 SE, one of five draws of the 1,500-row cell
  changes its coverage) and the in-sample control of `stochastic-categorical-ltmle` (.11 SE). Every other cell moves less than .04 SE.
- `learner-assessment-longitudinal` reads "defect": three draws of `property:longitudinal_direct/P-slow__n4000` have no standard error, in both
  trees alike. The library has withheld it since before X337, and the study's row in `recorded-before.md` says so.
- Every study whose committed rows differ from the old tree by over .0001 SE already has a row in that ledger for an earlier change.

## Shards of the declared study

- Shard 1 of 3: `claude/project-thread-jxqnd9-ckpt` at `5d6c03b7`, 28,274 keys, complete. It also stopped once and resumed the same way.
- Shard 3 of 3: `claude/project-thread-fogzoq-ckpt` at `3e353729`, 28,261 keys, complete. It stopped once on a usage limit and resumed from its
  checkpoints with the same command and commit; its log records only the resumed part. No result is read before all three are in.

## The few-events label

- In the screen, count for every supported cell how often its fits take this label, and how many lose it only through the regression of another visit. If that is more
  than `isotonic-binding` (19 of 20 draws at 2,000 rows, 8 of 20 at 8,000), the library thread sets the label per estimate before the merge.
- It fired in no fitted draw of `longitudinal-repeated-outcome` (40 a cell) or `longitudinal-repeated-crossfit` (5 a cell).

## Label rows

- **C10** (derivative C-TMLE) matches the default and cites the property cells alone. The comparison with R keeps .995 and says that it does not cover the
  default. The rerun landed and passes.
- **G27** already had its interval cells at the default. Only the comparison with R sets .9999.
- **G39.ltmle.tau2, tau3, tau5:** the primary cells of `mtp-pricing` set .99999. The price_up calibration cells are at the default. The
  `policy_weighted` interval of tau2 and tau5 rests on cells at .99999 until `pricing_2` and `pricing_5` of the new study pass. If they do not run or
  fail, that support is withdrawn.

## At registration of the new study

- Add its slug to the studies with a failure bound of zero, and check the property differential against the CI budget (about 5,700 perturbations).
- Two names in plan 5.2, `long_horizon_lmtp_parity` and `long_horizon_ltmle_parity`, are parity folders and no registered study.
