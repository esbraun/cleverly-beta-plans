# X335 progress

## Current state

- State: code, tests, docs and the study's declaration are built ([build-report.md](build-report.md)). No study, pilot or refit has run.
- Branches: cleverly-tmle `codex/x335` at `fe37d872`, and `f2fcbc43`, which merges main (`635c98ff`) into it.
- Open PRs: none. It opens after PR 1359 (X337) merges.
- Running jobs: none.
- Open decisions: where the provenance records `fold_covariance` (section 3.5). The result's config already tells the two settings apart.
- Next step: CI on the PR, one repair, then the independent review. After it: the sizing pilot, the study, the forecast for the three older studies and the notebook `two-decision-rules.ipynb`.

## Log

One dated entry per step, newest last.

- 2026-12-25: row opened.
- 2026-12-28: pilots (`evidence/`, table `summary.csv`; the draws are not kept, the scripts make them again) and plan rev 1.
- 2026-12-28: plan review, its remediation, new pilots (rare arm, strong confounding, three nodes with the mechanism refitted) and `chances.py`. Plan rev 2.
- 2026-12-28: repeat of the plan review, clean after 4 text fixes. Plan rev 3.
- 2026-12-28: independent challenge and its check. New draws of the rare arm and no effect are described in the check; scripts in `evidence-review/`.
- 2026-12-28: independent challenge, its check, and plan rev 4.
- 2026-12-28: the challenge's repeat, 4 minors, plan rev 5 final.
- 2026-12-28: built, pushed, and merged with main. The conflicts were text only: both sides' entries stay, and the support cases of G47 and T57 are gone.
