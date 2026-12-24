# X210 joint coverage control

## Current state

- State: S3 cleverly-tmle #1302 full CI running. Codex X210 owns EFA-027.
- Branches: Library `codex/x210-coverage` @ 016e63cc159. Plan 7ee81a72d380. Reviews `codex/x210-verification` @ 18cb71226034.
- Open PRs: cleverly-tmle #1302, full CI in progress at 016e63cc159.
- Running jobs: GitHub Actions 51499133682. Scratch: %TEMP%/tmle-x210-check-a (runner logs and snapshot, local cleanup denied).
- Open decisions: None for Eric.
- Next step: Monitor 51499133682, merge on green and verify main. Keep the denied local runner cleanup separate from verified cloud deletion.

## Verification at 016e63cc159

- x210-check-a checked out the exact pushed commit, clean upstream and LF data. Python 3.13 locked dev and docs sync passed on 8 CPUs.
- Repository-wide Ruff check and format check passed. No evidence registration or generation.
- mypy passed. The prose scan reported zero unjudged findings.
- Sweep coverage, plotting result matrix and simultaneous cells passed 1,677 tests. Stacked draw count, tolerance, quantile and diagonal mutations passed 8 checks, 35 deselected. Commands in checks.md.
- nox -s docs passed. Final cloud tree clean. Local checks used pytest on test_simultaneous_cells.py (-k joint_verdict or joint_coverage_rules) and test_method_evidence.py (-k joint_coverage_documentation or survival_joint_coverage). Docs impact passed with no waivers.
- Final private snapshot verified. VM and disk absent after deletion, 12.4 minutes through verification, estimated USD 0.027 at USD 0.13/hour.
