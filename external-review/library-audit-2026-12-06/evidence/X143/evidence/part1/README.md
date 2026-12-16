# X143 part 1 evidence

- `sh_replay.py`, `sh-replay-*.jsonl`, `sh_replay_read.py`, `sh-replay-summary.json`: study SH
  equivalence replay (plan section 2), first 100 SH1 draws of the primary and property streams,
  baseline candidate set (scikit-learn primal `QuantileRegressor`) against the candidate's
  `_LinearQuantile`, run on cleverly-tmle branch `claude/project-thread-1qxgmk` between c129ddb4
  and 0fa74369 (draws 0 to 4 of each range ran first; the rest after a restart; the later commits
  changed only the dual certificate, which every SH1 fit passes). Result: estimates agree to
  1.1e-15, standard errors to 3.5e-17, no selection flip in 1,600 side choices, smallest relative
  risk gap 0.021 against a largest risk drift of 5.3e-15 (ratio 4e12). Pass: "study moved: none".
- `calibration_compare.py`, `calibration-baseline.json`, `calibration-candidate.json`: the
  longitudinal, survival-panel and continuous-time calibration tables at 4e57880a and at the
  candidate, byte-identical.
