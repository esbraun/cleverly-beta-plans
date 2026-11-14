# X100 plan review (rev 1.1)

Reviewer: adversarial statistician and code reviewer, 2026-11-14. Read against cleverly-tmle
`claude/project-thread-oeq4qj` @ `16f268d9` (Fix-13 on main `709e2207`) and X6 PR C at
`origin/claude/project-thread-jceyf4` @ `99c20c7f`.

**Verdict: amend then implement.** 0 blockers, 7 major, 6 minor, 2 nits.

Part A is sound and can go as written once X6 PR C merges. Part B states three times that it reads
arrays the fit holds when the fit does not hold them (B3, B5, and B2's source branch). Two of its
honesty rules pick the wrong population or draw the wrong limits (B4, B1). The plan also drops the
`calibration` and `balance` cells that the X100 roadmap section lists. Closing X100 while those
refusals still name it would fail `test_refusal_codes.py`.

## Verified claims

| claim | where checked | result |
| --- | --- | --- |
| longitudinal `curve` keywords | `plotting/_curves.py:398-425` | holds |
| `result.curve(scale)`: target times only, refuses survival scale with several causes, band columns, `support` column | X6 `survival/result.py:699-845` | holds; `band_lower/upper` exist only when the fit has a band, and are `None` per row outside the band family |
| `rmst`/`rmtl` refuse a tau outside `restricted_horizons` | X6 `result.py:1032-1050` | holds |
| Continuous-survival `curve` refusal names X100 | `_curves.py:487-497` | holds |
| `Mechanism.treatment[0]` is the node-1 probability | `sequential.py:297-316` (class at 297; 314 is its docstring) | holds. Unbounded and out of fold. Later nodes of a held fit are exactly 1 (probe below) |
| `node_weights` reads the per-node factor | `longitudinal/weights.py:168-286` | **does not hold.** It returns the cumulative product (`cumulative`, `cumulative_unbounded`) and `followed = trained_on`. It holds no per-node factor |
| `g_bounds` bounds the treatment probability | `sequential.py:479-499` | **does not hold.** It bounds the running product of treatment and censoring factors |
| CTMLE "selected model's probabilities" | `collaborative.py:2020-2110` (`assemble_mechanism`) | each arm has its own selected candidate at the **last** horizon. `treatment_observed[0]` mixes candidates row by row according to the arm each row received |
| `SurvivalSelection` (`cv_risk`, `selected`, `moves`) | `collaborative.py:1200-1283` | holds |
| `Nuisances.pibar` available to draw | `estimators/atmle.py:729`, `AdaptiveTMLEFit` at 1519-1531 | **does not hold.** `Nuisances` exists only during fitting. The fit and the result keep only summaries (`external_source_min`, quantiles, `trial_row_treatment_range`). Raw `pibar` (unclipped, `atmle.py:1594-1597`) feeds the summary; the clipped one feeds targeting |
| `SOURCE_FLOOR`, `external_source_min` | `atmle.py:109, 2392-2409` | holds; the floor is checked against **raw** `pibar` on external rows |
| SNMM "from the fit's treatment models" | `longitudinal/structural.py:1085-1110, 2151-2170` | **does not hold.** `StructuralDiagnostics` keeps `extreme_share` and eigenvalues only, with no per-row probability |
| `ContinuousSurvivalRecord` holds only selections | `survival/engine.py:85-145` | holds; hazard selections are "the first fold's when cross-fitted" |
| B2's arrays come from `claude/x6-assess` | `git ls-remote origin` → only `jceyf4`, `oeq4qj`, `x6-part-a`; `grep -rn treatment_probability` over the plans repo finds only this plan | **does not hold.** The branch does not exist, and neither X6's plan nor X101 plans the storage |
| targeting weights `(2, n, M)` | `survival/_targeting.py:50`, `engine.py:579-586` | 1/max(π·S_c(u⁻), floor) over **both arms and the whole grid**, with floor `5/(√n log n)` when `g_bounds="auto"` |
| `LongitudinalNuisanceRow.model` | `validation/longitudinal.py:532` | holds; the report carries `calibration` too |
| `_diagnostics.py:_ctmle` | line 644 | holds |
| Fix-13 matrix | `tests/unit/test_plotting_result_matrix.py:282-470` | X100 cells: overlap ×6, balance ×5, learners ×5, calibration ×5, curve ×1, weights ×1 |

Probes, run from `/home/user/cleverly-tmle` with `PYTHONPATH=. .venv/bin/python` on the matrix fixtures:
- `_time_to_event()`: iterated-mean; node-1 arm1 probability spans 0.31 to 0.62; nodes 2 to 4 are all 1.0; `g_bounds=(0.01, 1.0)`.
- CTMLE fixture: `selection` keys `('arm1',2),('arm1',4),('arm0',2),('arm0',4)`, `selected = 0` for all four, terms `((),())`.
- Hazard `TimeToEvent` fit (`survival_model="hazard"`): `mechanism` present; nuisance rows have roles `{treatment, censoring, hazard}`; the treatment row has `learner_weights == {}` and a calibration table.

## Findings

### 1. major: calibration and balance are missing, and closing X100 would orphan their refusals

Evidence: the roadmap X100 section on the branch lists "`learners` **and `calibration`** for a
longitudinal fit … continuous-time survival … adaptive TMLE" and "`balance` for a longitudinal **and
a continuous-time survival fit**". The matrix pins `calibration: "X100"` for `ltmle_repeats`, the
three `time_to_event_*` fits and `adaptive_tmle`, and `balance: "X100"` for those four fits plus
`continuous_survival`. The plan has no calibration part. Its out-of-scope list names only
longitudinal balance. Plan section 6 still says "X100 leaves on delivery".
`test_refusal_codes.py:519` (`test_every_roadmap_id_is_a_literal_with_a_heading`) fails once X100's
heading goes while those refusals still name it. Per-node calibration is cheap:
`LongitudinalNuisanceRow.model.calibration` is populated (probe: hazard fit, treatment row).

Remediation:
- Add part C5: `calibration()` per node and role for `LongitudinalResult`, from the same rows as
  C2, with one small multiple per node and the point calibration drawing reused.
- For adaptive TMLE, refuse calibration with a true reason (`INVALID_DECLARATION`: the nuisance
  report keeps learner names only, `atmle_result.py:574-600`), or store the report. Do not leave
  it naming X100.
- Move balance for longitudinal and continuous-time fits to a new roadmap ID, taken from the
  TRACKER, and repoint those five refusals in PR 1. Alternatively, keep X100 open with only the
  balance bullet and say so in section 6.

### 2. major: B3 and B5 read arrays the fit does not keep

Evidence: see the verified-claims rows for `Nuisances.pibar` and SNMM. Plan section 0/2 says only
B2 needs storage.

Remediation:
- **B3.** Store on `AdaptiveTMLEFit` the out-of-fold raw `g` and raw `pibar` for every row (already
  assembled at `atmle.py:1840-1854` for `pibar`), plus the clip pair `(low, high)`. Add a test that
  the estimates stay bit-identical. Draw raw `pibar` on external against trial rows with
  `SOURCE_FLOOR` as the floor line. That is the array `external_source_min` and the
  `PositivityWarning` read, so the figure matches the summary, and the notes must say so. Draw the
  clip pair as a separate limit, and add a note that targeting moves Π after these initial values
  (`AdaptiveTMLEFit.epsilon`).
- **B5.** Either store the per-node class probabilities with `positivity_margin` (and refuse a dose
  node, whose `extreme_share` is `nan`), or refuse B5 with a true reason. In a structural nested
  mean, the treatment model enters as the centring E[A_t | H_t] of g-estimation, not as an inverse
  weight. So the figure should mark `positivity_margin` from 0 and 1, the summary's own rule, and
  draw no `g_bounds`.

### 3. major: B4 draws the wrong population, and its test compares against a field that does not exist

Evidence: "units still following it and uncensored" is `trained_on`, the rows that followed the
regimen **through** node t (`sequential.py:711-715`). Conditioning on A_t = d_t selects units with
a large g_t(d_t), which hides the very units whose probability is near 0. The decision population
at node t is `at_risk`: a regimen-consistent, observed history before A_t (`sequential.py:716-720`).
The point `overlap()` draws both groups as a mirror. `NodeWeights` holds cumulative products only,
so "values equal `node_weights` factors" cannot be tested as written.

Remediation:
- Draw g_t(d_t | H_t), from `mechanism.treatment[t-1][label]`, over `at_risk` rows. Mirror the
  followers at t against those who deviated at t, as the point layout does.
- Draw the censoring panel over the followers at t, the population C_t is modelled on.
- Draw no `g_bounds` line on a per-node panel. Add a note that the bounds apply to the cumulative
  product, and point to `weights()` for that product.
- Test against `mechanism.treatment`, not `node_weights`. Add a mutation control that draws
  `trained_on` instead of `at_risk` and fails, on a fixture where some rows deviate at node 2 with
  a small g.

### 4. major: B1 draws `g_bounds` as a limit on g, and the CTMLE layout is wrong

Evidence: `g_bounds` bounds g·G_k cumulatively (`sequential.py:490-498`; on a hazard fit
`cumulative` is g(A)G_k(A), lines 903-905). The point layout draws P(A=1) in one panel and assumes
P(A=0) = 1 − P(A=1). On CTMLE, `treatment[0]["arm1"]` and `["arm0"]` come from **different**
selected candidates (`assemble_mechanism`), selected at the last horizon only, so that identity
fails. An earlier horizon's estimate used other selections that the result does not hold. The
matrix fixture hides this because both arms selected M0.

Remediation:
- For non-CTMLE fits, draw the node-1 column of `treatment_observed[0]`. It is out of fold, does
  not depend on which regimens were declared, and is unbounded. Do not draw the bound on the g axis.
- Put `g_bounds` on the `censoring=True` panel, which draws the cumulative product
  `cumulative_unbounded[:, t-1]` of the chosen horizon. There the bound is real, and the share of
  rows beyond it can be read against `cumulative`.
- For CTMLE, draw one panel per arm: P(A=a | W) from that arm's candidate, received-a against the
  rest. Title it "selected at horizon H (the last)" and add a note that other horizons' selections
  are not drawn.
- For a fit with `repeats > 1`, add a note that the figure shows the first draw, as point
  `overlap()` does.

### 5. major: B2 and B6 depend on storage that nobody owns, with the wrong shape

Evidence: no `claude/x6-assess` branch or plan (see verified claims). The bounded quantity is
π(a|L)·S_c(u⁻|a,L) for **both arms** over the grid (`engine.py:577-586`). `last_time_floor_share`
counts counterfactual arms too. Plan B2 stores `treatment_probability (n,)` and
`censoring_survival (n, K)` and leaves the arm and the left limit unspecified. Eric's directive is
to fold the plot changes into in-flight work.

Remediation:
- Ask the X6 thread, through the coordinator, to add the storage in PR C, which is under review
  and already edits `engine.py` (+766 lines on the branch). Otherwise X100 PR 2 owns it after PR C
  merges.
- Store `p1` (n,), `retention_before` at `target_index` for both arms, shape (2, n, K), and the
  resolved floor. Add a test that the estimates stay bit-identical.
- Because S_c(u⁻) is non-increasing, 1/(π S_c(t_k⁻)) is each row's largest unbounded weight up to
  t_k. B6 must say that, draw the floor as the limit, and draw the received arm by default. A
  counterfactual-arm view should come only on request, labelled as such.
- Tell X101 (assessment of continuous survival), which will need the same arrays for a positivity
  report.

### 6. major: three tests cannot fail on the shipped fixtures

Evidence: CTMLE `selected == 0` for every arm and horizon (probe). So C1's "marked position equals
`selection.selected`" passes for code that always marks M0, and a B1 CTMLE test cannot tell the two
arms' candidates apart. C2's "weights sum to 1 and equal the report's" has no Super Learner fixture:
the matrix fits use single learners, and `learner_weights == {}`.

Remediation:
- Add a CTMLE fixture with a strong confounder so that `selected > 0` and the arms' selections
  differ, and assert both before the drawing assertions. Add a mutation that marks
  `argmin(train_risk)` and fails.
- Add an LTMLE fit with a two-member `SuperLearner` on one node role.
- Add a matrix-flip check per part: `EXPECTED` cells change in the same PR.

### 7. major: B1's mutation control is too weak

Evidence: "node 2's probabilities fail on a fixture whose nodes differ". On every held design,
nodes after 1 are exactly 1.0 (probe; `assemble_mechanism` writes `np.ones`), so any check fails
them. The bug B1 can actually have is drawing the bounded cumulative or the regimen dict in place
of the unbounded node-1 probability.

Remediation: use a mutation that draws `cumulative[:, 0]`, on a fixture with censoring at node 1
and a row below `g_bounds[0]`, and assert that it fails.

### 8. minor: C2's single-learner bar contradicts the point path, and its panels are ambiguous

Evidence: the point `learners()` raises `ValueError` "no nuisance model here was fitted by a Super
Learner" (`_diagnostics.py:629-633`). The longitudinal report has no learner name in
`learner_weights` for a single learner. Outcome rows repeat per regimen, horizon and cause, and per
`draw` on a repeated fit, so "nodes on the x axis" is not one value per node.

Remediation: refuse a single-learner fit as the point path does. Those matrix cells then flip to
`ValueError`, not "draws". Add `regimen=`, `horizon=` and `cause=` with the defaults
`node_weights` uses, take the first draw, and add a note that the weights are averaged over folds.

### 9. minor: C3 does not label its fold

Evidence: `HazardSelection` is "the first fold's when cross-fitted", and `propensity is None` for a
user learner (`engine.py:89-96`).

Remediation: subtitle the figure "first fold's selection" when `record.cross_fitted`. Omit the
propensity panel when it is `None`, and test both cases.

### 10. minor: C4 can only refuse

Evidence: `AdaptiveTMLENuisanceReport.learners` is `(role, learner_name)` and holds no weights
(`atmle_result.py:213, 597-599`).

Remediation: state that C4 refuses with `INVALID_DECLARATION` (not X100), or store the Super
Learner diagnostics. Pick one now, because finding 1 depends on it.

### 11. minor: the PRELUDES rule is misstated

Evidence: `PRELUDES` is keyed by document (`test_documentation_runtime.py:286-310`).
`user-guide/survival.md` and `longitudinal.md` already have `""` entries, so their new fences must
build or reuse a fit on the page (`exact_risks` at `survival.md:177`). `trial-with-external-data.md`
uses its own reader-file setup (line 230).

Remediation: reword the rule. A new fence runs under the page's existing prelude, and only a new
page needs an entry.

### 12. minor: the notebook rule and its cost are not covered

Evidence: `docs/development/example-notebooks.md` requires a printed companion beside every figure
(`test_every_published_figure_has_a_non_image_companion`), a restamp
(`scripts/execute_notebook.py`), and callback claims in `tests/unit/tutorial_semantics/plots.py`.
`plots.ipynb` has no survival or longitudinal fit today, and its only refit cell is
`simulated-confounding`.

Remediation: list the two new fits, using explicit learners and small n, their printed companions,
and the `check` additions. Run the slow test only for the existing refit cell.

### 13. minor: the user guide and API pages are incomplete

Evidence: `docs/user-guide/results-assessment.md` (prelude `_RESULT`) describes the assessment
plots and is not listed.

Remediation: add it, or say why it does not change. Borrow refusal facts from their owning pages,
per CLAUDE.md.

### 14. nit: the "X96 tutorial rule" citation is unsupported

Evidence: `grep X96 docs/development/` finds nothing.

Remediation: cite `example-notebooks.md` by heading.

### 15. nit: part A should reuse the `targeting()` precedent

Evidence: `targeting()` draws its band "as bracket marks at the grid points (the band holds there
only)" with a thin guide line (`_targeting.py:1-13`).

Remediation: use the same bracket marks. If part A draws no guide line, the two plots differ
deliberately, and the notes must say why. Draw `truth=` as markers at the target times, or as a
line labelled truth.

## Checks with no finding

- Part A honesty, apart from finding 15: it draws only target times, the result's own band and
  intervals, its refusals, and the support labels from the `support` column.
- PR split for part A after X6 PR C; X6's branch does not yet contain `709e2207`, and the plan
  follows the merged version.
- Theory: no new estimand or interval, and no study needed, once findings 2 and 5 add storage with
  bit-identity tests.

## Scope and PR order

- Longitudinal balance should stay out (finding 1), but under a new roadmap ID.
- PR 1 (after Fix-13): B1, B3 with storage, B4, B5 storage or refusal, C1, C2, C5, the C4
  decision, and the balance repoint.
- PR 2 (after X6 PR C): part A, B2, B6 and C3. C3 needs nothing new, but it sits with the
  continuous-survival work. B2 moves to X6 PR C if that thread agrees (finding 5).

## Open questions

1. **Longitudinal balance.** Defer it, as recommended, but under a new roadmap ID that also covers
   continuous-time balance. Neither fits X100 now, and X100 cannot close while refusals name it.
2. **Targeting-convergence plot.** It is not in the X100 roadmap section. Do not build it without
   Eric's request. If he wants it, give it its own ID and avoid the name `targeting`, which is
   already the TOC plot.
3. **B4 cap of 12 nodes.** Drop the cap. `weights()` draws every node with `strip_figure` and no
   cap (`_weights.py`, `_strips.py`). Reuse that layout and keep `nodes=` as an option, so the two
   per-node plots agree.
