# X86 plan: show the X82 refutation and sensitivity checks in every tutorial notebook (rev 2.1)

- Ask (Eric, 2026-10-22 19:13Z): "queue an update for each example/tutorial with the new
  refuter/evalue etc functionality when its done. add this to a plan. one thread per ipynb to
  update." Addition (Eric, 19:15Z): in the infant-mortality example, switch the estimand to
  smoking's effect on birth weight instead of mortality.
- Row id: X86 (next free after the X85 reservation, TRACKER log 2026-10-22 15:35; checked
  against `docs/roadmap.md` and TRACKER on cleverly-tmle main 261327e2: no X86 exists).
- Planning thread: "Tutorial refuter updates plan" (cloud o0yp9l). This thread edits no notebook.
- Base checked: cleverly-tmle main 261327e2 (after #415). Ten notebooks under `docs/examples/`.
- Rev 2 adopts every finding of the Opus medium review `X86-plan-review.md` (verdict REVISE: F1
  blocker, F2 to F7 major, F8 to F12 minor). Section 7 maps each finding to its change.

## 1. Shape of the row

One prep item `X86 (0)`, then one item per notebook, `X86 (a)` to `X86 (j)`, plus `X86 (a2)` for
the marginal sensitivity model bounds of Part H. Each item is one thread and one cleverly-tmle PR that edits one notebook
(plus the shared files of section 4). The coordinator starts an item's thread when every
dependency in its "waits on" column has merged on cleverly-tmle main.

Each item adds the X82 checks that fit its notebook's design and estimand, and only those. A
check that the fit refuses is not run. `docs/development/example-notebooks.md` (lines 70 to 77)
forbids a refusal as a lesson. Where a reader would expect a check that the library refuses, the
reading states the limit as a one-sentence requirement or condition, with its roadmap id. No cell
prints a `CapabilityError` or a refusal.

### 1.1 X82 state at planning time (cleverly-tmle main 261327e2)

| part | content | state |
| --- | --- | --- |
| A | registry, tri-state verdicts, t placebo, subset fold slice, paired `random_common_cause` shift, held-design generated outcomes, point plasmode, equivalence bands, MSM tensor placebo, learned-rule placebo | merged (#385, #386, #388, #389) |
| C | longitudinal refute adapter: Markov placebo, `random_common_cause` (`noise_nodes`), subset, bootstrap stability, negative-control outcome and its pre-treatment form, future-treatment control, held-history generated outcomes | merged (#391, #397) |
| D | SNMM `structural` family | merged (#401). No notebook fits an SNMM |
| E | E1 and E2 point processes, E5 measurement-error bootstrap, E3a regimes, incremental tilts, MSM coefficients, E3b modified treatment policies | merged (#402, #406, #407, #411, #413) |
| E rest | E4 longitudinal plasmode (no owner or plan yet); E (b) continuous-treatment process; E (c) continuous-dose plasmode and risk-ratio tilt; E2b DR-TMLE witness | open. No X86 item waits on them |
| F | simulated common cause: point laws (a) to (g), time-fixed longitudinal latent, further replays, frozen-rule replay | merged (#393, #396, #399, #410, #414) |
| G | E-value coverage (G1), tilt (G3), omitted-variable bound coverage (G2a, G2b, G2c) | code merged (#392, #394, #398, #400, #404, #408, #412) |
| H | marginal sensitivity model (Γ) bounds, point ATE and arm means | not started |
| I | AdaptiveIPTW instruments | merged (#403). No notebook fits AdaptiveIPTW |
| SP | point registry rows (cells T1, T2, T3, C1, D1, D2) | study running (runner thread "X82 SP study runner") |
| SL, SD | longitudinal and SNMM registry rows | merged (#409, #415) |
| SG | E-value, omitted-variable bound and tilt limit rows | declaration pending |
| SH | Γ-bound interval row | after H |
| SI | AdaptiveIPTW rows | after I; no notebook needs it |

### 1.2 Why the study follow-ups gate the point items

A verdict prints only where a `VERDICT_EVIDENCE` row covers the fit. A notebook written before SP
or SG lands prints `passed=None` and descriptive limit sentences that the registry then changes.
The committed outputs would go stale on the next run. So each item waits on the study follow-ups
whose instruments it shows. An out-of-scope reading also changes when SP lands: `resolve` prints
the first candidate row's "Covered: ... differs on ..." sentence (`_interpretation.py:983`). So
every point item that shows a placebo or subset reading waits on SP.

Most notebook fits sit outside every row's scope (SP cells are GLM nuisances at `n` = 2,000;
notebook fits use boosters, Super Learner libraries, or other `n`). Those readings stay
descriptive after SP lands. The notebook then says so, and names the scope sentence the
registry prints. It does not refit a second model only to reach a verdict, unless the item's
row below says so.

## 2. Items

"Waits on" lists merged-on-main conditions. Parts already merged are listed so that the item
records what it reads. The open conditions are in bold.

Executed cells (all items, F1): the fast suite runs every code cell of the program notebooks
offline at their documented size (`tests/unit/test_documentation_runtime.py:690`), and it shrinks
only `n=` and `density_bins=`, never `n_replicates`. So an executed cell runs `refute` at its
default `R` = 20, and a generated-outcome or plasmode cell runs with a small replicate count that
prints at L1. The reading says that the L2 bands need `R` = 400 and gives that run's cost. The
item's thread runs the `R` = 400 version once as a review probe outside the notebook, and records
its result in the PR body. `seed_spread=True` and `bootstrap_stability` run only where the item
row says so, at small `R`.

| item | notebook | design and estimand today | what the update adds | waits on |
| --- | --- | --- | --- | --- |
| (0) | none (prep PR) | - | (1) Update `docs/development/example-notebooks.md`: the sensitivity table (lines 228 to 235) is stale against X82. C-TMLE now runs `simulated_confounding` and the bound under `assume_consistent_mechanism=True`; regimes, shifts and incremental contrasts now have the bound (G2c); add rows for `refute`, `evalue`, generated outcomes, and the tilt. Keep the no-refusal rule. (2) Add the X86 entry to `docs/roadmap.md` with this table. (3) Fix the library defect F11: a refusal's alternative names `tests=('generated_outcome',)`, which is not a test name (`_KNOWN_TESTS`, `refute.py:867-878`); the name is `simulated_outcome`. Add a test that every test name a refusal suggests is in `_KNOWN_TESTS` | nothing; starts now |
| (a) | `point-treatment-tmle.ipynb` | `TMLE` ATE, boosted outcome learner, 5-fold cross-fitting, bounded continuous score, `q_bounds=(0, 1)` | A new step "refutation, what a refit can show", before step 10: placebo, subset and `random_common_cause` at `R` = 20, each with the reading the registry prints and its scope sentence; a pre-treatment negative-control outcome if the navigation data hold a pre-treatment measure, else one sentence; the held-design generated outcome with `BoundedAdjustmentOutcome` (the fit declares `q_bounds`, so `GaussianAdjustmentOutcome` refuses, `refute.py:2532`) and the point plasmode, at small `R` (L1). In step 10: `evalue` (standardized-difference approximation, with its limit reading) beside the omitted-variable bound, and `simulated_confounding` with `benchmark_covariates=("discharge_risk", "medication_burden")` | (0), A, E1, E2, F, G1, G2a; **SP**, **SG** |
| (a2) | `point-treatment-tmle.ipynb` | as (a) | the Γ bounds of Part H for the ATE and the arm means, read beside the omitted-variable bound: two scales of one assumption | (a); **H**, **SH** |
| (b) | `cross-fitting.ipynb` | CV-TMLE, boosted learners, `q_bounds`; step 7 team fit (binomial, navigator-team clusters); `repeats=3` fit | Name the fit each check reads. Main fit: `refute` with `seed_spread=True` at small `R`, so the page shows fold noise beside the `random_common_cause` shift (its topic is the fold draw); subset with its fold slice; the bounded generated outcome. Team fit: the clustered plasmode (binomial, so no random intercept: `cluster_sd` exists only on Gaussian processes, `outcome_processes.py:245,364`); `simulated_confounding` with `latent_level="cluster"`. Repeated fit: `bootstrap_stability` and the omitted-variable bound under the median rule of G2b-1. The E-value row already prints; the step reads it | (0), A, E2, F1a, G1, G2b-1; **SP**, **SG** |
| (c) | `collaborative-tmle.ipynb` | `TMLE` and OAT `CTMLE`, binary outcome | `refute` on both fits (the noise column sits after the C-TMLE ordering); the exact risk-ratio E-value retargeted from the binary fits; `simulated_confounding` on both; the omitted-variable bound with `assume_consistent_mechanism=True` on the selecting C-TMLE (G2b-2), read as a point bound under that declaration. SP cell C1 is greedy C-TMLE with GLM nuisances, so the OAT readings stay descriptive, and the page says why | (0), A, F, G1, G2b-2; **SP**, **SG** |
| (d) | `interventions.ipynb` | regimes (screen), incremental tilt (nudge), modified treatment policies on a continuous dose (raise); `simulated_confounding` already on the screen | the placebo on each regime contrast; held-design generated truths for the regimes and the raise (E3a, E3b; the held-design MTP truth runs on the raise, `refute.py:2801-2827`), at small `R`; the point plasmode on the nudge at small `R` (an incremental tilt refuses every generated test except the plasmode, `refute.py:2601-2610`); `simulated_confounding` replay on the nudge (known-density intervention, F3a); the omitted-variable bound on the regime and nudge contrasts (G2c). The raise is a continuous-dose shift: its plasmode (E (c)) and its bound (G2c review fix a7d18daa) are limits stated in one sentence each | (0), A, E3a, E3b, F3a, G2c; **SP**, **SG** |
| (e) | `msm-projections.ipynb` | point MSM over three cadences, known design, saturated control | the MSM tensor placebo, which reads an exact zero for a tensor design (A2); generated truths for the MSM coefficients (E3a); `simulated_confounding` on the slope (F3a). The bound on the slope already prints (#412); the item rereads it once SG registers its row | (0), A2, E3a, F3a, G2c; **SP**, **SG** |
| (f) | `survey-nonresponse.ipynb` | `TMLE` ATE with a missing outcome whose response reads the arm and covariates; step 9 already prints `missingness()` and `tipping_gamma()` | reread the tilt (G3) and `tipping_gamma` on one table; the E-value with the missing-at-random plug-in of the outcome SD (G1); placebo and subset on the fit; the generated outcome with missing outcomes (E2), bounded process, small `R`. No `simulated_confounding`: its outcome-axis replay needs a response mechanism that reads the covariates only (`observation_reads=`), and this law's response reads the arm. The reading states that limit with F12. The omitted-variable rows already run; the item rereads them after SG | (0), A, E2, G1, G2a, G3; **SP**, **SG** |
| (g) | `longitudinal-survival.ipynb` | `LTMLE` competing risks, censoring, `RegimeMean` plans by horizon | a cheap in-sample fit of `RegimeContrast(plans, reference="never", horizons=(1, 2))`, because the main fit reports only `cif_regimen[...]` levels, which have no placebo null (`refute.py:1433-1444`), and `result.contrast(...)` values are not in `result.estimates`, so `refute` refuses them (`refute.py:1128`). On an `ate_regimen[always vs never, <cause> @ t=<h>]` estimand of that fit: Markov placebo, subset, `random_common_cause` with `noise_nodes=True`, `bootstrap_stability`; held-history generated outcomes (`MultinomialHazardOutcome`, exit recoded as censoring) at small `R`; the future-treatment control on a declared `L_{t+1}` if the panel has one. One sentence each for the limits: no negative-control outcome on a survival fit; no simulated confounding on a censored or survival panel (F13); no E-value for more than one decision (F16). SL cell L1 covers survival LTMLE with GLM learners: the page reads the scope sentence against its own fit | (0), C, SL; starts when (0) merges |
| (h) | `sequential-offers.ipynb` | `LTMLE`, three-level offers with logged probabilities, `DynamicRegimen` win-back rules, binary end-of-study outcome, consent censoring | Markov placebo, subset, `random_common_cause`, `bootstrap_stability`; the pre-treatment negative-control outcome if the offers data hold a pre-campaign measure. The future-treatment control needs a declared no-feedback design, and the offers read engagement, so the reading states why it does not apply. No generated outcome: the panel process needs a Gaussian outcome, 0/1 nodes, and a static regimen (`refute.py:2154-2158`, `2206-2214`, `2236-2264`); one sentence states it. One sentence each for simulated confounding (F13 censoring; X66 (j) multi-level node) and the E-value | (0), C, SL; starts when (0) merges |
| (i) | `sequential-pricing.ipynb` | `LTMLE`, continuous price with `ModifiedPolicy`, binary renewal and bounded revenue outcomes | as (h), on the renewal and revenue contrasts. No generated outcome (continuous node, `ModifiedPolicy`, binary renewal, and `q_bounds` on revenue); one sentence | (0), C, SL; starts when (0) merges |
| (j) | `twins-causal-inference.ipynb` | `TMLE` ATT, cross-fitted, outcome = share of twins who die in year one | **Estimand change (Eric 19:15Z)**, section 2.2. Then the X82 checks: placebo, subset, `random_common_cause`; the held-design generated outcome with `BoundedAdjustmentOutcome` at small `R`; the E-value by the standardized-difference approximation for the Gaussian ATT; the omitted-variable bound re-benchmarked on education and marital status; `simulated_confounding` with `benchmark_covariates=("mother_education", "married")` | (0), A, E1, E2, F, G1, G2a; **SP**, **SG** |

Every item also rewrites its `tests/unit/tutorial_semantics/<module>.py`, which asserts the
notebook's claims (F2).

### 2.2 Item (j): smoking and birth weight

| element | plan |
| --- | --- |
| outcome | the mean of the two twins' recorded birth weights in grams (`dbirwt_0`, `dbirwt_1`; `dbirwt_0 < dbirwt_1` on every row, no missing values). The pair stays the unit, and the pair mean equals the per-child mean |
| estimand | the ATT, as now: a cessation program acts on smoking mothers |
| `q_bounds` | required: the fit is cross-fitted, and a cross-fitted continuous outcome without `q_bounds` refuses (`estimators/tmle.py:2497`, `2642`). Declare a documented support: the NCHS edit range, 227 to 8,165 g, after reading it in the 1989 user guide. Do not take the bounds from the observed data |
| plausibility | pre-specify a rule before looking at the ATT (5 twins over 5,000 g, max 6,804 g; 731 pairs over 40% discordant; 28 pairs with an implausible weight for 20 to 27 weeks). Either drop by a stated rule or keep every row and say so |
| intercurrent event | birth weight exists only for live births, and smoking raises fetal loss. The protocol names fetal death as the intercurrent event, with a while-alive strategy, and the ATT reading states the condition that smoking does not change the chance of two live births (truncation by death) |
| selection | the source drops pairs with equal birth weights: a selection on the outcome. State it |
| mediator | gestational age (`gestat10`) is a mediator of smoking on birth weight. Section 7 becomes "why the adjustment set stops before gestational age". The birth-weight paradox text goes, but the Hernández-Díaz, Schisterman and Hernán (2006) citation stays where the mediator argument uses it |
| over-adjustment | keep section 10, re-read for the new outcome. Add a refit without the prior-birth items (`preterm`, `pre4000`, birth order): they are pre-pregnancy, but they form an M-structure through earlier smoking and shared maternal causes. Gestational diabetes matters more for birth weight; the reading says where it sits |
| semantics module | `tests/unit/tutorial_semantics/twins_causal_inference.py` asserts that `dbirwt` and `gestat10` are absent from the load cell, `q_bounds=(0.0, 1.0)`, two figures, and the old graph text (lines 56, 68, 85, 109). Rewrite it for the new analysis |
| cost | the notebook reads the CEVAE files from raw.githubusercontent.com (reachable from the cloud container). Measure and record the networked run time |
| remove | every text that names mortality as the outcome, the mortality risk table, and the deaths-per-child conversion |

### 2.3 Order and the last rows

X68 (worked examples) and X69 (documentation review) run last (Eric, 2026-10-15). The X86 items
run before them, so that X68 reviews each notebook in its final form. X68 then covers any shipped
X82 instrument that no notebook shows (for example the SNMM `structural` family, AdaptiveIPTW,
and generated outcomes on a longitudinal panel once E4 lands), under its own rule "add examples
for methods without one". X86 adds no new notebook.

| wave | items | starts when |
| --- | --- | --- |
| 0 | (0) | now |
| 1 | (g), (h), (i) | (0) merges (their gates C and SL are merged) |
| 2 | (a), (b), (c), (d), (e), (f), (j) | (0), SP and SG merge |
| 3 | (a2) | (a), H and SH merge |

Items in one wave share no code and may run in parallel. If a gate stays open with no owner for
more than a day, the coordinator asks Eric whether the item may run with its readings printed
descriptively.

## 3. Per-item procedure

1. Branch from cleverly-tmle main. Read the notebook, its fit, and the registry rows and refusal
   tables of the parts it waits on. Probe each planned call on the notebook's data before writing
   prose: record whether it runs, refuses, or prints descriptively, and its cost.
2. Edit the notebook. Keep its narrative order: the checks join the existing diagnostics and
   sensitivity steps. Each new output gets a "What this output tells you" paragraph that states
   the reading level the library prints, and the scope sentence where one exists.
3. Pass explicit learners and seeds. Executed cells follow the rule of section 2 (default `R` =
   20, small replicate counts). Run the `R` = 400 version as a review probe and put its result
   and cost in the PR body. Time the fast-tier run of the notebook's cells before and after.
4. Execute with `python scripts/execute_notebook.py <path>` (it needs network access; (j) reads
   the CEVAE files from raw.githubusercontent.com). Commit the executed outputs and stamp.
5. Update `tests/unit/tutorial_semantics/<module>.py` for the new claims. Checks: the fast suite (`pytest -q -n auto --dist loadgroup`), `nox -s docs`, ruff over the
   tree, and the prose procedure of CLAUDE.md (`python -m tests.prose`, judge each finding, then
   `python -m tests.prose --update`).
6. Review: an Opus medium implementation review checks every statistical claim in the new prose
   against the printed output, the registry row and the code. Fix findings, then open the PR,
   bring in main, wait for green test jobs, and admin-merge per the project rules.

Model: Sonnet 5.5 medium implements (0), (a) to (i) and (a2); Opus 5.5 medium implements (j), because
the estimand change rewrites the analysis. Opus 5.5 medium reviews every item.

## 4. Shared files and conflicts

| file | who edits | rule |
| --- | --- | --- |
| `tests/prose-report.md` | every item | do not hand-merge. After bringing in main, rerun `python -m tests.prose --update` and re-judge the new findings |
| `docs/roadmap.md` | (0) adds the X86 entry; each later item marks its row shipped | bring in main before the edit |
| `docs/development/example-notebooks.md` | (0) | the sensitivity table and the X82 rows |
| `tests/unit/tutorial_semantics/<module>.py` | the item of that notebook | one module per notebook, so no conflict |
| `docs/examples/index.md` | (j); any item whose summary line changes | small edits; bring in main first |
| `docs/references.md` | (j) keeps the Hernández-Díaz citation and adds the NCHS user guide if it cites the edit range | read each source before citing it |

## 5. Acceptance

For each item: every new call runs, and no cell prints a refusal; every limit is a one-sentence
condition in a reading; every verdict, limit and scope
sentence in the prose matches the committed output; the notebook executes cleanly; the fast suite
and the docs build pass; the notebook's fast-tier cell time stays within 1.5 times its time
before the item, or the PR states the increase and why; the implementation review approves.

For (j) also: no text names mortality as the outcome; the estimand table, protocol, results and
conclusions agree on birth weight in grams and the ATT; the selection on equal weights, the
live-birth truncation and its condition, and the plausibility rule are stated before the estimate.

## 6. Open questions

None for Eric. Item (j)'s outcome scale (pair mean in grams, ATT) is the plan's choice; the item's
thread may change it only with a stated reason in its PR.

## 7. Review remediation (rev 2)

| finding | change |
| --- | --- |
| F1 blocker, `R` = 400 in executed cells | section 2 "Executed cells"; procedure step 3; the time limit in section 5 |
| F2 files each item must change | new item (0) (guide, roadmap entry); semantics modules in section 2 and step 5; section 4 |
| F3 `q_bounds` | (j) keeps a documented support (section 2.2); `BoundedAdjustmentOutcome` in (a), (b), (f), (j) |
| F4 gates | SP added to (d), (e), (f); E4 removed from (g), (h), (i); E4 status in 1.1; waves in 2.3 |
| F5 no panel generated outcome for (h), (i) | removed, with the three code grounds |
| F6 (f) false declaration | no `simulated_confounding` in (f); the tilt is reread, not added |
| F7 truncation by death | (j) intercurrent event and condition, section 2.2 |
| F8 M-structure | (j) refit without the prior-birth items |
| F9 data quality | (j) plausibility rule |
| F10 scale mixing | `benchmark_covariates=` in (a) and (j) |
| F11 applicability notes | (b) names the fit per check and the binomial plasmode; (d) library defect fixed in (0); (g) refutes a plan difference, F16 named |
| F12 shared files | section 4 |
| re-review R1 (rev 2.1) | (g) refutes a `RegimeContrast` estimand of an added in-sample fit |
| re-review R2 (rev 2.1) | (d) nudge uses the point plasmode |

## 8. Handover to X88 (2026-10-23)

X88 (plain-language notebook rewrite, `X88-plan.md` section 4.1) takes over each notebook when its
X86 PR merges. Items (a2) and (i2) move to the X88 threads of point-treatment-tmle and
sequential-pricing, which write them to the X88 guide. No X86 thread starts (a2) or (i2).
