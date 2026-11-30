# X94 C: joint-site keeping, implementation review (2026-11-30)

Reviewer: Opus 5.5, medium effort. Commit ebd38bc66 on x94-c.

Verdict: correct, no code findings. Checked fold labels (draw split, single fold, repeats=2, clustered), the worker path at n_jobs=2 (one filing per task, merged in task order), every other caller (bootstrap and jackknife under not_kept, truncation replay fits no network, simulated_confounding and refit outside the store, save and load keep the labels), and that keeping moves no psi or std_error bitwise.

Findings, both fixed in the next commit:
1. docs/technical-reference/longitudinal-tmle.md "The fold networks" still said the result keeps no network.
2. docs/roadmap.md X94 said the joint learner "is filed ... when it ships".

Noted, not a defect: at n_jobs > 1 a fold network crosses the process boundary twice (result and kept bytes).
