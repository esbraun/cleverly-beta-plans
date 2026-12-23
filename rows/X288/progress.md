# X288
## Current state

- State. GCP verification in progress. Claim #2199 and reviewed plan #2202 merged.
- Branches. Library `codex/x288-family` @ 109c1d350d5.
- Open PRs. None in the library.
- Running jobs. GCP Spot verification, two-hour limit. Run pytest on test_binary_band_family.py at the witness and corrected heads, related support tests, notebook commands below, Ruff, mypy, prose and docs. Push reviewed notebook outputs to the library branch. No study or local queue.
- Open decisions. None for Eric. No study inputs or estimates change.
- Next step. Inspect the witness and corrected runs, review notebook changes and resolve failures.

Use test-only commit 932f116cd30 for the red witness in test_binary_band_family.py.
Regenerate interventions and msm-projections via scripts/execute_notebook.py after
the summary change on GCP, then verify their saved outputs and slow runtime checks.
