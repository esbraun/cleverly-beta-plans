# X288
## Current state

- State. implementation reviewed, GCP verification pending. Claim #2199 and reviewed plan #2202 merged.
- Branches. Library `codex/x288-family` @ 109c1d350d5.
- Open PRs. None in the library.
- Running jobs. No X288 compute. Waiting for a shared GCP slot. No local queue.
- Open decisions. None for Eric. No study inputs or estimates change.
- Next step. Run red and green targeted checks and regenerate both notebooks when capacity opens.

Use test-only commit 932f116cd30 for the red witness in test_binary_band_family.py.
Regenerate interventions and msm-projections via scripts/execute_notebook.py after
the summary change on GCP, then verify their saved outputs and slow runtime checks.
