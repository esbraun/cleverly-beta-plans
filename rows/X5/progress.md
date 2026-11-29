# X5 progress

## Current state

Plan rev 7.1 (`plan.md`); review 1 (`plan-review.md`: 0 blockers, 4 majors, 10 minors, all adopted); review 2 (`plan-review-2.md`: 2 blockers, 2 majors, 5 minors, 3 nits, all adopted); review 3 (`plan-review-3.md`: 0 blockers, 3 majors, 4 minors, 4 nits, all adopted); review 4 (`plan-review-4.md`: 0 blockers, 1 major, 4 minors, 4 nits, all adopted); review 5 (`plan-review-5.md`: 0 blockers, 1 major, 4 minors, 3 nits, all adopted); review 6 (`plan-review-6.md`: 0 blockers, 1 major, 2 minors, 3 nits, all adopted); review 7 (`plan-review-7.md`: clean, verdict implement; 2 minors and 3 nits fixed in rev 7.1). Implementation of PR 1 next. Scripts behind the plan's numbers: `scripts/plan/`, `scripts/review1/`, `scripts/review2/`, `scripts/review3/`, `scripts/review4/`, `scripts/review5/`, `scripts/review6/`. Sources: `sources.md` (arXiv reads of Díaz et al. 2021 and Hejazi et al. 2023 with supplements, Tchetgen Tchetgen and Shpitser 2012, `medoutcon` @ 307b5767, `medshift` @ 0ae0572f). Published-version locators requested from the local research thread (2026-11-29). No cleverly-tmle branch with commits yet.

## Log

One dated entry per step, newest last.

- 2026-11-29: row opened.
- 2026-11-29: claimed as row 105 (plans #963); sources read first-hand from arXiv; published versions blocked (403), local read requested through the coordinator.
- 2026-11-29: [2] published locators landed (plans #980, `sources-published.md`); [1] published text unreadable (no access). Plan rev 1 written.
- 2026-11-29: plan review 1 (amend then implement), remediated to rev 2.
- 2026-11-29: plan review 2 (2 blockers, 2 majors on study sizing and the M10 witness), remediated to rev 3; study cost now about 54 and 93 CPU-h.
- 2026-11-29: plan review 3 (3 majors: g_slow gate, IPSI max_iter, pilot noise in the consistent-cell rule), remediated to rev 4; IPSI study now about 138 CPU-h (budget 180).
- 2026-11-29: plan review 4 (1 major: IPSI consistent family sized at pilot point means), remediated to rev 5; IPSI study back to about 93 CPU-h (budget 120).
- 2026-11-29: plan review 5 (1 major: the own/eff collapse rule rested on a false no-feasible-R claim), remediated to rev 6; collapse rule dropped, IPSI consistent family at R 4,400, IPSI study about 138 CPU-h (budget 180).
- 2026-11-29: plan review 6 (1 major: re-sizing had no ceiling), remediated to rev 7; R ceilings and a fixed extended-pilot path declared; budgets 250 (IPSI) and 150 (static) CPU-h worst case.
- 2026-11-29: plan review 7 clean (0 blockers, 0 majors); minors folded into rev 7.1. Plan approved for implementation.
- 2026-11-29: PR 1 steps 1-4 implemented on cleverly-tmle `claude/project-thread-6opwy9` (static and natural effects; no IPSI, no study). Decisions where the plan is silent:
  - `MediationData` subclasses `CausalData`; `MediationFunctional` subclasses `BackdoorMeanContrast` (target and axis `"mediation"`), so every reader of a point functional reads it unchanged.
  - The engine runs its own fold loop (`fit_learner` per fold, each fold's models predicted on every row) instead of `cross_fit_predictions(models=)`: the fold rule needs fold j's models on T_j.
  - `MEDIATION_MEASURED` is empty, so every row reads experimental (X5) until step 5 registers `mediation-static`.
  - F43 added to `docs/roadmap.md` now, because the refusal-code gate needs a heading for every `roadmap=` literal. The X82 part L and X66 part (m) roadmap text is left for the docs step; the refusals cite X82 and X66.
  - M5, M6 and M8 witness: after every tilt the fit recomputes the `q` and `b` scores at the final nuisances from the observed-data columns (`StaticTargeting.final`), built by a separate `observed_outcome_columns`, and refuses when either is unsolved. The plan's "score unsolved" witnesses fire as that refusal. M5 and M6 need b perturbed, M8 needs q and b perturbed: with q or b true, the b score is solved along any column.
  - M7: the influence curve's z term with the unregressed b difference; witness: IC mean nonzero at the truth (it is exactly zero shipped).
  - M9: tilts fitted on `views[0]`; witness: the q score at the stored coefficients, recomputed on the out-of-fold predictions, above 1e-6 (below 1e-10 shipped).
  - M10: the fold dependency test pins beta_q and beta_b (the conditioning of 2.3 step 6) and runs the targeting step directly, since pinned coefficients leave the fit's own final-score check unsolved on changed data.
  - M11: the v term stabilized by its weight's mean; SE equal at the truth (rel 1e-10), moved above 1e-4 with g perturbed.
  - Static `Targeting(max_iter=)` is refused (X5): the static tilts run once each with their own Newton cap; the IPSI loop that reads it comes with PR 2.
  - `assess_score` and `targeting_curve` refuse with INVALID_DECLARATION (no NOT_APPLICABLE refusal reason exists; NOT_APPLICABLE is an assessment status).
  - A continuous treatment cannot reach the mediation identify step: `MediatedTreatment` declares no `treatment_kind`, and the data layer refuses a treatment with more than 20 levels. The refusal test asserts that.
  - Nuisance names added to `targets/base.py`: `mediated_treatment_mechanism`, `mediated_intermediate_mechanism`, `pseudo_regression`.
  - Docs touched beyond docstrings only where a gate requires it: the API listings and the settings reference rows (a new "mediation" kind in the settings test's `used_on`). The technical-reference page is step 6; the `mediation effects` docs_map area has no pages until then.
  - Also gated and updated: the summary contract (new `summary_fixtures/mediation.py`; `MediationResult` in `SUMMARY_CLASSES`, three repr classes), the assessment contract family set, and the coverage table on `validation-methods.md` (regenerated from the declarations).
  - Commits 993ddf6 (law and exact-law checks) and 7e586ae (design, data, engine, study wiring, methods, assessment, plots, sweep, tests), pushed. Validation: ruff format/check clean, mypy clean; added and changed-module tests 8005 passed, a further 925 + 60 passed (assessment contract, plotting, study protocol, capability rows, prose, row sweep -k mediation), summary/assessment tables 25 + 3 passed. Not run: `nox -s docs`, the full suite.
  - Open for later steps: the study module and registration (step 5), the technical-reference page and roadmap text for X82 L / X66 (m) (step 6), IPSI (PR 2).
- 2026-11-29: impl review 1 (0 blockers, 3 majors, 6 minors, 1 nit) remediated in cleverly-tmle commit dceb09a, pushed.
  - All findings are fixed; the remediation table is in `impl-review-1.md`.
  - The damping witness needed the strong-q shift raised from 2 to 4.
  - Gates: 280 + 177 passed. The plot matrix and serialization: 1272 passed.
- 2026-11-29: impl review 2 clean (2 nits). PR 1 step 5 is declared and not run: cleverly-tmle commit 8d49f7a, pushed. The commit also folds in the two nits.
  - **Code.** The new modules are:
    - `tests/studies/_mediation_static_law.py` (laws, quadrature, learners, oracles, second arms);
    - `mediation_static.py` (record, unregistered);
    - `mediation_static_properties.py`;
    - `mediation_static_pilot.py` (engine pilot and extended pilot; `--shard`; resumable JSONL);
    - `mediation_static_sizing.py` (the rules of 5.1 and the fixed path);
    - `tests/canonical/mediation_static/regenerate.py`;
    - `tests/unit/test_mediation_static_design.py`.
  - **Design test.** On the 16 x 20 quadrature, with the engine and bound 0.0147, the following match the plan:
    - every truth and efficient SD of 5.2, to 6e-6;
    - every limit of 5.3, all 50 cells plus the q3 Lemma-1 arm, to 0.006;
    - the b3 plug-in limits.

    Every tilt score is below 1e-10. The sizing tables of 5.1 are reproduced. The pilot-reading checks skip until the pilot CSVs exist.
  - **Smoke.**
    - Pilot driver: 3 draws per law, 2 shards, 4 jobs; 0 refusals.
    - Property phase: cap 2, every family's cells present, summary built.
    - Primary phase: 2 replicates.
  - **Rate.** CPU seconds per fit at n = 2000, on nproc 4:
    - S 0.61 (20.2 s a pilot draw, 33 fits);
    - S0 0.28 (5.4 s a draw, 19 fits);
    - Sv 0.92 and S_cont 0.85 (truth cell only).
  - **Pilot cost.** About 54,000 fits, about 7.6 CPU-h. One 4-core runner takes about 2 h plus 1 h setup; four shards take about 0.5 h each plus setup.
  - **Decisions to review:**
    - The engine has one pseudo-learner for u and v, so v is per-arm spline least squares, not spline logistic; p2 is linear least squares for both. The limits are unchanged: a p1 logistic intercept equals its mean, and every p2 cell is consistent.
    - The GLM learners are exact IRLS, not lbfgs, so h1 and g agree to rounding.
      - With lbfgs, S0 h1+b2 on the grid left the b tilt at 3e-9: the near-collinear h1 = g columns were kept by the rank cutoff.
      - The sampled study has the same exposure if two fits differ at the optimizer's tolerance.
    - `target_static(targeted=False)` was added to the engine for the plug-in arm. The Lemma-1 arm is study-side: it replaces `du`/`oof_du` and calls `target_static`.
    - The pilot fits every cell of a law on one shared draw with shared folds, which makes the truth-cell difference paired. The pilot also covers the Sv and S_cont truth cells, for c.
    - The q3+L1u and b3 necessity arms reuse their parent's count. If the consistent family sizes above 2,000, they run above 2,000.
    - Three choices outside the plan:
      - A primary phase: S and S0 at R = 1,200 (the harness needs one; about 2,400 fits).
      - pending_reference `medoutcon`, comparison "matching implementation".
      - Document path `method-evidence/mediation-effects.md`; the page itself is step 6.
    - The `x5s-controls` stream draws nothing. The derived calibration controls use the harness's noise stream, and the second arms reuse their parent's draws.
    - Calibration has no efficiency band, and must-fail L1u rows are bias-only rows carrying q3's SE.
  - **Next.** A runner brief for the pilot, then `summarize` / `classify`, then the declaration commit, which sets CONSISTENT_REPLICATES, PILOT_READINGS and PILOT_DEMOTED.
