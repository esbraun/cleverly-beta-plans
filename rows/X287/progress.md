# X287 percentile bootstrap support

## Current state

- State: Plan rev 1 ready for review on main. At cleverly-tmle 29ac96dbf48, inference/results.py:2228 passes the fit classification without the estimate name. The full-refit point scorer in tests/studies/full_refit_bootstrap_properties.py:284–334 reads only the ATE. The two arm risks therefore lack matching evidence.
- Branches: plans `audit/x287-claim` @ 85ad61831dae with this plan revision following the claim and preliminary trace on `audit/x287-plan` @ 9b59336d92b7. Library base 29ac96dbf48, no changes yet.
- Open PRs: plans #2158 awaiting plans-check.
- Running jobs: no row compute. Reserve GCP for targeted bootstrap regressions. No study rerun proposed.
- Scratch: none
- Open decisions: none awaiting the user. Preserve the mixed-family restriction, separate draw gate, analytic readings and numerical results.
- Next step: after #2158 merges, pin the plan commit and obtain a fresh independent review. The preliminary branch check clarified the disabled control and is not the formal review.
