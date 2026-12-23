# X287 percentile bootstrap support

## Current state

- State: Planning. At cleverly-tmle 29ac96dbf48, inference/results.py:2228 passes the fit classification without the estimate name. The full-refit point scorer in tests/studies/full_refit_bootstrap_properties.py:284–334 reads only the ATE. The two arm risks therefore lack matching evidence.
- Branches: plans `audit/x287-claim` @ 85ad61831dae and `audit/x287-plan` (this checkpoint). Library base 29ac96dbf48, no changes yet.
- Open PRs: plans #2158 awaiting plans-check.
- Running jobs: no row compute. Reserve GCP for targeted bootstrap regressions. No study rerun proposed.
- Scratch: none
- Open decisions: none awaiting the user. Preserve the mixed-family restriction, separate draw gate, analytic readings and numerical results.
- Next step: review the target attribution plan against the scorer and test matrix, then land the reviewed plan before implementation.
