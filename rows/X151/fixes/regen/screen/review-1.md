# Design review 1 (Opus medium, 2026-12-20) of plan rev 1 and screen_replay.py

Verdict: not ready for compute. Summary of findings and where rev 2 answers each.

| id | finding | answer in rev 2 |
| --- | --- | --- |
| B1 | runner-only columns behind `extra_artifacts` (51 modules) and property extras (31 hook modules) were dropped, so a moved study could read unchanged | tool keeps full rows, rebuilds and compares per-replicate extras; an aggregate extra re-runs (plan 3) |
| B2 | a study missing from the replay counted as unchanged; `--shard` zero-based; resume did not check the source | `committed` walks the registry minus MUST; one-based shards; `run` refuses a mismatched `meta.json` |
| M1 | tolerance relative to the column max hid small-entry moves; integers compared with a tolerance | per-entry relative tolerance plus a tiny median-scaled floor; integers, booleans, text exact |
| M2 | rare-event audit tied to X151's terms with a wrong floor | `hunks`: changed executable lines in entered functions that never ran; audit groups them as design-determined or data-dependent; data-dependent re-runs |
| M3 | controls could not show the failure modes | mutation controls (small-entry SE, status flip, extra source column, untaken branch), A/A negative control |
| M4 | MUST missed the OVB studies and riesz-weak-overlap that X151 runs unconditionally | added to MUST |
| M5 | floating package versions break resume; budget headroom; no resume smoke | `uv sync --frozen` everywhere, 15-25% headroom, reservations of 6 h or less, coordinator sign-off, resume smoke before step 6 |
| minor | property failure records, process-group kill, `--skip-reference` limits, docstring drift, evidence-code changes, brief reviews | all adopted (tool, plan 3 and 5) |
| audit-map | X190 and X201 are C; warning-only rows are C for studies that record warnings; rule for rows landing after C | adopted (audit-map.md, plan 7) |
