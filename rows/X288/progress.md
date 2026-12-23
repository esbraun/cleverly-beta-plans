# X288
## Current state

- State. repeat review clean, verification running. Claim #2199 and reviewed plan #2202 merged.
- Branches. Library `codex/x288-family` @ 64f8af7b961.
- Open PRs. None in the library.
- Running jobs. GCP Spot VM. Five expansions incorrectly supported at 932f116cd30, all five corrected at 109c1d350d5. Two slow runtime checks passed. Notebook outputs pushed at 0354cad8d76. Rerunning MSM after removing repeated text. Targeted pytest in progress. No study or local queue.
- Open decisions. None for Eric. No study inputs or estimates change.
- Next step. Check targeted failures, MSM output and provenance, then final docs impact.

Use test-only commit 932f116cd30 for the red witness in test_binary_band_family.py.
Regenerate interventions and msm-projections via scripts/execute_notebook.py after
the summary change on GCP, then verify their saved outputs and slow runtime checks.
