<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqCLcYCNY4SXH22biuLgHk4M)_

<!-- Guides: docs/development/contributing.md and docs/development/pull-requests.md -->

## What this changes

The point `TMLE` reads two sampling designs it could only approximate before with fixed
`weights=` (roadmap X7).

- **Two-phase sampling.** A cohort records the phase-one columns $V$ on every unit, and a
  phase-two indicator $C$ marks the units whose remaining columns were measured, with
  $P(C = 1 \mid X) = \pi(V)$. `PointTreatment(phase_two=, phase_one=, sampling_probability=,
  certain=)` and the same keywords on `TMLE.fit` declare it. The fit is the augmented two-phase
  TMLE of Hejazi, van der Laan, Janes, Gilbert and Benkeser (2021), Section 3.2.2, with Rose and
  van der Laan (2011), Section 3.2.1, for a general $V$:
  - a first pass at weights $C/\pi_n$;
  - a basis of its full-data curves, regressed on $V$ by `phase_one_learner`;
  - a sampling tilt along $(1, G)/\pi$, capped at 200 steps, whose non-solve raises a recordable
    `DataError`;
  - a second pass at $C/\pi^*$, reporting $D = (C/\pi^*)D^F - (C/\pi^* - 1)G_n$ on all $n$ rows.

  $\pi$ is declared, or fitted by `sampling_learner`, and bounded below by `sampling_bounds`
  (default $5/(\sqrt n \log n)$). $V$ may hold the outcome, so case-cohort designs are covered,
  with a certainty stratum.
- **Case-control sampling.** `CaseControl(prevalence=, prevalence_se=)` declares design I with
  the weights of van der Laan (2008), Definition 1. Its variance is centred within each outcome
  stratum, and adds the Appendix term when the prevalence was estimated. `CaseControl(matched_set=,
  matched_on=, prevalence_given_match=)` declares design II, with the matched sets as the units
  of a cluster variance.

Every composition the influence-curve construction does not cover refuses before any learner,
with the texts of `two_phase.DESIGN_REFUSALS`. An `implementation_gap` names X7, which keeps
those compositions as its remaining parts. The support key records `weighting="two_phase"` or
`"case_control"`, and for two-phase whether $\pi$ was declared or fitted. It records no learner
class: the S1 booster arm exercises the estimator with an adaptive learner and certifies no
learner class or settings.

Read `src/cleverly/estimators/two_phase.py` first, then
`docs/technical-reference/point-treatment-tmle.md`, "Two-phase and case-control samples".

`ModelSpec` gains `sampling_learner` and `phase_one_learner`, and `Targeting` gains
`sampling_bounds`, so `CausalStudy.estimate` takes all three keywords as it takes the other
settings and passes them to the point `TMLE`. A longitudinal translation refuses them by name. The X7 studies build `TMLE` directly, so this path is not
theirs.

## Evidence

Unit evidence:

- `tests/unit/test_two_phase.py`:
  - the augmented curve against a Gateaux derivative on an exact law, with mutation controls;
  - every sampling and targeting equation solved;
  - reductions to the complete-case and the ordinary fit;
  - the certainty stratum, fill invariance, one fold partition;
  - refits, refutation routing, and each refusal before any learner.
- `tests/unit/test_two_phase.py::TestStudyRoute`: a study-route fit with both learners equals
  the engine fit on the same estimands, another learner in either slot moves the estimate, the
  declared sampling bound reaches the fit, and a longitudinal translation refuses each setting.
- `tests/unit/test_case_control.py`:
  - the weights of both designs;
  - the stratified variance in expectation;
  - the prevalence term against a Monte Carlo over the prevalence, with mutation controls;
  - the cluster variance over matched sets;
  - each refusal.
- The sweep and plot matrix rows `tmle_two_phase` and `tmle_case_control`.

Validation studies, declared at `cf4e6f22`; the gated records' property cells run at R = 3,600
draws per family or design, every primary at 1,200:

| study | role | verdict | regeneration |
| --- | --- | --- | --- |
| `two-phase-tmle` (S1) | gating | pass: 8/8 primary rows (coverage 0.9342 to 0.9592, SE ratio 0.9421 to 1.0317), 28/28 gated property cells and 2 reported (calibration SE ratio 0.9767 to 1.0131, coverage 0.9439 to 0.9556), every control fails as designed, 0 failed fits | `a59318f5` |
| `case-control-known-prevalence` (S2) | gating | pass: 12/12 primary rows (coverage 0.9367 to 0.9600, SE ratio 0.9802 to 1.0301), 52/52 gated property cells and 8 reported (calibration SE ratio 0.9922 to 1.0157, coverage 0.9419 to 0.9522), every control fails as designed, 0 failed fits | `914d8b49` |
| `two-phase-tmle-small` (S1, n = 1,000) | reporting | 8/8 primary rows pass (coverage 0.9417 to 0.9617), 0 failed fits | `40dab1b5` |
| `case-control-known-prevalence-small` (S2, 500 cases) | reporting | 12/12 primary rows pass (coverage 0.9433 to 0.9617), 0 failed fits | `0fba614d` |

The registering commit adds the four study pages under `docs/technical-reference/method-evidence/`,
the two gated rows of the implementation validation grid, and the support rows
`T-two-phase-tmle.{shift,case-cohort}.{declared,fitted}` and `T-case-control.design-{i,ii}`,
keyed on the family and sampling route as declared, with no learner class. The two reporting
records join `EXEMPT_STUDIES`. An in-sample fit those rows key now reads supported; any other
admitted design fit reads experimental. The support key records whether the case-control
prevalence was declared exactly (`prevalence_se == 0`) or with a standard error, and both
`T-case-control` rows hold the exact value, so a fit with an estimated prevalence reads
experimental: no cell measured it.

S3, the R `txshift` 0.3.8 comparator, is non-blocking and waits on the local R queue. A later
pull request registers it.

pytest: 7,507 targeted tests passed at 61f554ab and 1,294 at e35e4851 (support, registry, method-evidence, two-phase and case-control); the full fast suite runs in CI.

## Docs

Updated:

- `README.md`;
- `docs/user-guide/data-design.md` ("Two-phase and case-control samples", one runnable example
  each);
- `docs/user-guide/capabilities.md`;
- `docs/technical-reference/point-treatment-tmle.md` (the new section, the case-cohort reading
  and the estimated-weights pointer);
- `docs/technical-reference/scope-and-refusals.md`;
- `docs/technical-reference/conditional-effects.md` and `docs/technical-reference/dose-response.md`
  (refusal rows);
- `docs/technical-reference/evidence.md` and `docs/technical-reference/index.md` (the registered
  studies);
- `docs/technical-reference/method-evidence/` (the four study pages, the grid rows, the index, the
  pending-comparator table and the red-cell ledger);
- `docs/references.md` (both Rose and van der Laan papers);
- `docs/roadmap.md` (X7 keeps its remaining parts) and `docs/roadmap-delivered.md` (the
  delivered designs with the study verdicts);
- `docs/user-guide/settings.md` (the two learner rows and the sampling bound) and
  `docs/user-guide/methods-learners.md` (the two learner slots);
- `docs/examples/sampling-weights.ipynb` ("Where to go next");
- the docstrings of `data/weighting.py` and `data/known_mechanism.py`.

Docs-waiver: docs/getting-started/quickstart.md: the quickstart fits an ordinary unweighted study, which this change leaves byte-identical
Docs-waiver: docs/technical-reference/cv-tmle.md: ordinary cross-fitted fits are unchanged; the two-phase fold and training-row rules are stated on point-treatment-tmle.md
Docs-waiver: docs/technical-reference/inference.md: no interval status changes; the design variances are stated on point-treatment-tmle.md, the owning page
Docs-waiver: docs/user-guide/assessment.md: assess runs on these fits as on any point fit, and the refused items are owned by point-treatment-tmle.md
Docs-waiver: docs/user-guide/conditional-effects.md: the reader page borrows refusals from conditional-effects.md, whose refusal table now has the design rows
Docs-waiver: docs/user-guide/estimands.md: no estimand or its declaration changed; the designs are declared on the data, as data-design.md says
Docs-waiver: docs/user-guide/policies.md: policy fits on ordinary data are unchanged; the phase-two restriction applies to design fits only
Docs-waiver: docs/user-guide/refutation.md: ordinary refutations are unchanged; the design adapters and refusals are owned by point-treatment-tmle.md
Docs-waiver: docs/user-guide/sensitivity.md: ordinary sensitivity analyses are unchanged; the bounds' design refusals are owned by point-treatment-tmle.md

## Checks

- [ ] `ruff check .` and `ruff format --check .` pass
- [ ] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup` passes
- [ ] `python -m tests.docs_impact` passes: every affected page is updated, or waived above with a reason
- [ ] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [ ] `nox -s docs` passes, if a document or a docstring changed
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass
- [ ] regenerated artifacts carry matching manifest hashes and line-feed endings
- [ ] `docs/roadmap.md` is updated: a delivered item leaves it with a row in `docs/roadmap-delivered.md`, and a new item takes a topic row and a tier

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4Z1zEReX4614tqFu8W
