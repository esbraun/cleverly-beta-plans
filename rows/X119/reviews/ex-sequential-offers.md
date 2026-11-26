# Docs review: `docs/examples/sequential-offers.ipynb` ("Weekly offer policies")

Reviewed at `esbraun/cleverly-tmle` `origin/main` d30703e (version 0.2.8). Review only: no docs or
code were edited and no PR was opened.

## Counts

| kind | count | ids |
| --- | --- | --- |
| STALE | 6 | SO-S1 to SO-S6 |
| MISSING-USE | 5 | SO-M1 to SO-M5 |
| MISSING-PAGE | 1 | SO-P1 |

## How this was checked

- I installed `cleverly` 0.2.8 from the checkout and ran the 11 non-refit code cells in one
  namespace (about 10 s in total). Every cell reproduces its stored output byte for byte except the
  `setup` cell, which prints the version (SO-S1). The `refute` cell was not executed.
- I checked the `refute` signature and its refusals with real calls that raise before any refit
  (negative control, future treatment, generated outcomes, plasmode). I also ran probe fits
  (n = 2,000 and 20,000, no repo files written) for each unused tool named below.
- I read the callback `tests/unit/tutorial_semantics/sequential_offers.py` end to end. It pins the
  data, graph, fits, blind fits, paired contrasts, diagnostics, refusals, benchmark and probe-log
  phrases, so the page is internally well gated. Findings below are what those gates cannot see.
- `scripts/execute_notebook.py --check` and the pytest tiers were not run. Where a finding depends
  on what `--check` would report, it says "inferred".

### Methods and tools the page uses

`make_sequential_offers`, `offers_protocol`, `OFFER_PLANS`, `LongPanel` with `treatment_probabilities`
and `censoring`, `CausalStudy`, `RegimeContrast`, `RegimeMean`, `DynamicRegimen` with `each_node`,
`TMLEMethod` (longitudinal TMLE) with `ModelSpec`, `CrossFitting(enabled=False)` and `Runtime`,
`GComputationMethod`, `result.contrast`, `result.assess()` (support, nuisance models, score
equations), `refute` (placebo, subset, random_common_cause, bootstrap_stability, `noise_nodes`),
a hand-built refit without `engaged`, the simultaneous bands, and a simulated pilot.

## STALE

### SO-S1. The page prints `cleverly 0.2.4`; the package is 0.2.8

- Kind: STALE. Size: S for this page, M if done for every example.
- Cell: `setup` (stored output `cleverly 0.2.4`); stamp `recorded.cleverly_version` 0.2.4, commit
  `d91a8c51`, `cleverly_worktree_clean: false`.
- Evidence: `src/cleverly/_version.py:5` is 0.2.8. My re-run of the other 10 cells matched, so
  only the version line and the stamp moved. `scripts/execute_notebook.py` masks only the wall
  clock, so `--check` would flag `setup` (inferred). The same holds across the examples: the
  stored version is 0.2.3 in 2, 0.2.4 in 14, and 0.2.6 in 6 notebooks.
- Fix: re-execute and re-stamp the page (a markdown-only edit does not need it, a stamp does). Since
  every page drifts at each release, one cross-example row should either re-stamp at release or stop
  printing the version.

### SO-S2. The evidence cell and the support reading say no study covers three offer levels

- Kind: STALE. Size: S.
- Cells: `method-evidence` ("No study covers three offer levels over three weeks"), and
  `ltmle-reading` ("the nearest one differs in the treatment (here three offer levels) and in the
  logged probabilities").
- Evidence: the registered study `docs/technical-reference/method-evidence/long-horizon-categorical-longitudinal-tmle.md`
  validates `LTMLE` with three-level nodes at three, four and five decisions, with treatment and
  censoring probabilities passed as columns and dynamic plans (`respond`, `switch`, `mix`). Its row
  `G46.tmle.categorical_k3` (`src/cleverly/_support_rows.py`, row `categorical_k3`) licenses point,
  Wald and BCa. The fit's own ledger names it: `result.assess().to_frame()` row `nuisance_models` says
  "Nearest row: G46.tmle.categorical_k3 ... differing on qualifiers (A1 and A2 and A3 and C1 and C2 and
  C3 and offer@1 ...)", and the full summary says the nearest kind differs "in which treatment and
  censoring mechanisms are declared known". `ordinary-categorical-longitudinal-tmle.md` also covers a
  history-dependent three-level plan at two nodes.
- What is true (my reading, partly a guess): the page declares the offer probabilities but fits the
  consent model, and uses rule regimens, while the nearest study declares both mechanisms. The
  closest evidence for a fitted consent model with declared treatment is the `known-node-mechanisms-ltmle`
  property cell `censoring_estimated`, on a binary two-node law.
- Fix: replace both sentences with the real gap (fitted consent model beside declared offer
  probabilities, and rule regimens), and link the three-level studies. The callback has no assertion
  on these sentences, so no test changes.

### SO-S3. The reading cites "note 3" for the weight floor; the stored output numbers it [4]

- Kind: STALE. Size: S.
- Cell: `ltmle-reading` ("note 3 says that floor moved 0.2% of the customers still on free
  shipping").
- Evidence: the stored `ltmle` output has `[3] The bands cover all 4 rows ...` and `[4] cleverly limited
  the estimated probability of following plan shipping ... for 0.2%`. The callback finds the note by
  its id (`summary.note("weights_capped")`), so the number is unchecked.
- Fix: say "the note about the probability limits" or correct the number.

### SO-S4. The 100-draw probe logs predate the current interval, and the page never reads note [2]

- Kind: STALE. Size: S (rerun about 15 minutes at 9 s a draw on one thread).
- Cells: dropdowns in `association-reading`, `ltmle-reading`, `failure-mode-reading`,
  `blind-outcome-reading`.
- Evidence: the first row of `reviews/notebook-review/probes/sequential-offers/sweep.csv` (seed
  1000, the page's draw) has estimates and standard errors equal to the page, but different interval
  ends: shipping lower 0.001104, win-back upper 0.11544. The page and callback have shipping lower
  0.0008 (`tests/unit/tutorial_semantics/sequential_offers.py`, `_check_fits`) and win-back upper
  0.1153. The stored `ltmle` output now prints note [2]: the interval of a difference of two
  proportions is built from the two proportions' log-odds intervals, so it need not be centred. So
  the log was produced under the earlier interval. The coverage counts the dropdowns quote (95, 95,
  92 and 94 of 100; 93 of 100 for the wrong-model fit; paired intervals excluding zero on 8 and 26
  of 100) come from it. They are probably close, but I did not rerun them.
  `_check_probe_logs` asserts only the seed-1000 estimate and standard error, so it cannot see this.
- Fix: rerun `sweep.py` at current main, refresh `summary.log` and the dropdown counts, and have
  `_check_probe_logs` also assert the seed-1000 interval ends. Add one plain sentence to
  `ltmle-reading` on why the interval is not centred, since the stored output prints it.

### SO-S5. The identify reading backticks a token that no output prints

- Kind: STALE (rule R15 in `docs/development/example-notebooks.md`). Size: S.
- Cell: `identify-reading` ("adjusting for them (`explicit-adjustment`)").
- Evidence: the stored `identify` output says `Answered by: adjusting for history`; the string
  `explicit-adjustment` is not in it.
- Fix: say "adjusting for history" in plain words, in backticks only if the output prints it.

### SO-S6. "If anything slightly wide" is not what the committed evidence shows

- Kind: STALE (claim against evidence). Size: S. This one is partly a judgment.
- Cell: `ltmle-heading` ("when it is right, the interval holds, if anything slightly wide").
- Evidence: `summary.log` gives mean SE over SD of 0.982, 0.972, 1.049 and 1.028 for the four
  contrasts, and win-back coverage 92 of 100. The wide-interval statement is the theory in
  `known-node-mechanisms-ltmle.md` (a wrong outcome model with a correct parametric consent model),
  not what this page's sweep measures. The same log shows the main fit's bias of -0.0065 (Monte Carlo
  SE 0.0019) for win-back and -0.0056 to -0.0059 for shipping and win-back then ship, which the page
  never mentions; it quotes only the blind fit's -0.0060.
- Fix: quote the measured ratios and the small negative bias, and keep "conservative" as the theory
  statement with its condition. Rerun after SO-S4 first, since the numbers may move.

## MISSING-USE

### SO-M1. Covariate balance over time is the natural check for this page and is not used

- Kind: MISSING-USE. Size: M.
- Evidence: `cleverly.sensitivity.covariate_balance(result)` runs on this fit and returns a
  `BalanceOverTime` (`src/cleverly/sensitivity/balance_time.py`, Jackson 2016). I ran it at n = 2,000:
  confounding (covariates up to each offer, across it), feedback (later engagement across an earlier
  offer, "weights do not remove it") and censoring (leaving against staying) tables, with before and
  after weighting columns. It also has `.plot()`. No example uses it over time (only `plots.ipynb`, for a
  point fit), though `docs/user-guide/results-assessment.md` teaches it.
- Why here: the page's central claim is that engagement is a confounder that earlier offers
  change ("Engagement is the trap", cells `plan` and `association`). The feedback table measures that
  directly, and the censoring table checks the consent weights the page leans on.
- Fix: add it under "Check the weights and the consent model", read in plain words with the printed
  standardized differences (a stored output must print each quoted number).

### SO-M2. No figure on the page, though four figures draw for this fit

- Kind: MISSING-USE. Size: M. It matches the standing "plots coverage" priority.
- Evidence: verified on this fit: `plotting.forest(result)`, `plotting.weights(result,
  regimens=[...])` (at most three regimens a panel; the default errors with five), `plotting.calibration(result)`
  (consent model), `covariate_balance(result).plot()` and `result.plot()` draw. `plotting.overlap`
  works with `regimen=` and `censoring=True`. `plotting.curve` refuses (one end-of-study outcome), so
  do not propose it. The page has zero image outputs.
- Fix: one figure for the contrasts (forest, with the paired comparison table beside it) and one for
  how weights grow by week, each beside the values the page already prints (rule: a figure needs a
  printed companion).

### SO-M3. The weight-floor note points to `truncation_curve`, and the page never runs it

- Kind: MISSING-USE. Size: S.
- Evidence: stored note [4] says `result.diagnostics.truncation_curve(bounds)` "refits under other
  limits". I ran `result.diagnostics.truncation_curve([0.005])` on the page's fit: all four estimates
  are unchanged (`delta_from_fitted` 0.0). Floors above the fitted 0.01 refuse ("the declared
  mechanism's cumulative probability ... leaves the truncation bounds g_bounds=[0.02, 1] first at node 3 on
  148 following row(s)").
- Why here: `ltmle-reading` and the cap dropdown say one shipping follower sits at a weight of 100,
  and rule "Which checks a page runs" has truncation under the full set. A single lower bound turns
  the sentence into a measured "the floor does not move the estimates".
- Fix: one call and two sentences, with the refusal for a higher floor stated once.

### SO-M4. The drop-one benchmark drops one covariate of two, and the skipped-tool dropdown lists only some reasons

- Kind: MISSING-USE. Size: S.
- Evidence: the sensitivity table in `docs/development/example-notebooks.md` (row "longitudinal TMLE")
  says to refit without one recorded covariate at a time and print each move in standard errors. Cell
  `sensitivity` drops `engaged` only. `tenure` is a recorded cause of consent loss in the page's own
  graph (`W → C_t`) and is not dropped. The dropdown after `sensitivity-reading` gives dropout and
  three offer levels as the reasons the replay refuses. The ledger row for `simulated_confounding`
  and roadmap F13 name more: the page has a time-varying covariate after the first offer, and its
  offer mechanism is declared at later nodes.
- Fix: add the `tenure` refit (fixed offers only, as now) and cite F13 for the replay. Checked and
  not a finding: the E-value, omitted-variable bound, `tipping_gamma` and marginal bounds refuse on
  this fit citing F16, as the page says.

### SO-M5. Four of six estimators that fit this question are never fitted

- Kind: MISSING-USE. Size: M. Design judgment: the rule against adding an estimator "only as a
  reference value" applies, so keep only what teaches a distinction.
- Evidence: the stored `identify` output lists six methods that fit (`tmle`, `sdr`, `ipsi`, `gcomp`,
  `ipw`, `parametric_gformula`). The page fits two. At n = 20,000 with the page's learners I ran:
  `SDRMethod` (intervals match `TMLEMethod` to three places; win-back 0.075, 0.035 to 0.115);
  `IPWMethod` with `ModelSpec(censoring_learner=GLM())` (intervals, win-back 0.080, 0.039 to 0.122);
  `GComputationMethod` with `GLM()` outcome learners (intervals, win-back 0.074, 0.034 to 0.114). With
  the sklearn learners the page uses, IPW and g-computation give points only (the page says so for
  g-computation). I did not run the parametric g-formula (it needs `covariate_learner=`).
- The page says IPW "this page does not fit", and `docs/development/example-notebooks.md` (family
  table) says no tutorial fits `IPWMethod` because its supported row needs a bounded outcome with
  dropout. This page has a binary outcome and consent dropout. Support on this fit would still read
  experimental.
- Fix: in "Go deeper", fit g-computation and IPW with `GLM()` so the three-estimator Details table
  has intervals, and update the family table in the same change. SDR is optional (the same table says
  no end-of-study SDR tutorial). Link `weekly-outcomes.ipynb` from "Where to go next" if SDR is
  added.

## MISSING-PAGE

### SO-P1. The evidence cell lacks the required own-simulations sentence and the refutation link

- Kind: MISSING-PAGE (required content in `docs/development/example-notebooks.md`, section "How we
  know the method works"). Size: S.
- Cell: `method-evidence`.
- Evidence: the section requires one sentence saying the page's own simulation (a script under
  `reviews/notebook-review/probes/`) checks a reading and is not a study that validates the method.
  The cell has none; `association-reading` says only "A simulation we ran for this page". It also
  lacks a row for the refutation checks (`refuter-calibration-longitudinal.md`, which the page's
  `refutation-reading` dropdown correctly describes as time-to-event only) and for the rule
  regimens.
- Fix: add the sentence, a line for the refutation evidence, and the three-level studies from SO-S2.

## Checked, no finding

- Every API call and import resolves at 0.2.8. All printed numbers outside the version line reproduce.
- Refusals the page states reproduce with real calls: negative control equal to an adjustment
  column; future-treatment on a node with more levels; generated-outcome and plasmode on a binomial
  outcome (plasmode also refuses a declared mechanism and a non-binary node,
  `src/cleverly/validation/refute.py` `_longitudinal_plasmode_target`); `evalue` and the other bounds
  citing F16; `simulated_confounding` citing F13; `BernoulliAdjustmentOutcome` has no
  longitudinal truth.
- Not applicable, so not a finding: `LearnedRegimen` (two binary nodes only,
  `docs/technical-reference/longitudinal-tmle.md`), `tipping_gamma` and `missingness` (no longitudinal
  adapter, F16), continuous-time and survival tools, collaborative and cross-fit variants at this
  size with logistic learners.
- Outline, `UNPRINTED_DECIMALS`, protocol helper use, seeds, `n_jobs=1`, own-data comments and
  the "one simulated draw" sentence meet `docs/development/example-notebooks.md`.
