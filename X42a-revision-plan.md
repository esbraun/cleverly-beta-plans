# X42a revision plan: `docs/examples/sequential-offers.ipynb` under the tutorial standard

Governing documents: `_x42/TUTORIAL-STANDARD.md` (governs), `docs/development/example-notebooks.md`
as revised in cleverly-tmle PR #319 (`git show pr319:docs/development/example-notebooks.md`; its
outline rows 1, 2, 9, 12-14 and its sections "The situation step" and "Comparisons"),
`CLAUDE.md` of cleverly-tmle. Base: cleverly-tmle `e61f196c`. Scope: the notebook, its callback
`tests/unit/tutorial_semantics/sequential_offers.py`, and its probes under
`reviews/notebook-review/probes/sequential-offers/`. Shared files are reported, not edited (section 7).

## 1. The lesson

When an earlier offer changes engagement, and engagement steers the next offer and consent loss,
the value of an offer *policy* is a sequential g-formula. LTMLE estimates it with the logged offer
probabilities declared as the known mechanism; those exact probabilities keep the estimate
consistent even when the outcome regressions are wrong (given a correct consent model); and two
policies are compared on the joint influence curve, never with two separate standard errors.

## 2. Correctness audit

Checked against `src/cleverly/datasets/offers.py`, the probe logs, the evidence pages, and a scratch
run of seed 1000. Unless listed here, every printed number and narrated decimal was verified.

| # | cell | claim | verdict | evidence |
| --- | --- | --- | --- | --- |
| C1 | `compare-reading` | "Each weight ... is a function of engagement and tenure, which every regression includes. So the regression fit nearly solves the equation that the targeting step solves" | **unsupported and inaccurate.** The clever covariate is the indicator of following the plan over one cumulative probability. It is not in the span of a main-terms model. The main-terms models also omit the fatigue term (A_t x L_t) and the L_4 x tenure term of the law. No test or probe measures the claimed near-solution | `offers.py:192-205` (fatigue, interaction); no artifact |
| C2 | `compare-reading` | "The estimates can differ where the models fail", citing `misspecification_control` on law X | **citation does not support the sentence.** The control makes every GLM wrong (regressions *and* mechanisms) for g-computation and IPW only. It contains no LTMLE and no between-estimator difference. It supports only "a baseline interval fails when its GLMs are wrong" | `method-evidence/sequential-baselines.md:231-233, 266-279` |
| C3 | `ltmle` | `CrossFitting(n_folds=2)` with main-terms parametric learners | **unjustified choice that removes evidence coverage.** The trust cell admits no registered cell uses 2 folds. The evidence page says cross-fitting on declared factors has fast-tier evidence only. Parametric GLMs need no cross-fitting | `method-evidence/known-node-mechanisms-ltmle.md:126`; trust cell |
| C4 | `compare-reading` | SDR is consistent under "the same condition" as LTMLE | imprecise: SDR is sequentially doubly robust, a weaker condition | `technical-reference/longitudinal-tmle.md:1210-1216` |
| C5 | `association-reading` | "the sizes of the misses are not general" | true but omits the mechanism. The crude contrast has a systematic bias for the rules. The followers of `none` over-represent engaged customers (logged P(none) 0.40 engaged vs 0.30 not), who order more, so every crude contrast against `none` is pulled down unless the plan over-selects engaged customers too (shipping, 0.35 vs 0.25) | scratch probe, 40 draws n = 20,000: crude win_back mean 0.046 vs truth 0.072; win_back_ship 0.068 vs 0.099; shipping 0.057 vs 0.059; discount -0.080 vs -0.068 |
| C6 | `title` | "estimates the full-price order rate of five offer policies" | imprecise: the main fit reports four contrasts. Only the win-back level is fitted (Step 12) | `ltmle` output |
| C7 | `truncation-heading` | "The curve replays bounds that the fit would refuse on a declared design mechanism" | outdated: the reference now says the curve refuses such pairs and never truncates a declared product | `longitudinal-tmle.md:915-920`. Moot after the cut in section 5 |
| C8 | (law comment, shared) | `offers.py:52-54`: the cumulative product is "at least 0.0156, above ... 0.01" | ignores consent; the treatment-and-censoring product can fall below 0.01 (the shipping row reaches the cap). Notebook text is correct. Report only | `ltmle` support line `max weight 100.0` |

Verified (no action): truths 0.5275/0.4596/0.5865/0.5997/0.6268 and contrasts; logged probabilities;
2686 withdrawals; 17314 kept; follower counts; protocol fingerprint `94024dfd011817af`; the
pseudo-outcome clip (`longitudinal/sequential.py:1807-1817`); every probe number in the trust cell
(`summary.log`, `bias_check_summary.log`, `logged_branch_check.log`); every registered cell value
(`known-node-mechanisms-ltmle.md:30,65`; `sequential-baselines.md:37,47,231`).

## 3. Essential material (keep)

- The situation, the question, the hypothetical consent strategy, and the protocol with its
  fingerprint (`offers_protocol()`), including the two-consents distinction.
- The data step with seed rule (1000, first of the swept range, fixed before running).
- The three empirical relations L_t -> A_t, A_{t-1} -> L_t, L_t -> C_t and the crude follower table.
- `LongPanel` with `treatment_probabilities=`, plans as tuples and `DynamicRegimen(rule_kind="known")`,
  the printed `history_names`, and `identify().summary()`.
- The LTMLE fit with explicit learners, its comparison with truth, the support report.
- The paired policy comparison with `result.contrast` (the index row's failure mode).
- The synthetic deployment check and the engagement-drop benchmark (the guide's longitudinal row).
- The trust layer table and the statement that no registered study covers this law.

## 4. Problems against the standard and `example-notebooks.md`

| cell(s) | problem | standard clause |
| --- | --- | --- |
| `title` | no situation DAG (PR #319 row 1 and "The situation step"). Time-varying confounding affected by treatment, consent selection, the direct fatigue path, and the unrecorded L_4 are argued in prose only | 1 Situation |
| `title` | "fits the same data with three other estimators and compares them" and a "What you will learn" table that lists features (steps 2-13) | objective: not a feature tour |
| `plan` | no estimand formula; no statement of why a simpler estimand fails; assumptions appear only at Step 5 | 2 Problem |
| `plan`, `ltmle-heading` | method features are not tied to problem features; 2 folds unjustified (C3) | 3 Method |
| `sdr`, `gcomp`, `ipw`, `compare` (Steps 7-8) | four fits whose answers agree on this law, so no comparison teaches a mechanism; the stated mechanism is wrong (C1); the citation misfits (C2) | 4 Comparisons |
| `association-reading` | crude miss given without its mechanism (C5) | 4 named mechanism |
| `truncation*` (Step 11) | a secondary analysis the question does not need (logs unavailable). It teaches a diagnostic for a fit the reader does not run | scope control |
| readings of Steps 8-13 | repeated-draw numbers scattered through implementation readings | 5 implementation separate from validation |
| `trust` | three probes, two bias tables, the logged-branch check: long. The logged-branch check validates the generator, which `tests/unit/test_datasets_offers.py` already does | scope control |
| none | no `interpret` cell that returns to the question (PR #319 row 13) | 6 Interpretation |
| `ltmle-reading`, `compare-reading` | exhaustive output narration (all bands, all summary lines) | scope control |
| `failure-mode-heading` | names the failure but not the estimand of each computation before the output (PR #319 row 9) | 4 Comparisons |

## 5. Revision plan, cell by cell

Rules for all prose: STE guideline per `CLAUDE.md`; "on this draw" for any single-draw relation;
each repeated-draw number names its probe and enters `UNPRINTED_DECIMALS`. Readings start with
`**What this output tells you.**`. Quote only printed decimals.

Configuration change for every LTMLE fit: `cross_fitting=CrossFitting(enabled=False)`. Reason
(write it in `ltmle-heading`): the nuisances are main-terms parametric models, and the registered
known-mechanism cells run in sample (`known-node-mechanisms-ltmle.md:126`). The scratch run of seed
1000 in sample gives win-back 0.0754 (SE 0.0204), all four intervals covering; the summary prints
`cross-fitting: none -- nuisances fitted in sample`.

| # | cell id | type | content | prints |
| --- | --- | --- | --- | --- |
| 1 | `title` | md | Title unchanged. Situation (retailer, three weekly sends, three levels, engagement scored before each send, CRM randomizes with logged probabilities that read engagement, tracking-consent withdrawal; observed vs counterfactual: the panel records one offer path per customer, the week-4 order under each plan with tracking continued is counterfactual). **The causal graph, section 5.1** (text fence + arrow table + reading). Learning table optional; if kept, 4 rows of decisions, not features: (a) state a policy estimand when engagement feeds back; (b) read from a DAG why one regression fails and the sequential g-formula is needed; (c) what declared offer probabilities buy in LTMLE; (d) compare two policies on the joint influence curve and say what the evidence does not establish. Link `index.md#the-retailer-program` | none |
| 2 | `plan` | md | "The question, the estimand, and the method", all before any code. (i) Question, target population (active subscribers, closure-free window), intervention (each plan). Estimand: $\psi_d = E[Y^{d,\bar c=1}]$, the week-4 full-price share if every customer received the offers of plan d in weeks 1-3 and kept tracking; contrasts $\psi_d-\psi_{none}$ and pairwise differences. (ii) Why simpler estimands fail, two sentences: a one-week offer effect or an "ever discounted" comparison does not fix the later offers, so it defines no plan; the discount effect depends on engagement (fatigue), so the rules differ from static plans. (iii) Assumptions table: assumption / here / checkable from data or scientific judgment: offer exchangeability = design (logged randomization); consent exchangeability given history = judgment, probed by the Step 11 benchmark; positivity = design for offers (min 0.25), empirical for consent (Step 9); consistency = judgment (declared code templates, one-week expiry); no interference = judgment (one account per customer). (iv) Method table, problem feature -> method feature: engagement affected by offers and confounding later offers -> sequential regression; logged probabilities -> `treatment_probabilities=` (no offer model; exact weights in targeting); consent loss driven by engagement -> censoring model on the history; main-terms parametric nuisances -> no cross-fitting; policy-vs-policy question -> joint influence curve. (v) One table: g-computation reads outcome regressions only (consistent when each is correct); IPW reads mechanisms only (consistent when the consent model is correct); LTMLE reads both (consistent when either all outcome regressions, or the consent model, are correct, because the offers are exact); cite `longitudinal-tmle.md#known-node-mechanisms` and `sequential-baselines.md`. (vi) Terms table: keep node, history, plan, win-back, declared offer mechanism, nuisance, targeting, influence curve, sequential positivity | none |
| 3 | `setup-heading`, `setup`, `setup-reading` | md/code/md | As now, add `from sklearn.dummy import DummyClassifier, DummyRegressor`. No plotting import | version |
| 4 | `data-heading`, `data`, `data-reading` | md/code/md | Unchanged code. Reading trimmed: shape, column-role table, logged probabilities, withdrawals, truths. Remove "Win-back beats both static policies" style restatement beyond one sentence on the ordering | as now |
| 6 | `association-heading`, `association`, `association-reading` | md/code/md | Step 3. Code unchanged; each print label names its graph arrow from the `title` cell (`L_t -> A_t` etc.). Reading: three arrows confirmed in the data; crude table; **mechanism** of C5 in two sentences; the 100-draw mean crude bias for win-back from the updated probe (5.3) | as now |
| 7 | `protocol-*` | md/code/md | Step 4. Unchanged code; reading trimmed to the field table and the two-consents paragraph | protocol |
| 8 | `identify-*` | md/code/md | Step 5. Code unchanged. Reading: history at offer@t contains engaged@t (the DAG confounder) and no L_4; the printed assumptions match the plan-cell table (no second copy of that table) | as now |
| 9 | `ltmle-*` | md/code/md | Step 6. `CrossFitting(enabled=False)`. Settings table gains rows: no `treatment_learner` (declared); `g_bounds` default `(0.01, 1)` bounds the cumulative offer-and-consent probability; the support step reads its effect. Reading: win-back estimate, SE, CI, covers truth on this draw; one sentence each for the other three; one sentence on the simultaneous bands (they answer "which policies beat none" jointly). Drop the summary-line table | summary + `against_truth` |
| 10 | `blind-outcome-heading`, `blind-outcome`, `blind-outcome-reading` | md/code/md | **Step 7: what the logged probabilities buy.** A comparison under PR #319 "Comparisons"; see 5.2 | comparison table |
| 11 | `failure-mode-*` | md/code/md | Step 8, paired vs unpaired. Code unchanged. The heading, before the code, names the estimand of both computations (the same difference of two policy contrasts, e.g. $\psi_{win\_back}-\psi_{discount}$; only the standard error differs) and the mechanism: the contrasts share the `none` arm and every customer, so they correlate positively; the unpaired formula adds an independence assumption that is false here. Remove "would wait for more customers than it needs". Probe numbers move to `trust` | as now |
| 12 | `validation-heading` | md | "## Validation: what each check can and cannot show". Two sentences: Steps 9-11 check the fit; none checks an identification assumption | none |
| 13 | `assessment-*` | md/code/md | Step 9. Code unchanged. Reading: support table (static plans thin, rules thicker because win-back sends the likelier logged offer in each engagement group); the one weight at the cap (shipping, week 3); the consent model metrics are now in sample, so say an in-sample slope does not show the model is correct. Drop the "54 of 100" sentence here | as now (numbers re-read) |
| 14 | `deployment-*` | md/code/md | Step 10. Unchanged code; reading keeps the design condition (consented, loss-free pilot) and the "small difference proves no assumption" sentence | as now |
| 15 | `sensitivity-*` | md/code/md | Step 11. Unchanged code. Heading names the assumption at risk (consent exchangeability, the dashed U of the DAG). Say that dropping `engaged` hides a real cause of consent loss, so the move shows how much one recorded cause matters; a benchmark, not a bound. Delete "the conclusion about static plans stays unchanged" | as now |
| 16 | `trust` | md | "How far to trust this". (a) Registered cells table, keep the four rows; the fold-layer column now matches ("in sample"); add that cell 2 (`..._censoring_estimated`, outcome regressions without L1) is the registered analogue of Step 7. (b) One probe table, all from the updated `summary.log`/`bias_check_summary.log`: LTMLE coverage of the four contrasts (100 draws), SE ratio range, 400-draw bias of the win-back contrast with MC SE, crude win-back bias, blind-outcome LTMLE coverage and g-computation bias, paired SE < unpaired on k of 100, paired exclusion counts, deployment abs(z) < 1.96 count, benchmark < 1 SE count. (c) The layer table (keep; remove the truncation row). Drop the logged-branch paragraph; cite `tests/unit/test_datasets_offers.py` for the truth | none |
| 17 | `interpret` | md | **New** (PR #319 row 13). "What the analysis answers". Return to the question: win-back raises the week-4 full-price share by the Step 6 estimate (CI) among active subscribers under the declared templates, had tracking continued. Supported on this draw: win-back beats a discount every week (paired CI excludes 0). Not resolved at this n: win-back vs shipping, win-back-then-ship vs win-back (paired CIs contain 0; probe exclusion counts). Unverified: consent exchangeability, consistency, no interference. Not supported: any applied or other-campaign claim (synthetic law; no applied data access); any statement that the method is unbiased in general | none |
| 18 | `where-next` | md | Keep links: `longitudinal-tmle.ipynb`, `../user-guide/longitudinal.md`, `../technical-reference/sequential-baselines.md`, `index.md#the-retailer-program`. Remove the restating first sentence | none |

The DAG lives in `title`, so no `dag` code cell exists. Delete cells: `sdr-heading`, `sdr`, `sdr-reading`, `gcomp`, `gcomp-reading`, `ipw`, `ipw-reading`,
`compare-heading`, `compare`, `compare-reading`, `truncation-heading`, `truncation`,
`truncation-reading`. Renumber step headings; no external page links to an anchor of this notebook
(`git grep "sequential-offers.ipynb#"` is empty).

### 5.1 The causal graph (in the `title` markdown cell)

PR #319 convention: a ```` ```text ```` fence, then a table with one row per arrow or absent arrow.
No code cell, no figure, no build dependency. One week is drawn and the text says it repeats for
t = 1, 2, 3 (the unrolled graph is too wide for a fence). Suggested fence (implementer may tune
spacing; keep every node and arrow):

```text
            W (tenure: shifts every L, C and Y; no arrow into A)
                               |
   week t:    L_t ----> A_t ----> L_{t+1} ...  L_4 (unrecorded) ----> Y
               |  \      |          ^                                ^
               |   \     +----> D --+-------------------------------->+
               |    +-----------> D        (D: discounts to engaged customers)
               +----> C_t   (C_t = 0 hides every later node)
               +---------------------------> L_{t+1}
   U (unrecorded) -- assumed absent --> C_t and Y
```

The implementer should redraw this fence cleanly (one node per label, arrows as `-->`), and check
that each arrow appears in the table below and nothing else is drawn.

| arrow or absent arrow | what it asserts | role | law source |
| --- | --- | --- | --- |
| W -> L_1..L_4, C_t, Y | tenure shifts engagement, consent, and the order | baseline confounder | `_LAW` tenure terms |
| L_t -> A_t | the logged probabilities read that week's engagement | confounder of A_t | `_LOGGED` |
| A_t -> L_{t+1} | a discount (less so, shipping) raises next engagement | the treatment changes a later confounder | `next_discount`, `next_shipping` |
| L_t -> L_{t+1} | engagement persists | path from a confounder to Y | `next_engaged` |
| L_t -> C_t | engaged customers keep tracking consent more often | censoring with a recorded cause | `consent_engaged` |
| L_t -> D, A_t -> D, D -> Y | a discount to an engaged customer lowers the order | direct offer path; L_t modifies the discount effect | `_fatigue_step`, `y_fatigue` |
| L_4 -> Y | week-4 engagement drives the order | mediator after the last send; unrecorded, needs no adjustment | `y_engaged` |
| no unrecorded cause -> A_t | the CRM randomizes | encoded, holds by design (checkable: logged probabilities) | `_LOGGED` |
| no U -> C_t with U -> Y | consent loss depends only on the recorded history | encoded, open: scientific judgment; Step 11 probes it | assumption |
| no W -> A_t | the offers ignore tenure | a feature of this law, not needed for identification | `_LOGGED` |
| no A_t -> C_t | a send does not change that week's consent | a feature of this law, not needed for identification | `_consent` |

Reading under the table (4-6 sentences): L_2 lies on A_1 -> L_2 -> ... -> Y and also causes A_2, so
one outcome regression either blocks part of the A_1 effect or leaves A_2 confounded; the sequential
g-formula handles both. L_t -> C_t with L_t -> ... -> Y makes the complete cases a selected group.
D makes the discount effect depend on engagement, which is why a rule can beat every static plan.
The two encoded absences are the exchangeability assumptions of the `plan` cell.

### 5.2 The blind-outcome comparison (`blind-outcome` cell)

```python
blind = ModelSpec(
    outcome_learner=DummyClassifier(strategy="prior"),
    pseudo_learner=DummyRegressor(),
    censoring_learner=logistic,
)
blind_ltmle = effect.estimate(method=TMLEMethod(models=blind, cross_fitting=ltmle.cross_fitting, runtime=ltmle.runtime))
blind_gcomp = effect.estimate(method=GComputationMethod(models=blind, runtime=ltmle.runtime))
```

The heading fills the PR #319 "Comparisons" table *before* the code: estimands (both target
`ate_regimen[d vs none]` of the same `RegimeContrast`); assumptions added (g-computation: every
outcome regression correct; blind LTMLE: the consent model correct); mechanism (below); evidence
(registered cell and probe); reading (one draw shows no general property).

Print one table per contrast: truth, Step 6 LTMLE, blind LTMLE estimate, its CI, `covers`, blind
g-computation point estimate. Never call `.ci`, `.std_error`, or `.summary()` on `blind_gcomp`: a
non-`GLM` regression makes g-computation refuse an interval (`CapabilityError`, verified). State that
limit in one sentence. Heading: both fits target the same `RegimeContrast` and identification
(confirm by printing `blind_ltmle.estimates.keys() == result.estimates.keys()`). The outcome
models are a deliberate mutation that reads no history, not a realistic choice. Mechanism: the
plug-in has no term that corrects its outcome model; the targeting step regresses the residuals on
a clever covariate built from the exact logged probabilities and the fitted consent model, so the
estimate stays consistent (`longitudinal-tmle.md#known-node-mechanisms`: "the interval is
conservative for a correctly specified parametric censoring model"). Cost: a wider SE.
Scratch run, seed 1000, in sample: blind LTMLE win-back 0.0803 (covers), blind g-computation
0.0486 vs truth 0.0722; 30 draws: blind g-computation mean 0.0465 (win-back), 0.0691
(win-back-then-ship, truth 0.0993); static contrasts barely move. Narrate only printed and probed
numbers. The registered analogue is the cell `..._censoring_estimated` (outcome regressions
without L1, coverage interval 0.9272 to 0.9644).

### 5.3 Probe updates (own files)

| file | change |
| --- | --- |
| `sweep.py` | in-sample LTMLE; remove SDR, g-computation, IPW, the logs-unavailable fit and the truncation curve; add the crude follower contrasts (code of `association`), the blind LTMLE (estimate, SE, coverage) and the blind g-computation point estimate. Keep paired, deployment, support, benchmark. Update the docstring |
| `summarize.py` | matching sections; keep the line formats the callback greps where unchanged |
| `bias_check.py`, `summarize_bias.py` | in-sample LTMLE; drop IPW |
| run | `python sweep.py 1000 100 3` (about 5 min) and `python bias_check.py 2000 400 4`, then both summarizers; commit regenerated `.csv`/`.log` |
| `logged_branch_check.*` | leave untouched; no longer cited |

### 5.4 Callback changes (`tests/unit/tutorial_semantics/sequential_offers.py`)

- `_check_fits`: assert `not method.cross_fitting.enabled` and the printed `cross-fitting: none --
  nuisances fitted in sample`; re-pin the Step 6 numbers; drop every SDR/g-comp/IPW/`side`/`fits` assertion.
- New `_check_graph`: read the `title` markdown source from the notebook JSON; assert it holds a
  `text` fence and one table row per arrow family above. Witnesses read the law, so a law change
  fails the page: `_LAW["next_discount"] > 0` for the A_t -> L_{t+1} row;
  `_LAW["consent_engaged"] != 0` for L_t -> C_t; no `_LAW` key starts with `consent_` and names an
  offer, for the absent A_t -> C_t; `_LOGGED` keyed by engagement only, for absent W -> A_t;
  `_LAW["y_fatigue"] != 0` for D -> Y.
- New `_check_blind`: same estimand keys; `blind_ltmle` covers truth for each contrast it narrates
  as covering; `blind_gcomp` win-back below truth by the narrated margin (a draw relation); pinned
  printed decimals.
- `_check_association`: keep; add the mechanism witness that the `none` followers' engagement share
  exceeds the panel's (compute from `kept`), which the reading narrates.
- Delete `_check_secondary`'s truncation part; keep pilot and benchmark parts.
- `_check_probe_logs`: re-point to the new summary lines; remove the logged-branch assertion.
- `UNPRINTED_DECIMALS`: rebuild from the new readings only; delete stale entries (SDR/g-comp/IPW
  distances, 0.513, 0.0721, 0.0013, 1.7, 0.48 if no longer written).

## 6. Verification (run from `/home/claude/cleverly-tmle`, one notebook at a time, no `-n`)

1. `ruff format docs/examples/sequential-offers.ipynb && ruff check docs/examples/sequential-offers.ipynb`
2. `python scripts/execute_notebook.py docs/examples/sequential-offers.ipynb > execute.log 2>&1; echo "exit $?"`; confirm the cell timestamps span under 60 s.
3. Rewrite readings from the stored outputs; then `python scripts/execute_notebook.py docs/examples/sequential-offers.ipynb --check > check.log 2>&1; echo "exit $?"`.
4. LF check: `python -c "import sys; print(bytes([13, 10]) in open(sys.argv[1], 'rb').read())" docs/examples/sequential-offers.ipynb` prints `False`.
5. `pytest -q -p no:cacheprovider tests/unit/test_documentation_runtime.py -k sequential_offers` and `... tests/unit/test_documentation_links.py -k sequential_offers`.
6. `ruff format --check .` (Markdown examples included) and `ruff check .`.
7. `python -m tests.prose --path docs/examples/sequential-offers.ipynb`; fix or judge each finding; then `python -m tests.prose --update`; write `accepted: <reason>` for each retained row in `tests/prose-report.md`; run `pytest -q tests/unit/test_documentation_prose.py`.
8. Fast suite `pytest -q -n auto --dist loadgroup` once at handoff (orchestrator, if machines are shared), and `nox -s docs` (`-W`) to confirm the text fence, the math, and the links build.
9. Remove `execute.log` and `check.log`.

## 7. Cross-cutting findings (report; do not edit)

| file | finding | owner action |
| --- | --- | --- |
| `docs/user-guide/longitudinal.md:677-678`, `docs/technical-reference/sequential-baselines.md:19-20` | say the tutorial "fits both baselines beside `LTMLE` and `SDR`". False after the cut | reword to "contrasts LTMLE with g-computation under a deliberately wrong outcome model" |
| PR #319 | the plan assumes its outline; if #319 changes before merge, re-align rows 1, 2, 9, 13 | coordinator |
| `src/cleverly/datasets/offers.py:52-54` | comment ignores consent in the cumulative product (C8) | correct the comment |
| `docs/examples/index.md:102` | row stays valid (question, method entry, failure mode unchanged) | none |
| roadmap X42 text | asked for a truncation curve; the revision removes it as tangential under the standard | Eric confirms the cut |
