# X337 study phase

Branch `claude/project-thread-31bgud` of cleverly-tmle, cut from the library branch and merged with it at `dea6004e`. It holds the study, the
screen and the label rows whose evidence they decide.

## State of each part

| part | code | state |
| --- | --- | --- |
| size pilot | `tests/studies/outcome_floor_targeting_pilot.py` | [brief](brief-pilot.md), two shards, commit `aa647644` |
| new study | `tests/studies/outcome_floor_targeting.py`, not registered yet | waits for the pilot; about 50 CPU-hours |
| derivative C-TMLE (plan 5.3) | `ctmle-derivative`, property cells at "auto" | whole rerun, `queue/86.md` |
| screen of the registered studies (plan 5.2) | `tests/diagnostics/x337_outcome_floor/screen.py`, list in `studies.csv` beside it | being fixed after its review; do not run it at `aa647644` |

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

## Label rows

- **C10** (derivative C-TMLE) matches the default and cites the property cells alone. The comparison with R keeps .995 and says that it does not cover the
  default. True only after the rerun lands, so the row must not merge before it.
- **G27** already had its interval cells at the default. Only the comparison with R sets .9999.
- **G39.ltmle.tau2, tau3, tau5:** the primary cells of `mtp-pricing` set .99999. The price_up calibration cells are at the default. The
  `policy_weighted` interval of tau2 and tau5 rests on cells at .99999 until `pricing_2` and `pricing_5` of the new study pass. If they do not run or
  fail, that support is withdrawn.

## At registration of the new study

- Add its slug to the studies with a failure bound of zero, and check the property differential against the CI budget (about 5,700 perturbations).
- Two names in plan 5.2, `long_horizon_lmtp_parity` and `long_horizon_ltmle_parity`, are parity folders and no registered study.
