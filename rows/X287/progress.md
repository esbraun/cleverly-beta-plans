# X287 percentile bootstrap support

## Current state

- State: Plans #2158 merged at cc28b632400d. Independent review of rev 1 at 853006700af3 found no issues. T01.binary and T31 scored only the ATE. No numerical changes or studies required.
- Branches: plans `audit/x287-review` @ 15fdffc334ad for the review. Library `audit/x287` starts at main 29ac96dbf48.
- Open PRs: no library PR yet.
- Running jobs: no row compute. Use the GCP launcher for targeted regressions once a slot is free.
- Scratch: none
- Open decisions: none. Preserve mixed-family restrictions, the separate draw gate and analytic readings.
- Next step: write separate and joint public witnesses, fix direct summary attribution and verify on GCP. Review fixture changes and public wording before opening the library PR.
