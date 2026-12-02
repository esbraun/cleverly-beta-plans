# X131 progress

## Current state

- State: Part A implemented on cleverly-tmle `claude/project-thread-p97afc` @ b49f1156 (7 commits); implementation review next. Draft PR body `rows/X131/pr-body.md`. Sources: `sources.md` (Haider), `sources-2.md` (Austin 2020, Andres 2018), `sources-3.md` (Gerds and Schumacher via Mogensen et al. 2012).
- Thread: "Add survival nuisance calibration (X131)" (cmsg_01SGEzGjUnRawkmyRzYxJfL9Pf6VZTcRz1RuYVdsS9fkNr).
- Branches: plans and cleverly-tmle `claude/project-thread-p97afc` (Part A code, tests and docs pushed, 7 commits eb9644c0..0e892686).
- Open PRs: none.
- Running jobs: none.
- Open decisions: Eric card 2026-12-02: omitted-interaction cells as blind-spot readings (recommended) vs gated at n~15,000 vs dropped; plan proceeds on the recommendation.
- Next step: implementation review of Part A, then P0, the study driver and design test.

## Log

One dated entry per step, newest last.

- 2026-11-30: row proposed from the X130 survey (`rows/X130/survey.md`).
- 2026-12-02: Eric approved the split; row claimed and queued.
- 2026-12-02: thread started; sources-2 and sources-3 read locally (#1251, #1252); Part A plan rev 1 (interval-form PIT, null-centred Wald with merged low bins, descriptive IPCW time-t table, study survival-calibration-continuous ~26 CPU-h).
- 2026-12-02: plan review 1 (amend then implement; 5 majors, 8 minors, 4 nits); rev 2 adopts all.
- 2026-12-02: plan review 2 (amend; 1 major R1 scope axes, 6 minors, 3 nits); rev 3 adopts all.
- 2026-12-02: plan review 3 (amend; 2 majors N1 containment literal, N2 event-count axis); rev 4 adopts all.
- 2026-12-02: plan review 4: implement (0 blocker, 0 major, 3 minors, 2 nits); rev 5 fixes them; loop closed.
- 2026-12-02: Part A implemented on cleverly-tmle `claude/project-thread-p97afc` (eb9644c0..0e892686, pushed): record arrays and `grid_end`; `survival/_pit.py`; `CensoredPIT`, `RiskCalibration`, `nuisance_models().calibration/.risk_calibration`, `censored_pit(result, bins=10)` with refusals; plot path (refusal removed, matrix flipped to draws); `assess()` detail and licensed-rejection warning; `_interpretation.py` observed-share axis, `censored_pit_configuration`, `CENSORED_PIT_INSTRUMENT`, `_share_axis_problems` switch, describe/plain_scope clause skip, `_plain_inference` phrase; no VERDICT_EVIDENCE row; roadmap X131 section and section 7 docs. Draft PR body `rows/X131/pr-body.md` (docs_impact PASS with waivers). Validation: ruff format/check clean over the tree, mypy clean (329 files), `tests/unit/test_censored_pit.py` 55 passed, targeted suites 1367+1912+6882+90 passed after one fix (below), `nox -s docs` passed, the exact-event-times slow notebook test passed, `python -m tests.prose --update` leaves the ledger unchanged. Source mutations (copied to /tmp with sha256, restored and checked): survival_before read from the through curve, retention_through read from retention_before, the risks weighted by S(u) instead of S(u-), observed share ignoring the cut, observed-share containment switched off: each caught. The own-vs-through index swap on in-grid times is an equivalent mutation (both indices name the row's own time), so the witness targets the before/through array swap instead.
  Decisions to review:
  1. `_pit.py` stays a leaf (numpy, scipy): it holds the arrays-level `pit_reading` and `risk_table`; the record-level assembly (plan: `censored_pit(record, data, ...)`, `risk_calibration(record, ...)` in `_pit.py`) lives in `survival/diagnostics.py` as `_reading` and `_risk_tables`, since `CensoredPIT` is a report class there. The study calls `_pit.pit_reading` as planned.
  2. Mutations: (a), (c), (d), (e) and (f)/(g) are flags of `pit_reading(_mutation=...)`; (f) and (g) are one flag, `past_before`, read in each run. (b) cannot be a flag, because the helper sees only (time, status): the test builds the law with ties read as censored and runs the shipped path. The time-t table's two mutations substitute the input (G(T) for G(T-), any-cause status).
  3. Risk deciles: interior decile edges (`numpy.quantile` at 0.1..0.9, unique), a row's bin = the number of edges strictly below its risk, empty bins dropped. This keeps tied rows together and gives three bins for three balanced distinct risks; using all eleven quantile edges would leave a one-row bottom bin on continuous risks.
  4. Wald at rank 0 (every row contributes the group widths) is withheld with its own reason. A licensed reading passes when p >= 0.05 (`PIT_LEVEL`). The in-sample withholding takes precedence over the other reasons.
  5. The observed-share containment reuses `EVENT_SHARE_STEP` (1e-4) as its rounding allowance.
  6. The clause skip in `describe`/`plain_scope` keys on `scope.methods <= {"ContinuousSurvivalTMLE"}`, so it also drops "no missing or censored data" from the X101 estimator rows' descriptions (no doc or test quotes it).
  7. The engine's risk sum is one `einsum` per arm with no (J, block, M) temporary: the first version (cumsum over a fancy-indexed copy) broke `test_continuous_survival_memory.py` (initial phase ~2-3% over its prediction). Cost about 0.9 s at n = 4,000, M = 3,000, K = 3. It is skipped when an infinite jump makes the fit a data failure (it raised a RuntimeWarning that tests treat as an error).
  8. The default plot title is "Calibration of the fitted curves" (the 50-character title rule).
  9. The matrix sweep's `continuous_survival` kind turned out cross-fitted (its PIT prints p-values), not in-sample as plan section 4 item 5 assumed; the matrix test checks the panels and subtitle form without assuming either.
  10. Commit subjects carry an "X131:" prefix, which docs/development/pull-requests.md forbids (and a PR lands as a merge commit): reword before the PR (needs a force push, not done here).
- 2026-12-02: implementation review fixes (impl-review.md, Remediation): all five findings adopted, none rejected; cleverly-tmle b49f1156..a130c881 (7 commits, pushed). M1: `_memory.record_readers` = 8n(JQ+3) in `fixed`, the band phase and `bootstrap_held` (now takes `causes`); a 24-target-time memory fixture (n=4,000, J=2) that fails its bound without the term; it also exposed a pre-existing leak (the walk's `chosen`/`judged` names kept two (n, P) trial arrays alive through the next and final passes, 3.8 MB over at K=24 on the base commit), fixed result-neutrally in `_chunked.run_walk`. m1: plot refuses a reading with no masses, with its reason. m2: lower-end counting test (fails under upper-end mutation). m3: Ĝ(T−)=0 gives weight inf without a warning, bin observed nan, largest_weight inf, below_floor counts it, plot note. m4: methods.md autosummary and object-index.rst. Validation: ruff format/check clean, mypy clean (329 files), memory+bootstrap 57 passed, censored PIT + continuous survival + blocks + plotting x100 continuous + result matrix + memory 1887 passed, documentation api/links/prose/examples passed, `nox -s docs` passed, docs_impact PASS.
