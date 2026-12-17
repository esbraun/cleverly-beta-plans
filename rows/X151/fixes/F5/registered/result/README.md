# sparse-arm-support registered run (RUN c3eaa04e)

The 39 cells' unit files, about 107 MB, stay on plans branch `claude/x151-sas-run` at commit
`3b380fc60f2` (`result/units/c3eaa04e3ad9/`). Do not delete that branch: cleverly-tmle
`tests/canonical/sparse_arm_support/provenance.json` hashes each cell's files there.

What this folder holds:
- `summary.json` and `summary-report.txt`: the registered verdict, fail on the wrong_arm control.
- `summary-amended.json` and `summary-report-amended.txt`: the amended pass, which Eric accepted
  on 2026-12-17.
- `sas-*.log`: the runner logs.

`../diagnosis/` holds the deviation record and its review. cleverly-tmle #1202 carries the record.
