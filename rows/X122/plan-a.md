# X122 (a) plan: exact event times and competing risks, rev 2

## Rev 2: remediation of the plan review (`plan-a-review.md`, amend then implement)

Every finding is accepted. Where this section and the rev 1 text below differ, this section wins.

1. (B1) No reading says the offer leaves death unchanged. The page says the data cannot tell
   whether it changes death by month 3: the interval runs from a fall of about 7 to a rise of about
   6 per 100, and the true change is a fall of 5.9. The callback asserts the interval holds both 0
   and the truth.
2. (B2) The refutation reading rests on a committed probe of this law
   (`reviews/notebook-review/probes/exact-event-times/`, 100 draws, seeds 100 to 199): the mean
   standard error of the month-3 readmission difference against the spread of the estimates. It
   says the subset test's calibration study saw 8 to 9.5% failures of correct fits on another law;
   that this failure says the refits varied less than the standard error predicts (rho below 1),
   which points to an interval wider than needed, not narrower; and that the probe finds the
   standard error close to the spread here. It never calls this failure a false alarm, and
   `check_refits` asserts rho < 1 and the probe numbers, not coverage.
3. (M1) `identify` adds positivity of staying in follow-up through month 3 (the data can check:
   the follow-up panel of the overlap figure), and says the competing-event risk needs no
   assumption about how readmission and death depend on each other.
4. (M2) The any-event lesson is dropped (not in the scope list). The weights lesson is dropped
   too: `plots` shows those figures on this law, and the page links it.
5. (M3) Deaths-as-dropouts prints and reads the two arms' risks, at four decimals, beside both
   truths; any miss is stated, and the probe gives the one-event fit's coverage of its own
   estimand. The dropout-model parenthesis is replaced by the reason the fit holds (its
   readmission model is right, and the method needs only one of the two models right). One
   sentence states that the death-free truth assumes each patient keeps the same readmission
   hazard when death is removed, which no data can check.
6. (M4) The page joins the care-transition program: navigation offered at discharge, first
   unplanned readmission or death before readmission, in months, target times 1.5 and 3 months
   (day 45 and day 90), restricted cut-off 3 months. Module `cleverly.datasets.exact_times`:
   `make_exact_readmission`, `exact_readmission_truth`, `exact_readmission_protocol` (built by
   `replace(longitudinal_navigation_protocol(), ...)`; the callback asserts `changed_fields`),
   `EXACT_ARMS`, `EXACT_CAUSES`. The frame is unchanged, so `plots` keeps its own years and
   relapse labels and calls the generator.
7. (M5) Unconditional doc edits: a `docs/README.md` row "continuous-time survival → plots,
   exact-event-times"; a link from `continuous-time-survival.md` to the tutorial and back; the
   notebook in the continuous-time `docs_map` area's `see=`; a new dataset area
   ("exact-time readmission data") with `see=` the notebook; a link in
   `survival-competing-events.md` and in `survival-exact-times.md`.
8. Minors: E-value for seed 2026 is point 2.69, limit 2.01, read with the follow-up condition and
   the descriptive limit; "every interval covers" is withdrawn (the offered RMST level misses; the
   page prints only the RMST difference); the association reading quotes printed numbers with no
   multiplier and names the censoring share of the gap; the planted-confounder sentence becomes the
   rule's one-sentence form with a link; Monte Carlo truths draw from the copied inline construction
   (already so); the `plots` reading names the generator; Refutation opens Go deeper if the word
   measure fails; the callback pins the band label; the new sensitivity-table row says
   `simulated_confounding()` runs and why the checks rule excludes it here.
9. Nits: names as in item 6; the roadmap hook says the future lesson still reads `experimental`
   unless X6 changes the label; the default offer model is a main-terms logistic and three lasso
   logistics chosen by cross-validation; the generator's docstring says requiring a cut-off to be
   a target time is its own choice.


Part (a) of X122 (EC-10 in `rows/X122/reviews/ex-coverage.md`, with EC-03's matrix row).
Base: cleverly-tmle main `454e38a`. One PR: a new tutorial notebook, its callback, a new
simulated-data module in `cleverly.datasets` with its tests, `plots.ipynb` switched to that module,
and the doc tables that list tutorials. No study: every number the page relies on is either a
known truth of the simulated law or covered by a registered study it links.

The scope put this part after X6 part (d). Part (d) merged (#730): the full-refit bootstrap ships
and every bootstrap kind reads `experimental` (`cleverly.survival.result.continuous_bootstrap_support`,
`src/cleverly/survival/result.py:562`); its two studies are declared and wait on a local run of
about 1,060 CPU-hours. Even when they run, they "measure both and set neither label"
(docstring at `result.py:570`). So the label the page would read is final for now, and the
coordinator asked to start with a hook for the study numbers (section 5).

## 0. What the code does (probes at `454e38a`, scripts in `/tmp/claude-0/x122a/`)

- The law is the one `plots.ipynb` builds inline (cell `exact-curve`) and
  `docs/user-guide/survival-exact-times.md` repeats: `risk_score ~ N(0, 1)`,
  `offered ~ Bern(expit(risk_score))`, constant cause hazards
  `h_relapse = exp(-1.5 + 0.5 x - a)`, `h_death = exp(-2 - 0.5 x - 0.5 a)`, independent
  exponential dropout at rate 0.15. Truths by one-dimensional quadrature over `x`:
  `F_j(t | a, x) = h_j / h (1 - e^{-h t})`, `RMTL_j(tau | a, x) = h_j / h (tau - (1 - e^{-h tau}) / h)`,
  `RMST = tau - sum_j RMTL_j`. Under the offer the two causes' marginal risks are equal by
  symmetry (`h1 = e^{-2.5 + 0.5x}`, `h2 = e^{-2.5 - 0.5x}`, `x` symmetric), a coincidence of the
  law the page does not need to mention.
- Observed event-time quantiles of any cause (400,000 draws): 25% 0.64, 40% 1.15, 50% 1.57,
  67% 2.55, 75% 3.21, 85% 4.48. So target times (1.5, 3.0) both sit in the supported share window
  (40% to 85%), and a restricted cut-off at 3.0 sits in the 67% to 85% window of `rmst`/`rmtl`.
- Page draw, declared now and not searched: `n = 1,000`, data seed 2026, `random_state=0`
  (n = 1,000 keeps the refutation inside the 5-minute refit budget: 146 s for the default 60
  refits; a study fit at 2,000 would take about 5 minutes). Event shares by 1.5 and 3: 0.495,
  0.737. The study route (`CausalStudy(..., design=TimeToEvent(grid="continuous", causes=...))`
  with `RegimeContrast(horizons=(1.5, 3.0), restricted_horizons=(3.0,))`) fits in 3 s; every one
  of its 25 estimates reads `supported`.
- On that draw (truths in brackets): relapse difference at 3 is -0.160, CI -0.225 to -0.094
  [-0.2125]; at 1.5, -0.169 [-0.1569]; death difference at 3 -0.005, CI -0.070 to 0.060
  [-0.0586]; risk ratio of relapse at 3 0.606 (0.491 to 0.748) [0.500]; RMST difference at 3
  0.407 (0.249 to 0.565) [0.556]; RMTL relapse difference -0.393 (-0.521 to -0.264) [-0.421].
  Every interval covers its truth.
- The simple comparison (share with a recorded relapse by year 3, offered minus not) is -0.039
  against the true -0.2125: offered patients average risk score +0.46, the others -0.43, and the
  risk score raises relapse and lowers death. For death the simple share difference is -0.108
  against -0.0586.
- `result.assess()`: `score_equations` passed, `support` and `nuisance_models` completed; the
  omitted-variable bound, robustness value, marginal bounds and missingness tilt are
  `unavailable` (no derivation for a continuous-time functional, reasons printed); refutation,
  the truncation curve, `simulated_confounding` and `evalue` are `deferred` until called.
- `sensitivity.evalue(("cif_regimen[offered, relapse @ t=3]", "cif_regimen[not offered, relapse @ t=3]"))`:
  point 3.78, limit 2.94 (0.05 s).
- `diagnostics.refute(estimand="ate_regimen[offered vs not offered, relapse @ t=3]")`, default
  tests and `R = 20`: 146 s. Placebo passed (mean -0.0028), noise column described (no verdict),
  random subsamples FAILED (spread ratio 0.578, p = 0.0061). The refuter calibration study
  (`docs/technical-reference/method-evidence/refuter-calibration-continuous-survival.md`) covers
  this fit (two causes, n >= 1,000, defaults, R = 20, share 0.737 inside 0.43 to 0.79) and says
  the subset test fails about one fit in eleven with nothing wrong. On this draw the estimate
  covers its truth, so the failure is the known false-failure rate, which the page must say (the
  failure-mode rule: a statistical result that runs and prints numbers is kept and read). No seed
  change.
- `sensitivity.simulated_confounding` on that estimate (3 by 3 grid, treatment strengths at most
  0.5): 8 refits, about 25 s, but the induced treatment association stays at -0.04 to 0.01, so by
  the checks rule (`example-notebooks.md`, "Which checks a page runs") it measures mislabelled
  treatment rather than confounding and does not qualify: the E-value reads the page's own fit.
- Deaths recoded as dropouts and fitted with one cause: risks of relapse at 3 of 0.467 (not
  offered) and 0.291 (offered), against the truths of the death-free world 0.4991 and 0.2357 and
  the competing-risk truths 0.4251 and 0.2126. The one-cause risk ratio reads `experimental`
  (no restricted horizon), the risks and difference `supported`.
- `ContinuousSurvivalTMLE(cross_fit=False, n_bootstrap=20)` takes 15 s at n = 1,000 (0.7 s per
  refit), so the 500 refits the bootstrap study uses would take about 6 minutes in an ordinary
  cell, over the 60-second limit of `example-notebooks.md` ("Rules for code cells").

## 1. Scope

Ships:

1. `docs/examples/exact-event-times.ipynb`, title "Relapse or death after discharge, with exact
   event times: continuous-time survival TMLE". A relapse-prevention program is offered at
   discharge to some patients, more often to those with a higher relapse-risk score; follow-up
   records the exact time of relapse, of death before relapse, or of leaving follow-up, in years.
2. `tests/unit/tutorial_semantics/exact_event_times.py`, the callback, with
   `REFIT_CELLS = ("refutation",)`.
3. `src/cleverly/datasets/relapse.py` (new):
   - `make_relapse_times(n=1000, *, seed=None, horizons=(1.5, 3.0), restricted_horizons=(3.0,), backend=None)`
     returning `(frame, truth)`. Columns `time`, `event` (0 left follow-up, 1 relapse, 2 death),
     `offered`, `risk_score`. Same draw order and stream as the `plots.ipynb` cell, so
     `make_relapse_times(1000, seed=3)` equals that cell's frame bit for bit.
   - `relapse_times_truth(horizons, *, restricted_horizons=(), death_prevented=False)`: a dict
     keyed by the engine's names (`cif_regimen[offered, relapse @ t=3]`, `ate_regimen[...]`,
     `rr_regimen[...]`, `rmtl_regimen[...]`, `rmst_regimen[...]`), and with
     `death_prevented=True` the one-cause names (`risk_regimen[offered @ t=3]`, ...) of the
     world in which no patient dies, `1 - E exp(-h_relapse t)`.
   - `relapse_program_protocol()`: the `StudyProtocol` (population, time zero at discharge,
     strategies "offer to everyone" / "offer to no one", outcome "relapse, and death before any
     relapse", horizon "1.5 and 3 years after discharge", intercurrent events: death is a
     competing event, leaving follow-up is censoring (hypothetical), analyze the offer as made;
     assumption rationale: the risk score holds every common cause of the offer, the events and
     leaving follow-up).
   - `ARMS = {"offered": 1, "not offered": 0}`, `CAUSES = {1: "relapse", 2: "death"}`.
   - Exported from `cleverly.datasets`, listed in `docs/api/datasets.md` and
     `docs/api/object-index.rst`, mapped in `tests/docs_map.py` (the survival area, `see=` the new
     notebook). Numpydoc with Examples on each public function.
4. `tests/unit/test_datasets_relapse.py`: the frame equals the inline `plots` construction for two
   seeds (the construction copied into the test as the reference); every truth against a
   Monte Carlo draw of 2,000,000 potential event times per arm within 4 standard errors, and
   against a closed form in a degenerate witness (risk score held at 0, where quadrature must
   equal the closed form to 1e-10); `rr`, `rmst` and `rmtl` truths equal their definitions from
   the risks; a mutation witness: swapping the two cause hazards changes the relapse truth by more
   than 0.05 (the symmetry under the offer would hide a swap there, so the witness reads the
   not-offered arm); argument refusals (non-positive or unsorted horizons, a restricted cut-off
   not in `horizons`).
5. `plots.ipynb` cell `exact-curve` calls `make_relapse_times(n=1_000, seed=3, horizons=(1.0, 2.0),
   restricted_horizons=(2.0,))` and drops the truth; re-executed, every stored output must be
   unchanged (the fast tier's output comparison checks it). Only that cell's data lines change.
6. Doc tables and links:
   - `docs/examples/topics/time-to-event.md`: a situation-table row and the hidden toctree entry;
     `docs/examples/index.md`: the topic list and the methods table row
     ("TMLE for exact event times with competing events: each event's risk by chosen times, their
     difference and ratio, and the restricted mean time without either event" →
     [continuous-time survival](../technical-reference/continuous-time-survival.md)).
   - `docs/development/example-notebooks.md`: "Worked examples by method family", the
     continuous-time row gains `exact-event-times` (risks of two events, differences, the risk
     ratio, restricted means, the band, refutation, the E-value, a one-event fit with deaths as
     dropouts); the sensitivity table gains a row "continuous-time survival
     (`grid="continuous"`, `ContinuousSurvivalTMLE`)": `evalue((numerator, denominator))` on the
     risk ratio of one event at one time; `simulated_confounding()` only under the checks rule;
     the bound, marginal bounds and tilt refuse (one sentence).
   - `docs/user-guide/survival-exact-times.md`: one sentence linking the tutorial at the top.
   - `docs/technical-reference/continuous-time-survival.md`: if `tests.docs_impact` lists it, a
     link from "Evidence" or the first paragraph.
   - `docs/roadmap.md`: X122 (a) "Delivered: [exact event times](examples/exact-event-times.ipynb)";
     X6 (d) gains the hook sentence of section 5.
   - `docs/README.md` if it lists tutorials by family (check).
7. `tests/prose-report.md` refreshed.

Out of scope: any change to the engine, its labels or refusals; the user-guide example's own
inline generator (it uses other column names and seed 0, and its prose quotes its numbers; moving
it is a rewrite of a page no finding names); X116 W1; TRACKER.md (another thread owns it).

## 2. The page outline (main path under the reader budget, about 2,000 words)

| landmark (heading in the page's words) | cell ids | content |
| --- | --- | --- |
| At a glance | `title` | the question; the answer: offering the program to everyone rather than no one changes the risk of relapse by year 3 by -16.0 per 100 (CI -22.5 to -9.4) and leaves death by year 3 about unchanged (-0.5, CI -7.0 to 6.0), with a gain of 0.41 years without either event over the first 3 (0.25 to 0.57); the caveat: causal only if the risk score holds every common cause of the offer, the events and leaving follow-up, which the data cannot check; the true values, each inside its interval |
| The question | `plan` | the decision at discharge; time zero; the two competing events (a patient who dies can no longer relapse); dropout as censoring; the quantities: each event's risk by year 1.5 and 3 under "offer to everyone" and "offer to no one", had nobody left follow-up, and the restricted mean time without either event over the first 3 years. A `text` graph: risk_score → offered; risk_score → relapse, death; offered → relapse, death; leaving follow-up with no arrow from either event cause; "assumed absent: an unrecorded cause of the offer and an event, or of leaving follow-up and an event". Prose: what exact times change (no check-time grid: the fit uses each event's own time) |
| The data | `setup`, `data` | imports and version; `frame, truth = make_relapse_times(n=1_000, seed=2026)`; `list(frame.columns)`, head, event counts; the truth table (arm, event, time, true risk) built from the dict |
| Why a simple comparison misleads | `association` | mean risk score by offer; share with a recorded relapse (and death) by each time, offered minus not, beside the truth. Reading: the program went to higher-risk patients, so the simple relapse difference (-0.039 at year 3) is a fifth of the true -0.2125, and the death difference is pulled the other way; the simple shares also count a patient who left follow-up as event-free |
| Set up the analysis | `protocol`, `identify` | `relapse_program_protocol()` and `summary_lines()`; `TimeToEvent(time=, event=, treatment="offered", baseline=("risk_score",), grid="continuous", causes={1: "relapse", 2: "death"})` and `CausalStudy(frame, design=..., protocol=...)`. Conditions: no unrecorded common cause of the offer and the events (judgment); both offers possible for every risk score (the data can check: overlap in the assessment); leaving follow-up depends only on the offer and the risk score (judgment); one version of the offer and no interference (judgment) |
| Estimate each event's risk | `estimate` | `study.estimate(RegimeContrast(ARMS, reference="not offered", horizons=(1.5, 3.0), restricted_horizons=(3.0,)), random_state=0)`; a short list for each setting (horizons and why 1.5 and 3: enough events by then, which the labels read; `restricted_horizons=` declared up front because the fit targets each number it reports; the default models: three Cox regressions per event and for dropout, logistic for the offer, chosen by cross-validation, ten folds); print the risks and differences with interval, label and the true value (`curve()` frame joined to the truth); `plotting.curve(result, time_label="Years since discharge")` with the band brackets. Reading: the four numbers that matter, the labels, and one sentence that the band reads experimental |
| Years without relapse or death | `restricted` | `result.rmst("offered", 3.0, versus="not offered")`, `result.rmtl("offered", 3.0, "relapse", versus="not offered")`, `result.ratio(...)` for relapse at 3, each with the truth. Reading: average time gained without either event over the first 3 years, the time lost to relapse saved, the ratio and why the difference and ratio tell the same story on different scales |
| Check the fit | `assessment` | `result.assess()` rows that ran (equations solved, support, models), the overlap figure with censoring and its printed quantiles (as `plots` prints them), and the models chosen. One sentence: the omitted-variable bound, marginal bounds and missingness tilt have no derivation for this fit |
| Refutation | `refutation` | `result.diagnostics.refute(estimand="ate_regimen[offered vs not offered, relapse @ t=3]")` at the default 20 refits per test. Each test introduced by what it changes and what it should give; reading: the placebo passes; the noise column has no verdict; random subsamples fails on this draw, which the calibration study says happens to about one correct fit in eleven, and the estimate covers the truth here, so the page reads it as that false-failure rate while saying what a real failure would mean (a standard error too large or too small) |
| What if a confounder is missing? | `sensitivity` | `result.sensitivity.evalue((offered risk, not-offered risk))` on relapse at year 3: point 3.78, limit 2.94, read in plain words; one sentence that the stress test with a planted confounder runs on this fit but its flipped treatments barely correlate with the planted factor here, so it would measure mislabelled offers, not confounding |
| What we can and can't conclude | `interpret` | the answer for the program; the conditions; one simulated draw; the fit's scope (a two-level treatment given once at the start, two or three kinds of event at 1,000 or more people for `supported`; clusters, weights and treatments that change over time are fitted elsewhere or refused, linked to "What is refused") |
| How we know the method works | `method-evidence` | table: risks and differences → `continuous-time-survival` (another law); restricted means and the risk ratio → `continuous-survival-functionals` (another law); refutation verdicts → `refuter-calibration-continuous-survival` (another law). Gap sentences: the band reads `experimental` (no study measures it yet); the bootstrap interval (`n_bootstrap=`) reads `experimental` and its studies have not run, linking [the full-refit bootstrap](../technical-reference/continuous-time-survival.md#the-full-refit-bootstrap). Link the technical entry's Evidence section |
| Go deeper | | |
| ↳ Counting deaths as dropouts | `deaths-as-dropouts` | deaths recoded as 0 and a one-event fit; its risks of relapse beside the competing-risk risks and both truths. Reading: it estimates relapse in a world where nobody dies, a different and larger quantity (0.4991 against 0.4251 for not offered), which no program can bring about, and it needs death to be unrelated to relapse given the risk score (here the two causes share the risk score in opposite directions, and the method's dropout model must absorb that). The competing-risk risk is the one the program can change |
| ↳ Any event, and staying free of both | `any-event` | `result.contrast(lambda r: r[0] + r[1], [...], name=...)` for each arm at 3, with the truth; why `curve(scale="survival")` would be wrong with two events (one sentence) |
| ↳ The weights behind each estimate | `weights` | `plotting.weights(result)` with the printed medians and maxima, and `plotting.learners(result)` with the chosen models, as in `plots` |
| Where to go next | `where-next` | discharge-to-readmission (the grid version), separable-effects (two competing events, two parts of a treatment), the user guide page, the technical entry |

Decision on the failure-mode landmark: the association landmark carries the page's mistake for the
topic row ("the program went to higher-risk patients, so the raw relapse difference is a fifth of
the true one"). The deaths-as-dropouts comparison is a lesson on estimands under Go deeper.

## 3. Checks (callback)

- `frame` equals a fresh `make_relapse_times(1_000, seed=2026)`; `truth` equals
  `relapse_times_truth((1.5, 3.0), restricted_horizons=(3.0,))`.
- `covers` for every printed risk, difference, the risk ratio, `rmst` and `rmtl` difference;
  every main-fit label `supported`; the band's label `experimental`.
- The association print: simple relapse difference at 3 is above (closer to zero than) the truth by
  at least half the truth; the death simple difference is below its truth.
- `assess()` rows: `score_equations` passed; the four sensitivity rows the reading names read
  `unavailable`.
- `check_refits`: the placebo row passed, the noise row has no verdict, the subset row failed, and
  the estimate covers its truth (the claim the reading's "false-failure" sentence rests on).
- E-value point and limit as printed; the one-event fit's risks of relapse exceed the two-cause
  risks in both arms, and each one-event interval read as narrated (`covers` asserted where the
  reading says it covers, the miss stated where it misses: the offered-arm risk at 3, 0.291 with
  lower limit 0.236 against 0.2357, must be read from the stored output before the reading is
  written).
- The bootstrap hook: `continuous_bootstrap_support(kind="bootstrap", cross_fitted=c).label ==
  "experimental"` for both `c`, the claim the method-evidence cell makes.
- `assert_protocol_recorded(NOTEBOOK, "protocol", protocol, result)`.
- `REFIT_CELLS = ("refutation",)`.

## 4. Tests and checks before the PR

- `ruff format`/`ruff check` over the tree; `mypy src/cleverly/datasets`.
- `python scripts/execute_notebook.py docs/examples/exact-event-times.ipynb` and
  `docs/examples/plots.ipynb`, then `--check`.
- `pytest -q tests/unit/test_documentation_runtime.py -k "exact-event-times or plots"` (fast, and
  `-m slow` for the refit cell), `test_the_derived_refit_cells_are_the_reviewed_ones`,
  `tests/unit/test_documentation_links.py`, `tests/unit/test_examples_navigation.py`,
  `tests/unit/test_datasets_relapse.py`, `tests/unit/test_docs_map.py`, the module doctests,
  `tests/unit/test_documentation_api.py`, `tests/unit/test_roadmap*.py`.
- `python -m tests.prose`, judge, `--update`; the reader review (new data-scientist page:
  `scripts/render_for_reader_review.py`, answer key, accuracy review, persona rounds); `nox -s docs`;
  `python -m tests.docs_impact --worktree --body-file <body>`.

## 5. The hook for the X6 bootstrap numbers

- The page names the bootstrap once, in the method-evidence gap sentence, with its label and the
  link to the technical entry's bootstrap section; the callback pins the label (section 3).
- `docs/roadmap.md` X6 (d) gains one sentence: "When either bootstrap study registers, the
  [exact event times](examples/exact-event-times.ipynb) tutorial adds a Go deeper lesson that
  fits `n_bootstrap=` in sample and reads its interval beside the Wald interval, citing the
  study." A bootstrap lesson now would either run 500 refits in an ordinary cell (about 6
  minutes, over the 60-second rule) or fewer refits than the study measures; neither is a fair
  reading, so the lesson waits for the numbers it would quote.
- `rows/X122/progress.md` and the X6 row's next step (through the TRACKER thread) name it.

## 6. Open questions for the review

1. Is n = 1,000 right, or should the page use 2,000 and move refutation's cost under the budget
   with fewer tests? The calibration study's verdicts need R = 20 and the three default tests.
2. Should `plots` keep its inline generator (the "own one notebook" rule) rather than call the new
   module? The scope says move it; the re-execution must leave every output unchanged.
3. Is the E-value alone enough for "What if a confounder is missing?", given the near-zero
   association of the planted-confounder surface on this law?
