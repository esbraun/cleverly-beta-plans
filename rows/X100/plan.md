# X100 plan: plots for survival, adaptive and longitudinal fits

Rev 2, 2026-11-14 (rev 1.1 plus the amendments in section 9, which supersede earlier sections where they differ), against cleverly-tmle main `709e2207` (plus X6 PR C branch
`claude/project-thread-jceyf4` for part A). Owner: cloud thread "Review plots for new estimators".
Builds on Fix-13 (closed; archived per `archive/INDEX.md`, PRs cleverly-tmle #649 and #650), whose refusals name X100 and whose result-matrix test
(`tests/unit/test_plotting_result_matrix.py`) pins each cell; each X100 part flips its cells from
"refuses X100" to "draws".

No estimate, interval, band or status changes. Every figure draws numbers the fit already holds,
or holds after a storage-only change (B2), so no study.

## 0. Sources read

- Positivity diagnostics by the distribution of the estimated treatment probability per arm:
  the shipped `overlap()` and `sensitivity.positivity.positivity_report` (code is the reference; no
  new method).
- Longitudinal per-node overlap: the per-node factor of the clever covariate,
  $g_t(a_t \mid \bar L_t, \bar A_{t-1})$ and $P(C_t = 0 \mid \cdot)$, as the shipped
  `longitudinal/weights.py:node_weights` reads it (`weights.py:168`). Standard (Petersen et al. 2012,
  "Diagnosing and responding to violations in the positivity assumption", SMMR 21(1):31-54, section 4,
  the per-time distribution of g); to be read first-hand from the local research thread before the
  B4 docs cite it. The figure does not depend on the citation.
- The collaborative selection path for a time-to-event outcome: Stitelman and van der Laan (2010),
  already read for X91 part B (`X91-sources.md` section 1); the record is `SurvivalSelection`
  (`longitudinal/collaborative.py:1200`).

## 1. Scope

### Part A: `curve()` for a continuous-time survival fit (after X6 PR C merges)

- `curve(ContinuousSurvivalResult, scale="risk"|"survival", measure="curve"|"rmst"|"rmtl", cause=,
  band=, labels=, time_label=, truth=)`, the same keywords as the longitudinal path
  (`_curves.py:398-425`). It reads `result.curve(scale)` (X6 PR C, `survival/result.py:699` on the
  X6 branch), so the result's own refusals hold (survival scale with several causes, an untargeted
  time).
- **Only target times are drawn.** A risk between target times is an untargeted plug-in the fit
  refuses, so the figure draws a marker, its interval and the sup-t band at each target time, and no
  line or ribbon across times. Panels: levels per arm (and per cause with competing risks, one panel
  per cause), the difference below, as the longitudinal plot lays them out. No at-risk panel unless
  the result holds the counts (it does not today; not added).
- `measure="rmst"`/`"rmtl"` draws `result.rmst(arm, tau)` / `rmtl` at the restricted horizons the fit
  targeted (`restricted_horizons=`), with their intervals; other taus refuse with the result's text.
- `ContinuousSurvivalResult.plot(**kwargs)` delegates to `curve`, as `LongitudinalResult.plot` does.
- Notes: the support label of each time (early times read `experimental`), the band kind, and that
  values between target times are not estimated.

### Part B: `overlap()` beyond a point treatment

- **B1 baseline treatment held over time** (`TimeToEvent` hazard and iterated-mean `LTMLE`,
  `SurvivalCTMLE`, `SurvivalDRTMLE`): the node-1 treatment probability the fit used
  (`Mechanism.treatment[0]`, `longitudinal/sequential.py:314`), per arm, with the fit's `g_bounds`, in
  the point-overlap layout. For CTMLE, the selected model's probabilities at the diagnostic horizon,
  labelled as such.
- **B2 continuous-time survival**: reads `ContinuousSurvivalRecord.treatment_probability` (n,)
  and `censoring_survival` (n, n_target_times), which X6 adds in its assessment PR
  (`claude/x6-assess`, storage only, bit-identical estimates tested there). Today the record holds
  only the selection (`survival/engine.py:95`). B2 waits on that PR.
- **B3 adaptive TMLE**: two panels: the treatment probability on trial rows, and the trial-membership
  probability $\pi(W) = P(S = 1 \mid W)$ (`Nuisances.pibar`, `estimators/atmle.py:729`) for trial
  versus external rows, with the floor the summary uses (`external_source_min`, `SOURCE_FLOOR`).
- **B4 per time point** (closes X92's request): small multiples, one panel per treatment node, of
  the probability of the regimen's treatment among units still following it and uncensored, plus,
  with `censoring=True`, each node's probability of staying under observation. `nodes=` selects
  panels; the default draws every node up to 12 and refuses more with the hint to pass `nodes=`.
  Applies to every `LongitudinalResult` with treatment nodes; IPSI and MTP fits, whose treatment
  "probability" is a density ratio, refuse with a true reason (the `weights()` plot draws their
  weights).
- **B5 structural nested mean fits**: per node, as B4, from the fit's treatment models.
- **B6 continuous-time survival `weights()`**: each row's inverse of treatment probability times
  censoring survival at each target time (the weights of `survival/_targeting.py:50`), drawn as the
  longitudinal `weights()` plot draws per node, from the B2 arrays.
- Censoring overlap for B1 and B2 (`censoring=True`): each row's estimated probability of remaining
  uncensored up to the last target time; stored for B2 alongside the treatment probability.

### Part C: `learners()` beyond point fits

- **C1 survival CTMLE path**: one panel per arm and horizon (`SurvivalSelection.cv_risk` against the
  move count, chosen position marked, the move labels as ticks), parity with the point CTMLE path
  (`_diagnostics.py:_ctmle`).
- **C2 longitudinal Super Learner per node**: from `LongitudinalNuisanceDiagnostics.rows[*].model`
  (`validation/longitudinal.py:532`), one panel per role (treatment, censoring, outcome or hazard),
  nodes on the x axis, the stacked learner weights of each node's Super Learner, and a second row of
  panels with each candidate's cross-validated risk. A node fitted by a single learner draws one bar
  labelled with that learner.
- **C3 continuous-time survival**: from `result.record` (the fit keeps no nuisance report, so
  `calibration()` keeps its Fix-13 invalid-declaration refusal), the Cox and propensity library selections (`HazardSelection`,
  `PropensitySelection`: names, losses, chosen): one panel per hazard (each cause, censoring) and the
  propensity, a bar of each candidate's cross-validated loss with the chosen one marked. A discrete
  selector has no weights, and the figure says "chosen", not "weight".
- **C4 adaptive TMLE**: the nuisance report's learners where it carries Super Learner weights; else
  the Fix-13 refusal stays with a reason naming what the report holds.

### Out of scope, with reasons

- Covariate balance over time for longitudinal fits. Well posed (weighted balance at each node among
  regimen followers) but needs its estimand stated from a source (Jackson 2016, Epidemiology 27(6)).
  Open question 1.
- A targeting-convergence plot (the walk's score trace). No defect behind it; Eric's call (open
  question 2).

## 2. Theory

None new. Each figure draws stored quantities. B2 adds storage of two arrays the engine already
computes; the estimates must not move (test). No interval is added; part A draws only the intervals
and band the fit reports.

## 3. Code

- `src/cleverly/plotting/_curves.py`: `ContinuousSurvivalResult` branch (part A) replacing the
  Fix-13 refusal; helper `_continuous_over_time` built on the shared panel helpers of `_over_time`.
- `src/cleverly/survival/result.py`: `plot()`; `src/cleverly/survival/engine.py`: store the two
  arrays (B2).
- `src/cleverly/plotting/_overlap.py`: dispatch per family (B1-B4) replacing the Fix-13 refusals;
  shared histogram/mirror drawing reused from the point path.
- `src/cleverly/plotting/_diagnostics.py`: `learners` dispatch (C1-C4).
- Docstrings: each function's Parameters, Notes ("For this plot the notes say ...") and one Example
  per new family only where it is on the task spine (`EXAMPLE_TARGETS`).

## 4. Tests

- Matrix (`test_plotting_result_matrix.py`): cells flip to "draws"; a cell that refuses unexpectedly
  fails.
- Structural tests that read artists, per part:
  - A: every drawn x value is a target time (honesty: no artist spans between targets; mutation
    control: a version that draws a connecting line fails); interval ends equal `ci_lower/ci_upper`
    and band ends equal `band_lower/band_upper` of `result.curve()`; survival scale with two causes
    raises the result's refusal; RMST at a non-restricted tau refuses.
  - B1: the drawn probabilities equal `mechanism.treatment[0]` per arm (mutation: node 2's
    probabilities fail on a fixture whose nodes differ, asserted first). B2: bit-identical estimates
    with and without storage; drawn values equal the stored array. B3: two panels, the external panel
    reads `pibar` on external rows. B4: panel count equals treatment nodes; values equal
    `node_weights` factors; >12 nodes without `nodes=` refuses.
  - C1: the marked position equals `selection.selected`; C2: weights per node sum to 1 and equal
    the report's; C3: the marked bar is `chosen`.
- Style checks (`assert_no_note_text`, `assert_short_title`) on every new figure; `notes(fig)` holds
  the support labels (A) and the bound lines' meaning (B).
- Notebook: add one figure each to `docs/examples/plots.ipynb` for part A and B4 (X96 tutorial rule in
  `docs/development/example-notebooks.md`); run its slow refit cell.

## 5. Studies

None.

## 6. Docs

- `docs/api/plotting.md` and the module docstring table: which results each plot draws.
- `docs/user-guide/survival.md`: one sentence and a call under the continuous-time section
  (`curve(exact_risks)`) and under overlap; `docs/user-guide/trial-with-external-data.md`: the
  overlap call beside the external-rows note; `docs/user-guide/longitudinal.md`: per-node overlap.
  Each new Python fence needs a PRELUDES entry (`tests/unit/test_documentation_runtime.py`).
- `docs/roadmap.md`: X100 leaves on delivery; X92's moved bullet is gone with it.
- Prose procedure: `python -m tests.prose`, ledger update.

## 7. Order and dependencies

- PR 1: parts B and C (independent of X6). After Fix-13 merges.
- PR 2: part A, after X6 PR C merges (the coordinator relays it). If X6 PR C changes `curve()`'s
  columns, part A follows the merged version.
- B2 touches `survival/engine.py`, which X6 PR C also edits; PR 1 builds on main after X6 PR C if it
  has merged by then, else B2 moves to PR 2 to avoid a conflict.

## 8. Open questions

1. Longitudinal covariate balance over time (Jackson 2016). Recommendation: a later part of this
   row, after a first-hand read through the local research thread; not in PR 1 or PR 2.
2. Targeting-convergence plot. Recommendation: offer to Eric; build only if he wants it.
3. B4 default node cap of 12. Recommendation: keep; longer panels are unreadable and `nodes=` covers
   them.

## 9. Rev 2: plan-review amendments (`plan-review.md`, all findings adopted)

**Scope (finding 1).** Add **C5**: `calibration()` per node and role for a `LongitudinalResult`,
from `LongitudinalNuisanceRow.model.calibration`, one small multiple per node, reusing the point
calibration drawing. Adaptive TMLE `learners()` and `calibration()` refuse with
`INVALID_DECLARATION` (its nuisance report keeps learner names only, `atmle_result.py:574-600`);
C4 is dropped. Covariate balance over time (longitudinal and continuous-time fits) moves to a new
roadmap item **X103 Covariate balance over time** (a first-hand source read, Jackson 2016,
Epidemiology 27(6), comes first). PR 1 repoints those five `balance` refusals to X103. X100 leaves
the roadmap only when no refusal names it.

**B1 (findings 4, 7).** Draw the node-1 column of `Mechanism.treatment_observed[0]` (out of fold,
unbounded, independent of the declared regimens). No `g_bounds` on the g axis: `g_bounds` bounds the
cumulative product g·G (`sequential.py:490-498`). With `censoring=True` a second panel draws the
unbounded cumulative product of the chosen horizon with the `g_bounds` limit, where the bound is
real. CTMLE: one panel per arm, P(A=a | W) from that arm's selected candidate, titled as the
selection at the last horizon, with a note that other horizons' selections are not drawn. A fit
with `repeats > 1` shows the first draw, with a note. Mutation control: drawing `cumulative[:, 0]`
on a fixture with censoring at node 1 and a row below `g_bounds[0]` fails.

**B2 and B6 (finding 5).** Storage spec sent to the X6 thread for its assessment PR (or PR C): `p1`
(n,), `retention_before` at each target index for both arms, shape (2, n, K) (S_c(t_k-) given each
arm), and the resolved floor 5/(sqrt(n) log n); bit-identical estimates tested there. If X6 does not
add it before PR 2, PR 2 owns it. B6 draws 1/(pi S_c(t_k-)), each row's largest unbounded weight up
to t_k, for the received arm by default (counterfactual arm on request, labelled), with the floor as
the limit line.

**B3 (finding 2).** Store on `AdaptiveTMLEFit` the out-of-fold raw `g` and raw `pibar` per row
(assembled at `atmle.py:1840-1854`) and the clip pair; test bit-identical estimates. Draw raw
`pibar` for external against trial rows with `SOURCE_FLOOR` as the floor line (the array
`external_source_min` and the `PositivityWarning` read); the clip pair as a separate limit; a note
that targeting moves the membership model after these initial values.

**B4 (finding 3).** Population is `at_risk` at node t (regimen-consistent observed history before
A_t, `sequential.py:716-720`), not `trained_on`. Mirror followers at t against those who deviated,
as the point layout does. The censoring panel draws P(C_t = 0 | .) over the followers at t. No
`g_bounds` on per-node panels (note points to `weights()` for the cumulative product). Test against
`mechanism.treatment`; mutation control drawing `trained_on` fails on a fixture where some rows
deviate at node 2 with small g. No node cap (open question 3 answered: `weights()` has none).

**B5 (finding 2).** Store the per-node treatment probabilities of a structural nested mean fit
(with the bit-identity test) and draw them with the summary's `positivity_margin` from 0 and 1,
no `g_bounds` (the model is a g-estimation centring, not an inverse weight). A dose node refuses
(its `extreme_share` is nan).

**C1, C2, C3 (findings 6, 8, 9).** New fixtures: a survival CTMLE fit with a strong confounder so
`selected > 0` and the arms differ (asserted first); mutation marking `argmin(train_risk)` fails. An
LTMLE fit with a two-member `SuperLearner` on one role. C2 refuses a single-learner fit as the point
path does (`ValueError`), takes `regimen=`, `horizon=`, `cause=` with `node_weights`'s defaults,
the first draw, and notes weights averaged over folds. C3 subtitles "first fold's selection" when
cross-fitted and omits the propensity panel when it is `None`.

**Part A (finding 15).** Band as bracket marks at target times, as `targeting()` draws its grid
band, with a thin guide line between targets labelled as a guide, or none; whichever is chosen,
`notes()` says values between target times are not estimated. `truth=` as markers at target times.

**Docs and notebook (findings 11-14).** New fences run under each page's existing PRELUDES entry
(`survival.md` reuses `exact_risks`); only a new page needs an entry. `plots.ipynb` gains two small
fits (explicit learners) with printed companions beside each figure, `tutorial_semantics/plots.py`
checks, and a restamp via `scripts/execute_notebook.py`. Add `docs/user-guide/results-assessment.md`
to the page list. The notebook rule is cited by heading in `docs/development/example-notebooks.md`.

**PR order.** PR 1 (now): B1, B3 with storage, B4, B5 with storage, C1, C2, C5, adaptive refusals,
balance repoint to X103, matrix cells flipped in the same PR. PR 2 (after X6 PR C and the storage):
part A, B2, B6, C3.

**Open questions answered.** (1) Balance over time: X103, after a source read. (2) Convergence
plot: not built unless Eric asks. (3) No node cap.

## 10. Implementation notes (PR 1 implementation review)

- C2 and C5 default to the first regimen and name it in the notes; `node_weights` raises when a fit
  holds several regimens, so this differs from "node_weights defaults" for the regimen only. B4 draws
  every regimen up to three and asks for `regimen=` beyond that, because its population and
  probabilities change with the regimen.
- C2 and C5 filter by cause on a competing-risks hazard fit and name the cause in titles.
- The `plots.ipynb` B4 figure (with its printed companion and restamp) moves to PR 2.

## 11. PR 2 implementation notes (PR 2 implementation review, all accepted)

- Part A (`curve()`) splits off into PR 3, after X6 PR C merges. PR 2 carries B2, B6 and C3 on the
  X6 storage merged in cleverly-tmle #657 (`p1`, `retention_before`, `weight_floor`, `arm`).
- B2 `censoring=True` draws pi(a|L) S_c(t_k-|a,L) with the `weight_floor` line, not retention
  alone: the engine floors the product (`1/max(pi S_c(u-), floor)`), never pi alone, so the
  treatment panel has no floor line.
- B6 draws one panel of 1/(pi S_c(t_k-)) per target time. It has no effective-n panel, because
  the result keeps no follow-up times.
- C3 draws the cross-validated losses as labelled dots on an axis that does not start at zero,
  because the summed losses differ only in the fourth significant figure.
- The `plots.ipynb` figures (the B4 figure from PR 1, plus continuous-time survival) move to PR 3
  with part A, since re-stamping the notebook refits every estimator.
