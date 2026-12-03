# X132 progress

## Current state

- State: in progress; thread "Deliver roadmap row X132" (cmsg_01SGEzGjUnRawkmyRzYxJfL96qY4mi2acJzTnZHKi2GtCi). Part A plan rev 7 (`plan.md`) final (review 6: implement). Stage 1 (inverse-weight test) implemented and pushed on cleverly-tmle `claude/project-thread-nzzhpp` (e08c9b04..08fdbe7a); stage 2 (balance null bands) next. Q1 and Q8 decided by Eric 2026-12-03 (CTMLE numbers only; null band). Scope `rows/X132/scope.md`.
- Branches: plans and cleverly-tmle `claude/project-thread-nzzhpp` (no code yet).
- Open PRs: none.
- Running jobs: none.
- Open decisions: none.
- Next step: land plan rev 1 on plans main, then Opus plan review.

## Log

One dated entry per step, newest last.

- 2026-11-30: row proposed from the X130 survey (`rows/X130/survey.md`).
- 2026-12-02: Eric approved the split; row claimed and queued.
- 2026-12-03: thread started (X5 PR 2 merged at 475340fe, unblocking Part C's mediation); Part A plan rev 1 started.
- 2026-12-03: Part A plan rev 1 (binned inverse-weight moment test per arm and mechanism, null-centred Wald with cluster cross terms; delta-method intervals on covariate_balance SMDs; storage complete, one K-arm column defect in `_at_realised_treatment` fixed in row; P0 pilot 1 CPU-h, study 2 CPU-h, slope-warning regeneration 4 CPU-h).
- 2026-12-03: plan review 1 (amend then implement; 4 majors, 9 minors, 2 nits); rev 2 adopts all 15.
- 2026-12-03: plan review 2 (amend; 2 majors: balance oracle size 0.067, B2L/C3b could not fail); rev 3 adopts all 8: balance rows tested against the SMD's exact redraw null (null band + p-value), B2L/C3b on non-term functions, default-library reading C5, budget 12 CPU-h.
- 2026-12-03: plan review 3 (amend; 4 majors: exactness only on fixed scores, clustered cell, cost/memory, seeding); rev 4 adopts all 9 (redraw kept: conservative on learned scores at no measured power cost; B2C cell; batched draws with a work cap; random_state via resolve_assessment_seed).
- 2026-12-03: plan review 4 (amend; 1 major: work cap emptied bands on large data); rev 5 adopts all 6 (normal null-form fallback above the cap, gated in P0-h at n=10^5; integer finding rule; BALANCE_TAG).
- 2026-12-03: plan review 5 (amend; 2 majors: fallback centre witness, fallback cell); rev 6 adopts all 9 (bound-0.05 centre witness with centred-at-0 mutation; cell B2N; references normal_clustered/normal_large; budget 15 CPU-h).
- 2026-12-03: plan review 6: implement (0 blocker, 0 major, 4 minors, 2 nits); rev 7 folds them; review loop closed. Implementation proceeds on the recommended answers to Q1 (CTMLE numbers only) and Q8 (null band) while Eric's cards are open.
- 2026-12-03: Part A stage 1 implemented on cleverly-tmle `claude/project-thread-nzzhpp` (commits e08c9b04, 89268c63, d4834d84, 0f566d64, c8aea3e5): `_weight_refusals.py`, `_weight_calibration.py`, realised-arm accessors and the `_at_realised_treatment` fix, the joined Bonferroni family (`NuisanceDiagnostics._family_size`) read by the slope rule, the summary, `learners()` calibration and the slope study's `read()`; `inverse_weight_calibration()`; 50 unit tests in `tests/unit/test_weight_calibration.py` with mutation controls (moment form, cluster cross term, NaN fill, family size, recorded mask, column-0 response read, duplicate finding note) each run against a hashed copy and restored; roadmap X132 section and the docs pages of plan sec. 7 for the inverse-weight test. Decisions where the plan was silent or would break a contract:
  - "pooled over folds" printed as "summed over folds": "pooled" is a forbidden internal term of the summary contract; same meaning.
  - The 2-D per-arm OAT `treatment_observation` gets `IW_SELECTED`: its factor is fitted per arm on the outcome-adaptive design, a selected mechanism with no level guarantee.
  - In-sample and selected members keep their statistics as description (the plan says "numbers only" for CTMLE); a few-clusters member gets NaN statistics, because its chi-square reference is the thing that fails.
  - With clusters, group z and `chi_square_error_null` use the diagonal of the full covariance (diag of sec. 2.3's V including cross terms), which is what sec. 2.6 says; the first draft used the independent-row diagonal.
  - The fourth cannot-show sentence (balance, `functions=`, exact p only for a declared mechanism) is deferred to stage 2 with the balance bands, since it describes them.
  - The refusal text is quoted in the summary's full detail only; the short summary gives the "weights" omission line.
  - `InverseWeightCalibration` carries `family_size`, `alpha`, `backend`; `InverseWeightTest` carries `boundary` (rows at 0 or 1 removed).
  - Unit exact laws are whole unit-weight rows: frequency weights do not reproduce an exact law because the effective counts and the w^2 variance are scale-invariant.
  - The user-guide slope example was re-made on a reproducible doubled-logit cross-fitted fit (make_linear_ate n=2000 seed 7, binary Y); the old example's law is not recorded, so its numbers could not be moved by arithmetic.
  - Found and fixed in the docs pass: the model check printed each inverse-weight finding twice (findings list and the reading's notes), and the reading's title constant shadowed `WEIGHT_TITLE` of the observation-weights summary.
  - Adaptive trial fits: `inverse_weight_calibration()` calls `refuse_augmented_trial` first (api_redirection to the fit's own diagnostics), as every public entry point must (`test_atmle_workflow`); `weight_tools_refusal` keeps the Part C gap for that family on the other surfaces.
  - The cannot-show sentence says "a correctly specified parametric learner fitted by maximum likelihood" instead of "an efficient ...": an outcome-adaptive fit's summary must not contain "efficien" (`test_outcome_adaptive_per_arm`).
  - Validation: the 151-file point battery (14,740 passed after 3 fixes), 36 family files touching the changed surfaces (2,349 passed), `test_documentation_runtime` (2 notebook failures, one fixed by re-executing point-treatment-tmle), `nox -s docs` -W built, prose: no new findings.
  - OPEN, needs a decision: `cross-fitting.ipynb` (team fit, `make_clustered` seed 34, correctly specified logistic propensity, 200 clusters) now gets an inverse-weight finding on propensity[1]: chi-square 24.3 on 10 df, p 0.0069 < 0.0125 (20.4, p 0.026 without the cluster term). Its narration and semantic check say no check needs attention. An oracle-score size check (2,000 draws, 200 clusters of 15, independent rows) gave 0.040 at 0.05 and 0.0065 at 0.0125 for the clustered form, so this looks like a chance false alarm on that draw, not a size defect. Not re-executed: rewriting the tutorial's claim, or changing its seed, is the orchestrator's call.
- 2026-12-03: cross-fitting.ipynb team-fit finding resolved (commits 6ff9dcd5, 08fdbe7a), seed unchanged. On that data (make_clustered seed 34, 200 teams), the clustered test on the true propensity expit(0.3 W1 + 0.6 W2) gives arm 1 chi-square 16.42 on 10 df, p 0.088 (arm 0: 13.89, p 0.178); on the fitted out-of-fold scores, arm 1 gives 24.27, p 0.0069 (arm 0: 18.24, p 0.051). Without the cluster term, fitted arm 1 gives 20.40, p 0.026. The fitted scores are more extreme than the truth at both ends (lowest decile 0.214 against 0.233; top decile 0.760 against 0.750), and the lowest group has more offers than the weights expect (74 against 64.2, z 1.88). Groups in the middle score range (z −2.12 and +2.29) also move the statistic; the true scores show the same pattern there (−2.60 and +1.66), so that part is sampling noise in the data. Verdict: a true reading about the fitted out-of-fold weights, added to noise the data already carry, and not about the model's form. The notebook now prints the finding, its narration says what it means, and the semantic check computes the reading on the true chances and the tail comparison. Docs-runtime (9 passed), slow cell (1 passed), links and prose: clean.
