# Fix-11 progress

One dated entry per step, newest last.

- 2026-11-13: row opened by the coordinator from the Fix-5 thread's report: two runs of the default
  path of `adaptive-tmle-selective` at main 1702164 (A/B replay, `--replicates 20 --rtol 0`)
  differ on all 40 rows (estimate: median 2e-5, max 0.007); the other 131 studies replay bit for
  bit.
- 2026-11-13: cause found at cleverly-tmle main 0ffb28e. `tests/studies/_atmle_laws.py:757`
  takes the lasso candidate from `default_library(task)` with no `random_state`. For
  classification it is `LogisticRegressionCV(solver="saga", random_state=None)`, and SAGA draws
  its sample order from numpy's global `RandomState`, which every worker process seeds from OS
  entropy. `SuperLearner(random_state=0)` seeds only its own fold split
  (`src/cleverly/learners/super_learner.py:335-348`); `_resolve_library` passes explicit
  candidates through unchanged (`src/cleverly/learners/library.py:135-153`). Probes (scratch):
  the source ensemble fitted on replicate 0 of `s6_cv` under `np.random.seed(1)` and `(2)` moves
  its predictions by up to 9.7e-4 (the lasso carries weight 0.76); a full `s6_cv` cell fit under
  the two global seeds differs in estimate (1.3967803 vs 1.3967769), SE and bounds, and is
  bit-identical when every unset `random_state` in the library is set to 0. No module in `src/`,
  `tests/` or `docs/` calls `np.random.seed`.
- 2026-11-13: second finding. The committed run (declared at c6f9e51c) predates cleverly-tmle
  #605 (Codex group C), which made `meta_learner="auto"` pick `cc_ls` for regression; the study's
  outcome ensemble (gaussian `s6`) uses `"auto"`. #605 merged to main before X90 (#604), so its
  check of moved studies could not see this one. The study's `CONFIGURATION` still says "NNLS
  for the outcome". The committed artifacts therefore describe neither main's code nor any
  reproducible run.
- 2026-11-13: plan rev 1 reviewed (`plan-review.md`: amend then implement; 0 blockers, 3 majors, 5 minors, 2 nits). Plan rev 2 adopts all: longitudinal replay audit follows the new seeding rule, A-TMLE working basis seeded, direct-fit audit table and search rule, paired sizing check with a declared rule (`s6_pooled` binds), A/A at two job counts, green-cell case. Decision card to Eric on the regeneration route (recommended: code first, regeneration after).
