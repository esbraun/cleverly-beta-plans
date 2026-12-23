# X189 verification

## Current state

The docs-only scope is the plan. Review and remediation are complete. The row awaits CI.

- Branches: cleverly-tmle `codex/x189-benchmark` @ 2ba38b8cf54, pushed.
- Open PRs: plans #2201 (claim, checks queued), cleverly-tmle #1289 (CI pending).
- Running jobs: GitHub checks on those PRs. No study, cloud job or open decision.
- Next step: merge the claim first. Merge #1289 on green, verify main CI and archive X189.

## Reproduction and checks

At 6a08da3dad9 the guide credited W1 with the proxy share. Ran the seed-1 setup and
benchmark blocks in docs/user-guide/sensitivity.md. Subtracting sigma2_long (0.986889)
from sigma2_short (1.969323) gives 0.982434. Dividing by the variance before W1 gives
0.498869. Dividing by the variance after W1 gives 0.995486 for a hypothetical further
drop. The printed range stays [1.205, 1.721]. The fit warned about undeclared outcome
bounds. This check verifies the example and makes no coverage claim.

The benchmark handoff module passed all 12 tests. The docs impact check passed with
the PR body and no waiver. The prose check and ledger refresh left no ledger diff.
Only guide prose changed. No study or evidence regeneration applies.

## Independent reviews

Implementation review of 86a721fa67c found no defects. The code in
omitted_variable.py lines 4652–4658 and validation-methods.md lines 2057–2072
agree on the proxy. The other W1 simulation uses a separate scale. No shared test,
threshold, exemption or learner changed.

Statistical review found no blocker or major and requested a rounding check.

| Finding | Decision | Change |
| --- | --- | --- |
| R1, minor, manager example | Adopted. The lower endpoint 1.2046310531120337 rounds to 1.20 at two decimals. | 2ba38b8cf54 uses the printed three decimals throughout and identifies the one-sided lower limit. |

Fresh repeat review of R1 passed with no findings. The estimate 1.463, lower endpoint
1.205 and one-sided 95% lower limit 1.097 agree with the example.
