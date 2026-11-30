# X134 progress

One dated entry per step, newest last.

- 2026-11-30: row opened.
- 2026-11-30: split agreed with X129 (its code PRs carry mechanics doc edits; this row the narrative). Eric's framing: bring your own nuisance estimator, own its validation, use the library's tools. Eric: any scikit-learn-compatible object (fit, predict/predict_proba, get_params/set_params) is a learner; checked with duck-typed classes.
- 2026-11-30: draft on cleverly-tmle `claude/project-thread-z1htvx` (@ 6dc39408c, main merged through #941 = X129 PR 2): new "Choosing and checking learners" section in user-guide/methods-learners.md; reading-output, inference, learned-rules, longitudinal, policies (default-booster tail reading cut, coordinator), trial-with-external-data; architecture-invariants "Support labels do not track nuisance learners"; nuisance-learners.md opening. Few-cluster pages left to X129 (#941).
- 2026-11-30: checks passed: tests.prose (no gated findings), sphinx -W build, docs_impact PASS, documentation links/prose tests. Opus docs review 1 (1 blocker, 5 majors) remediated; re-review: no blockers or majors, minors fixed.
- Next (successor): wait for X129 PR 3 (label text, contract guard, removal of the CalibrationScope learners axis on verdict rows). Then merge main, delete the "open exception" sentence about verdict-scope learner fingerprints in docs/architecture-invariants.md, re-check the "supported" reason wording in reading-output.md against PR 3's label text, rerun the checks above, run `python -m tests.docs_impact --worktree --body-file <body>`, open the PR (attribution header, assign esbraun), merge on green, then close the row with `python tools/plans.py close-row X134`.
