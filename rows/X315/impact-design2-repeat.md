# X315 independent repeat on bands, trial and S6 budget

Queue as is for these probes. Both implementation fixes verified with no
findings. Static repeat on 43b5e3d5f4a and 9d470997f50 with plans
98f649a70c6d against the [two findings](impact-design2.md).

- B1 blocks 20 initial failures per route and side during replay and
  summary, including after restart despite 220 later successes.
  Regression tests cover both bands and the trial.
- B2 leaves 547.5 CPU seconds after seven pairs, archive and summary.
  Measured admission and 21/30 threshold remain. Seven successes still
  leave 7–30 possible, so completion bounds remain unresolved.
