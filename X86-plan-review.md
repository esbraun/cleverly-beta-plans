# X86 plan review (rev 1)

Reviewer: Opus, planning review only. Base: cleverly-tmle main 261327e2. Evidence is from reading
the code, the ten notebooks, and the TWINS CSVs at the pinned CEVAE commit (downloaded and
inspected; cleverly itself was not run, because no venv exists).

## Verdict: REVISE

The row shape is right (one item per notebook, X68/X69 after it), and most per-item check lists
are close. Four problems stop the threads as written. The fast tier executes every program
notebook, so R = 400 cells cost hours (F1). Each item must also rewrite its
`tutorial_semantics` module, and the TWINS module asserts the opposite of item (j) (F2). Item (j)'s
"no `q_bounds`" option refuses on a cross-fitted fit (F3). Items (h) and (i) promise
held-history generated outcomes that the code refuses on three grounds (F5).

## Findings

**F1 BLOCKER: the fast tier runs every code cell of nine notebooks, so opt-in R = 400 checks
cannot sit in an executed cell.** `test_tutorial_semantics_at_documented_size`
(`tests/unit/test_documentation_runtime.py:690-711`) runs each program notebook offline at its
documented size. `Shrink` changes only `n=` and `density_bins=` (same file, lines 35-39), never
`n_replicates`. Item (a) adds the generated outcome and the plasmode at R = 400 on a boosted
5-fold fit at n = 3,000 (`point-treatment-tmle`, `navigation_data(n=3_000)`). That is about 800
cross-fitted refits, plus 60 for the default `refute` and the simulated-confounding grid. Item (b)
adds `seed_spread` (+20) and `bootstrap_stability`. Plan §3.3 ("same order of magnitude") cannot
hold for these.
Fix: in executed cells, run only the default `refute` (R = 20) and one small grid. Run the
generated outcome and the plasmode at a small `n_replicates` (≥ 10, so `refute.py:1779-1803`
admits it). Those readings print at `L1`, and the prose says so. Put any R = 400 reading in a
review probe under `reviews/notebook-review/probes/`, as these notebooks already do. Add a
per-item acceptance line: "the notebook's fast-tier test time stays within 2× its time on main".
Measure that time in §3 step 1.

**F2 MAJOR: the plan omits `tests/unit/tutorial_semantics/<module>.py` and
`docs/development/example-notebooks.md`.** Each notebook owns a callback module
(`example-notebooks.md:17-20`). The TWINS module (`twins_causal_inference.py`) contradicts item
(j). Line 85 asserts that `dbirwt` and `gestat10` do not appear in the load cell. Line 109 asserts
`q_bounds=(0.0, 1.0)`. Line 56 asserts two figures, one of them the birth-weight figure that (j)
removes. Line 68 asserts the `A → M ← U → Y` graph text. The module also pins the mortality
counts and `UNPRINTED_DECIMALS = {"0.5": ...}`. Next, `example-notebooks.md:70-77` forbids a
refusal as a lesson. A limit is stated as a one-sentence requirement. The plan's (g) "refusal
table with roadmap ids" and "states the refusal ... with its roadmap id" need that form. Last,
the sensitivity table at `example-notebooks.md:228-235` is stale against X82. It says "Do not run
`simulated_confounding()`" on C-TMLE, but CTMLE replays (`ctmle.py:1990`). It also says no
omitted-variable bound exists for regime, shift, or incremental contrasts, but G2c shipped. Items
(c), (d), and (e) would break the guide they follow.
Fix: add the callback module to every item's file list, with the new readings pinned as
relations, not as numbers. Add a prep PR "X86 (0)" (Sonnet) before any item. It rewrites the
sensitivity table, adds a "refutation" row to the cell outline, states how a refusal is
written, and adds the X86 roadmap entry. That last part also removes the §4 "first PR to merge
adds the entry" race.

**F3 MAJOR: (j) "declare no bound" refuses, and the Gaussian generated outcome refuses with a
bound.** The TWINS fit is cross-fitted (`CrossFitting(n_folds=3)`). A cross-fitted continuous
outcome with `q_bounds=None` refuses (`estimators/tmle.py:2497-2510`, `2642-2647`;
`methods.py:504-507`). With `q_bounds`, `GaussianAdjustmentOutcome` refuses
(`refute.py:2532-2543`), and the remedy is `BoundedAdjustmentOutcome`. Item (a) has the same
property: (0, 1) and cross-fitting. So do (b) and (f).
Fix: (j) keeps cross-fitting and declares a documented support, for example the NCHS
birth-weight edit range of 227 to 8,165 g. Verify that range in the 1989 user guide before
citing it; the data floor is exactly 227 g (13 twins). Do not take the bounds from the observed
range, because the outcome scale must not come from the data. (a), (b), (f), and (j) name
`BoundedAdjustmentOutcome` for the generated outcome. Strike "if `GaussianAdjustmentOutcome`
covers the ATT": ATT is covered (`refute.py:900`); the bound is the blocker.

**F4 MAJOR: the gates of (d), (e), (f), and (g) are wrong.** (1) `resolve` prints the
out-of-scope sentence "Covered: <first candidate row>. This fit differs on …"
(`_interpretation.py:983-992`). SP adds placebo and subset rows (X82-plan §7.2). So every point
notebook that shows placebo or subset prints a different sentence after SP, by plan §1.2's own
logic. That covers (d) (placebo on each regime), (e) (MSM placebo, subset), and (f) (placebo,
subset). Fix: add **SP** to the gates of (d), (e), and (f). (2) Item (g) lists no plasmode, yet
it waits on **E4**. Its tests are C1/C2/C3 and SL, all merged. Fix: drop E4 from (g), so (g) can
start now. (3) E4 has no owner or plan (roadmap "remain", `docs/roadmap.md:1583`). Name its
status, and say that (h) and (i) state the plasmode in one sentence if E4 has not merged, rather
than wait without an end.

**F5 MAJOR: (h) and (i) get no held-history generated outcome; the code refuses it on three
grounds.** Generated outcomes on a panel need a Gaussian process with a matching family
(`refute.py:2236-2264`). The offers outcome `full_price` is binary (logistic learner), and the
pricing renewal outcome is binary. Every node must have levels 0 and 1 (`_held_parameter`,
`refute.py:2154-2158`), but offers has three levels and pricing has a continuous dose. Only a
static `Regimen` has a truth (`refute.py:2206-2214`), but offers uses `DynamicRegimen` win-back
rules and pricing uses `ModifiedPolicy`. Revenue declares `q_bounds=(0, 10)`, which refuses the
Gaussian process (`refute.py:2266-2272`). Fix: (h) and (i) show placebo (Markov), subset,
`random_common_cause`, and `bootstrap_stability` only. The generated outcome is one limit
sentence. Do not promise E4 coverage of binary, multi-level, or continuous nodes.

**F6 MAJOR: (f)'s simulated-confounding declaration would be false.** The survey law's response
reads the arm (`survey-nonresponse` plan table: "response that depends on A and W";
`missingness_learner` on A and W). `observation_reads=` declares that response reads covariates
only (`_simulated_confounding_request.py:1211-1250`). The surface cannot verify that, so a
declaration that contradicts the notebook's own law is wrong. Outcome-axis cells need no
declaration. A cell with zero treatment strength has no confounding path, only a level shift
(`simulated_confounding.py`, Notes). Fix: in (f), state the F12 limit in one sentence and use
`evalue` plus the existing tilt. Separately, the missingness tilt already prints in Step 9
(`missingness_tilt`, `assessment.report("missingness")`). (f) re-reads it against SG and does
not "add" it.

**F7 MAJOR: (j) estimand. Live birth is truncation by death, not only a selection.** Smoking
raises fetal loss. Birth weight is defined only for live-born twins. "ATT among live-born pairs"
therefore compares different principal strata unless smoking does not change live birth. The
plan lists "intercurrent events" for rewrite but gives no strategy. Fix: in the protocol, name
fetal death of one or both twins as the intercurrent event, with a while-alive (survivor)
strategy. State that the ATT is a causal effect on a fixed population only under no effect of
smoking on two live births. Keep the equal-weight exclusion as a second, smaller selection: it
acts on the within-pair difference, not directly on the pair mean.

**F8 MINOR: (j) adjustment set.** `gestat10` is a mediator: correct, and the module already bars
it (`twins_causal_inference.py:85`). The prior-birth items `previous_preterm_or_small`,
`previous_infant_over_4000g`, and `birth_order` are pre-pregnancy, so they are not post-treatment
(notebook cell 6, `pairs` columns). But they descend from smoking in an earlier pregnancy, which
predicts A, and they share maternal causes with this pregnancy's weight. That is a butterfly or
M-structure. With weight as the outcome, they are also near-proxies of Y's maternal component.
Diabetes can be gestational, which raises birth weight. The over-adjustment concern of §10 is
therefore stronger now. Fix: §10 refits without `diabetes`, `alcohol`, and lung disease as
today, and adds a second refit without the two prior-birth items. The page states that each
move mixes over-adjustment and confounding.

**F9 MINOR: (j) data quality.** In the cohort (n = 51,874), 5 heavier twins weigh over 5,000 g
(max 6,804 g). 731 pairs are over 40 % discordant. Some combinations are implausible: 28 pairs
have a heavier twin at 2,500 to 4,000 g at 20 to 27 weeks. The crude pair-mean difference is
−195 g (SD 631 g). Fix: pre-specify a plausibility rule, or keep every row and say so. Do not
choose the rule after looking at the ATT.

**F10 MINOR: "simulated confounding at the benchmark strengths" in (a) and (j) mixes scales.**
`benchmark()` gives `cf_y` and `cf_d` (partial R²). `ConfounderStrengthGrid` takes flip
probabilities and outcome shifts (`simulated_confounding.py:44-58`). Fix: declare a grid, and
pass `benchmark_covariates=("mother_education", "married")`, which are allowed as logical
categorical columns (`_simulated_confounding_request.py:984-992`). Read the induced association
against the calibration. Drop "at the benchmark strengths".

**F11 MINOR: smaller applicability notes.**
- (b): only Gaussian processes carry `cluster_sd` (`outcome_processes.py:245,364`), and the Step 7
  team fit is `family="binomial"`. The clustered plasmode runs without a random intercept. Name
  which fit each check reads: the main fit, the repeated fit, or the team fit.
- (d): the continuous raise refuses the plasmode, but the held-design MTP truth runs
  (`refute.py:2801-2827`). The refusal's alternative names `tests=('generated_outcome',)`, which
  is not a test name (`_KNOWN_TESTS`, `refute.py:867-878`; the name is `simulated_outcome`). File
  this as a library defect. Do not quote it in the notebook.
- (g): `RegimeMean` levels have no placebo null (`refute.py:1433-1444`, `1628-1651`). Refute the
  `reference="never"` difference estimand. The E-value refusal is F16 ("no longitudinal sensitivity
  derivation", `evalue.py:559-566`), not "more than one decision".
- (j): the cost of a networked run. 51,874 rows × SL(2) × 3 folds × 3 learner folds per refit.
  The default `refute` is 60 refits. A generated outcome at R = 400 could take many hours. Set
  R and record the measured cost in the PR.

**F12 MINOR: shared files and parallel threads.** `docs/roadmap.md` is a conflict point under
"first PR adds the entry" (see F2: move it to X86 (0)). `docs/examples/index.md:107-108` names
mortality, which (j) owns. Keep the Hernández-Díaz entry in `docs/references.md:2491`. It still
motivates "do not adjust for gestational age". Edit its "reading of its birth-weight table"
sentence (line 2470-2471). Plan §3 step 4: raw.githubusercontent.com was reachable from this
container.

## What is right

- Each point check that the plan names exists and admits ATT and binary fits: E-value
  standardized ATT (`evalue.py:676-692`), C-TMLE bound with `assume_consistent_mechanism`
  (`omitted_variable.py:771-899`), and the clustered `latent_level` rule
  (`_simulated_confounding_request.py:1424-1505`).
- The (g) and (h) simulated-confounding refusals are correct: survival or competing outcome first,
  then censoring F13, then multi-level X66 (`_simulated_confounding_longitudinal.py:198-207`).
- The (j) outcome choice (pair mean in grams, ATT, pair as the unit) is sound.
  `dbirwt_0 < dbirwt_1` on every row, with no missing values.

## Rev 2 re-review (plan commit 7c1ed54)

Verdict: **APPROVE WITH CHANGES.** Rev 2 resolves F1 to F10 and F12 as section 7 maps them. Two
of its own claims need a fix before the threads start. Each fix is a one-line edit to the item
row, and no gate or wave changes.

**R1 MAJOR: the (g) claim does not hold as written.** The survival fit identifies
`RegimeMean(plans, reference="never", horizons=(1, 2))` (notebook cell 15). Its stored summary
reports only `cif_regimen[...]` levels. The always-minus-never differences come from
`result.contrast(...)` (cell 21), and that derived estimate is not in `result.estimates`. `refute`
refuses an unreported estimand (`_refuse_unreported_estimand`, `refute.py:1128-1132`). A level has
no placebo null (`refute.py:1433-1444`, `1628-1651`). So neither "a plan difference" nor a level
can take the Markov placebo on the current fit.
The placebo itself is admitted. The nodes are binary, not mixed (`_refuse_placebo_kernel`,
`refute.py:1231-1245`). The default mode on a panel is `"markov"`, and the plans `always=1` and
`never=0` are static.
Fix: (g) adds one in-sample fit of `RegimeContrast(plans, reference="never", horizons=(1, 2))`
on the same study. The fit is cheap (GLM, in sample). Then (g) refutes an
`ate_regimen[always vs never, <cause> @ t=<h>]` estimand of that fit with the Markov placebo,
subset, `random_common_cause` (`noise_nodes=True`), and `bootstrap_stability`. Subset, noise and
bootstrap also run on a level, if the item prefers to keep one fit for those tests.

**R2 MAJOR (also a miss in my rev 1): (d) has no held-design truth for the nudge.** An incremental
tilt refuses every generated test except the plasmode (`refute.py:2601-2610`, `API_REDIRECTION`:
"Run tests=('plasmode',)"). Fix: in (d), the regimes and the raise keep the held-design generated
outcome, and the nudge uses the point plasmode at small `R`. The nudge fit has no weights and
none of a missing outcome, a missing treatment or an intermediate, so `_validate_plasmode_eligibility`
admits it (`refute.py:2032-2060`). Its readings print at L1.

**Claim 1, the (0) library fix: in scope, confirmed.**
- The text `tests=('generated_outcome',)` occurs once, at `refute.py:2823`. No test, doc or
  artifact pins it (grep over `src`, `tests` and `docs`).
- The edit changes text only. It moves no study result.
- `refute.py` is in the module list of `tests/studies/refuter_calibration_longitudinal.py`. Per
  CLAUDE.md, no test gates a Python module hash, so the SP and SL manifests need no rewrite. If
  the item wants a record, it adds a line to `tests/canonical/provenance-revisions.md`. It does not
  re-stamp any manifest.
- The guard test should scan the `tests=(...)` literals in the refusal texts of
  `validation/refute.py` against `_KNOWN_TESTS`. One other literal exists, `tests=('plasmode',)`
  at line 2607, and it is valid.

**No new error elsewhere.**
- (b): naming the fit for each check matches the code.
- (f): omitting `simulated_confounding` matches F12.
- (h), (i): the three generated-outcome grounds are cited correctly.
- (j): section 2.2 matches the review.
- Waves and gates: correct. The SP gate on (d), (e) and (f) and the removal of E4 match F4.
