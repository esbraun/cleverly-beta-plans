# X131 rerun: pre-run design check (2026-12-03)

Opus medium review of the rerun declaration at cleverly-tmle `fe7a39512` and `brief-rerun.md`.
**Verdict: run.** No blockers or majors.

Findings:

- The design is unchanged. Between `412be1d2d` and `fe7a39512` the only study edits are docstrings. Cells, laws, seeds, streams, counts, gates and the lock versions are byte-identical.
- Code merged from main besides #986 cannot move a non-D4 fit. The dose `units` path, the iterative counter and the mediation and validation code are unused by the study. #981 changes only Cox `converged_` after 100 steps, which no record column reads. The old guard refused every fit with a deep pair, so #986's new paths never run for a fit that completed.
- A full rerun beats a targeted one. The merge refuses mixed commits, and a full rerun tests the no-change claim on every key. This is not a rerun to change a result: it fixes a diagnosed defect on the same draws, and D4's gate already passed.
- D4's gate cannot fail. Even with no rejections among the 36 fits, 907/1000 gives a Wilson lower bound of about 0.888, against a floor of 0.75. The selection bias of the 964 conditional fits goes away.

Remediation:

| finding | action |
| --- | --- |
| m1 the compared columns are ambiguous (`failed_replicates` moves) | adopted: the declaration names the `record_*` columns but `record_seconds`, joined on cell and `record_replicate`, plus the primary's `replicates.parquet`, with NaN equal to NaN; it lists the files expected to move (cleverly-tmle 3e63b5b1) |
| m2 reconcile "no rerun buys a pass" | adopted: this is the only rerun, and what D4 reads stands |
| m3 PROPERTY_RULES added after the void verdict | adopted: the declaration names them as restating the Wilson gates |
| m4 the brief's report step leaves out the failure count | adopted: it now asks for the property-failures rows per cell and the gates-failed line |
| nit plan section 8 says "rebase" | noted: main was merged in (5accf1e36) |
| nit the provenance entry for the 412be1d2d manifest | to check at registration |
