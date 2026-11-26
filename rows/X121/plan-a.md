# X121 part (a): `interventions` notebook

Plan for part (a) only. Source: `reviews/ex-interventions.md` (IV-*), plus EC-44 from
`rows/X122/reviews/ex-coverage.md`. Re-checked against cleverly-tmle main `e671bb7c5` (0.2.8) on
2026-11-26 by running every non-refit cell and probe calls on the notebook's own fits. Fix-9 has
merged, so the raise items no longer wait. One cleverly-tmle PR on branch
`claude/project-thread-5b04zg`. Docs-only for the library; the page's own dose probe is rerun
(below). No registered study runs or changes.

## Where each finding stands at `e671bb7c5`

Main path: 2,577 of 2,600 words (`scripts/render_for_reader_review.py`). Every main-path addition
below is paid for by the trims listed under "Budget".

| id | state | action |
| --- | --- | --- |
| IV-S1 version | stored output is 0.2.8, but the stamp records `cleverly_worktree_clean: False` | re-execute once from a clean tree at the end |
| IV-S2 "No simulation study covers these limits for a regime contrast" | still in the `bound` dropdown | say that `ovb-limit-coverage.md` cell O3 covers a stochastic regime (coin vs always) with saturated GLMs, and no study covers a deterministic rule with boosted, cross-fitted models, so the limits print as descriptive; link the page |
| IV-S3 log-odds sentence | still in `surface-intro` | replace with the outcome axis (IV-U1) |
| IV-S4 private-repo `x86d` numbers | gone (X119 part (a) removed them) | none |
| IV-S5 raise numbers | current after Fix-9 (0.778, 78.2%, 43.0%). The `shift-support-reading` dropdown still quotes the 120-draw `sweep_dose.py` run made before the smooth density reading and says so | rerun the probe (below) and quote the new log; drop the "not repeated" sentence |
| IV-S6 protocol comment order | `horizon` listed beside `time_zero`, but the output prints it after outcome | reorder the comment to the printed order |
| IV-U1 outcome axis | grids use `outcome=(0.0,)` | grid `treatment=(0.0, 0.1) x outcome=(0.0, 0.3)` on all three fits (below) |
| IV-U2 refutation | screen only, `placebo` and `subset` | all three tests on the screen and the nudge; `placebo` on the raise at `R=10` (below) |
| IV-U3 support labels | nudge and raise readings drop the label | print `support` in both tables; one sentence each |
| IV-U4 truncation curve | fit note [4] points to it; the dropdown says "the cap changed no weight" | screen curve in the `regime-support` dropdown (below); the nudge refuses it by design, one clause |
| IV-U5 figures | none | one figure: `plotting.overlap` for the screen in `regime-support`, with the share of rows near 0 and 1 printed beside it (judgement; the review marks it optional) |
| IV-U6 sample-derived limit | sentence still in `dose-identify-reading` | rewrite: the limit here comes from the staffing plan; a limit read from the data is a different, declared policy (`DoseQuantile`, `SupportBoundary`), linking `user-guide/estimands.md` |
| IV-U7 `where-next` | three links | add `treatment-rules.ipynb`, `schedules-and-intensity.ipynb`, `weekly-outcomes.ipynb`, `plots.ipynb` |
| IV-U8 screen model checks | only the nudge prints a calibration slope | print the screen's propensity calibration slope 0.935 (SE 0.054) and outcome regression slope 0.954 in `regime-support` |
| IV-U9 borrowed refusals | no link; "by design" vs "not yet" not said | link `technical-reference/validation-methods.md#sensitivity-to-untestable-assumptions`; nudge refused by design (the tilt reads the treatment model), raise not yet (roadmap X82) |
| IV-P1 one-sample sentence | in `nudge-model` under Go deeper | move to `interpret` |
| IV-P2 association landmark | naive difference inside `data` | split into `association-heading`, `association`, `association-reading` ("Why a simple comparison misleads"); keep `data`'s callback names |
| IV-P3 changed protocol fields | nudge and raise readings do not name them | one clause each, from the sets the callback already asserts |
| EC-44 other policy types | none | a dropdown under Go deeper (below) |

## Probe results on the page's fits (`e671bb7c5`)

- Support: nudge `experimental` ("No registered study covers this configuration. Nearest row:
  T02.continuous (canonical-cvtmle), differing on family"); raise `supported` on all three rows.
- `truncation_curve()` on the screen: across limits 0.001 to 0.2 the screen moves at most 0.00085
  (0.18 standard errors), offering everyone at most 0.0018 (0.29); 0.2% of rows sit at the fitted
  limit 0.0114.
- `nuisance_models` on the screen: propensity calibration slope 0.935 (SE 0.054), outcome regression
  slope 0.954.
- Outcome axis, 2x2 grid: the outcome-only cell (0.3) moves the screen -0.2 SE (induced outcome
  association -0.211, treatment association 0.003), the joint cell -6.4 SE against -6.1 for the flip
  alone. Nudge: -0.2 and -7.8 against -6.4. Raise: -0.2 and -2.6 against -1.1; its
  `induced_outcome_association` is `None` (no `q_bounds` on the raise), so the raise's outcome
  strength reads in outcome SDs. Times: 2.4 s, 2.1 s, 15.4 s.
- `refute(placebo, subset, random_common_cause)` at the default `R=20`: screen 44 s, nudge 49 s,
  raise 213 s. Every verdict prints `descriptive`.

## Changes

### Main path

- `protocol`: comment order fixed (IV-S6).
- `data` / new `association`: the naive comparison and the 0.199 vs 0.163 reading move under the
  heading "Why a simple comparison misleads" (IV-P2). Word-neutral apart from the heading.
- `regime-support`: add the screen's two model slopes (IV-U8) and the overlap figure with its
  printed shares (IV-U5). The reading adds one sentence on the slopes, naming the fitted model and
  that an in-sample slope near 1 does not show the model is right.
- `regime-support` dropdown (free): replace "so the cap changed no weight in the standard error"
  with the truncation-curve result, computed in the cell (IV-U4).
- `incremental-identify-reading`: "Its description changes the strategies, versions and rationale"
  (IV-P3).
- `incremental-fit`: print `support`; reading: `experimental`, nearest registered row differs on the
  outcome family (IV-U3).
- `dose-identify-reading`: IV-U6 rewrite and the changed fields (IV-P3).
- `dose-fit`: print `support`; reading: `supported`, which means a registered study covers this
  kind of fit (with the true density); this fit learns its density, which the Go deeper dropdown
  checks by simulation (IV-U3). Link `method-evidence/validation-grid.md`.
- `bound-reading`: the refusal sentence names "by design" and "not yet" and links the owning page
  and X82 (IV-U9).
- `interpret`: the one-simulated-sample sentence (IV-P1).

### Budget

About +130 main-path words. Trims, chosen at implementation with exact counts until the page is at
or under 2,600: the cross-fitting paragraph of `dose-fit-heading` moves into its existing dropdown
(about 55 words); the death-before-day-30 sentences of `dose-identify-reading` move to a dropdown
(about 35); `why-not-ate`'s middle sentence tightened; the duplicate explanation of the effective
sample size in `regime-support-reading` shortened. No condition a claim needs is dropped; each moved
condition stays in a dropdown on the same section.

### After "Go deeper" (free of the budget)

- `method-evidence`: unchanged apart from a link to the support labels' owner if the readings need
  it.
- `nudge-model`: drop the moved sentence.
- `refute-heading`, `refute-regimes`, `refute-regimes-reading` (IV-U2): the screen and the nudge get
  `placebo`, `subset` and `random_common_cause` at the default `R`; the raise gets `placebo` at
  `R=10` (about 35 s), because its full set takes 213 s and the page's refit budget is 5 minutes.
  One table of all rows. The reading says each test's expectation, that no simulation study backs a
  verdict for these fits, and names the tests the raise skips and why (cost, in seconds).
  Refit budget: about 44 + 49 + 35 s refutation, 20 s surfaces, plus `bound`; measured before the
  PR and kept under 5 minutes.
- `surface-intro`, `sensitivity`, `sensitivity-other` (IV-U1, IV-S3): heading "Simulate a hidden
  confounder". The grid adds `outcome=(0.0, 0.3)`; the cells print the movement in standard errors
  and both induced associations (the outcome association as a correlation where the fit has
  `q_bounds`; for the raise, in outcome SDs). Reading: the outcome-only cell barely moves any
  estimate because a hidden variable that does not change who gets navigation does not confound;
  the joint cell is the confounding stress; the flip-only cell is mislabeled offers. A stress
  surface, not a bound. `sensitivity-other` reads the nudge and the raise the same way.
- `bound` dropdown (IV-S2).
- New dropdown "Other policies the same code fits" (EC-44), after `sensitivity-other-reading`: one
  line each for `IncrementalMean` and `ModifiedTreatmentPolicy` (the means instead of the
  contrasts), `Scale`, `Piecewise`, `ModifiedPolicy` with a `Randomizer`, and `RiskRatioTilt` (fit
  with `TMLE(policies=...)`; the typed requests refuse it), each with its call and a link to
  `user-guide/estimands.md`, whose examples run in the docs tests, and the evidence row
  `point-modified-treatment-policies.md` (which has no cell for a risk-ratio tilt or a randomized
  policy). No fits: a fit without a truth for those maps would add numbers the page cannot check.
- `where-next` (IV-U7).

### Probe

`reviews/notebook-review/probes/interventions-final/sweep_dose.py` follows the renamed API
(`make_shift_dose(policies=...)`, estimand prefix `ate_policy`) and reruns `quad_rboost40` (the
page's configuration) and `quad_oracle320` on seeds 9000 to 9119, 4 workers, about 8 minutes.
`summarize.py` rewrites `summary.log`; `sweep_dose_n4.log` is replaced. The dropdown quotes the new
coverage and average weights, and the callback asserts them against `summary.log`.

### Callback `tests/unit/tutorial_semantics/interventions.py`

`REFIT_CELLS` unchanged in membership (the refit cells stay `bound`, `refute-regimes`,
`sensitivity`, `sensitivity-other`). New assertions: support labels; the screen slopes; the
truncation-curve maximum move; the association cell's numbers; refutation rows for every test
shown, with the raise at `R=10`; outcome-axis cells (outcome-only move small, joint move larger
than flip-only for the screen and the nudge, as the reading says); new probe decimals in
`UNPRINTED_DECIMALS` with their source; prose-phrase checks for the moved sentences.

### Other files

None expected. `docs/development/example-notebooks.md` already lists `interventions` for its
families. Prose ledger, `tests.docs_impact`, `nox -s docs`.

## Checks

`ruff format`/`ruff check` on the notebook; commit; `scripts/execute_notebook.py` from a clean tree;
`--check`; `python -m tests.prose --path docs/examples/interventions.ipynb`; `pytest
tests/unit/test_documentation_runtime.py -k interventions` (fast and `-m slow`),
`test_the_derived_refit_cells_are_the_reviewed_ones`, `test_documentation_links.py -k
interventions`; render script for the budget; `nox -s docs`. No full suite in the cloud. Not a
whole-page rewrite, so no reader review; the implementation review reads the new sentences for
plain language.

## Not in this part

No library change. The raise's refusals (omitted-variable bound X82, `plasmode` on a continuous
treatment, `truncation_curve` on the nudge) are documented limits.

## Plan review (Opus, 2026-11-26) and remediation

Verdict: implement after fixes. Each finding and what the implementation does:

1. major, the joint cell is mostly the flip. Fixed: the reading takes joint minus flip-only as the
   confounding part (screen -0.3 SE, nudge -1.4) and says that with an induced treatment
   association of about 0.04 the binary flip opens almost no confounding path, so the surface says
   little about confounding for the screen and the nudge; the omitted-variable bound stays the
   screen's confounding check. The callback asserts the joint-minus-flip sign and the small
   treatment association.
2. major, the raise's outcome strength is in raw score units. Fixed: the raise's grid uses
   outcome strength 0.6 (implied correlation -0.6/sqrt(var Y + 0.36), about -0.20, close to the
   screen's -0.21); the cell prints that correlation, and the reading says the strengths differ by
   design so the two cells are comparable.
3. major, the raise placebo sits above zero (t about 3). Fixed: the table prints the t statistic
   for every row; the reading says the shuffled-dose refits sit consistently above zero, names the
   in-sample learned density as a possible cause marked as a guess, and the callback pins it as a
   relation (mean above zero, t above 2) without a pass.
4. minor, raise refutation set. Fixed: `placebo` and `subset` at `n_replicates=10`; the reading
   names `random_common_cause` as skipped for time. Total refit time measured before the PR.
5. minor, raise refusal. Fixed: "no bound is derived yet for a fitted dose density (X82)"; nudge
   "by design, because the tilt reads the treatment model, which the bound would perturb".
6. minor, `supported` for the raise. Fixed: the label matches the fit's configuration (density
   route, in sample, continuous dose); the registered study gives the true density, and the
   `sweep_dose` dropdown checks the learned one.
7. minor, word budget. Fixed: the overlap figure, its reading and the slope reading go into the
   `regime-support` dropdown; main-path additions shrink to the support sentences, changed-field
   clauses, IV-U6, the refusal clause and the moved sentence, paid by the listed trims.
8. minor, figure companion. Fixed: the cell prints, per arm, the share of rows with fitted offer
   probability below 0.05 and above 0.95; the reading names the polynomial logistic model and what
   it cannot see (the `age` step).
9. minor, EC-44. Fixed: two sentences plus a link to `user-guide/estimands.md` (its table and
   tested examples), no copied list.
10. nit, IV-S2 wording: the screen's models named exactly (boosted outcome model, polynomial
    logistic treatment model, cross-fitted); O3 has a binary outcome.
11. nit, truncation curve: SE is the fit's; the 0.2 limit caps 10.9% of rows; the curve shows
    reliance on large weights and is not a validity check.
12. nit, IV-U6: a data-derived cap needs `target=` and rests on exact-law tests at one decision.
