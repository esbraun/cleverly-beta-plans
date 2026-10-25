# X68 plan: worked examples for the shipped methods (rev 2.1)

- Ask (Eric, 2026-10-15): review every worked example, update it, and add examples for methods
  without one. Roadmap entry: `docs/roadmap.md` "X68. Worked examples for the shipped methods"
  on cleverly-tmle main fa202b44.
- Row id X68, milestone BD. Owner: cloud thread tlozpn ("Deliver next roadmap row X68"). Each
  page item works on its own cleverly-tmle branch.
- No new theory, no registered study. Every page reads existing registered evidence.
- This thread plans, reviews, lands the prep PR (item P0), and coordinates. Page threads write
  the pages.
- Rev 2 adopts every finding of the Opus medium review `reviews/x68/X68-plan-review.md`
  (REVISE: 3 blockers, 7 majors, 11 minors). Section 9 maps each finding to its change. The
  review's support-label probe table (`reviews/x68/X68-plan-review.md`, "Support-label probe
  results") is the feasibility record this plan's configurations rest on. Rev 2.1 adopts the
  re-review (APPROVE WITH CHANGES: R1 to R9), mapped in section 10.

## 0. Start condition

The roadmap starts X68 once every row of milestones B0 to B4 and BP has merged. On main fa202b44
that holds:

| milestone | rows | state on main |
| --- | --- | --- |
| B0 | RM42, RM43, X82, X83, X84 | merged. X82's last part, study SH, registered in #468 (`e0b4de22`, `89680519`); TRACKER row 31 still says "registration in progress" and is stale. X83 merged as #492 and #495 |
| B1 to B4 | X38, X39, X40, X41, X42, X43, X46, X79, 25a | merged (X39 last, #475) |
| BP | X14, X16, X21, X26, X31, X32, X32b, X58 | merged. Open R comparator runs never block (project rule) |
| BD before X68 | X86, X88 | merged (X86 (a2) is #469; X88 finished with #472) |

X89 (readable result summaries, milestone BD) is in flight: T0 merged, T1 to T5 run in parallel,
and T6 re-executes every notebook and doc page whose printed output changed. Section 6 says how
the two compose.

## 1. Inventory

A family is one row of the
[implementation matrix](technical-reference/index.md#implementation-matrix), 32 rows on fa202b44.
"Shown" means a code cell fits the family and the page reads its output. A mention in prose, a
table, or a code comment does not count. A family counts as covered when one page shows it; a
page need not show every option or estimand of a family.

| # | family | shown by today | X68 page |
| ---: | --- | --- | --- |
| 1 | Counterfactual means; ATE; risk and odds ratios; multi-arm contrasts | ATE: point-treatment, cross-fitting, collaborative, survey. Counterfactual means and multi-arm contrasts: msm-projections. `RiskRatio`, `OddsRatio`: none | covered; N1 adds `RiskRatio` and `OddsRatio` |
| 2 | ATT and ATC | ATT: twins. ATC: none (cross-fitting names it in a comment only) | covered; no page adds `ATC` |
| 3 | Known treatment mechanism | sequential-offers (logged node probabilities). No point-treatment page | covered; N2 adds the point design |
| 4 | Natural-course mean, PAR, and PAF | none | N1 |
| 5 | Missing outcomes and controlled direct effects | missing outcomes: survey-nonresponse. Controlled direct effect: none | covered; N1 adds `ControlledDirectEffect` |
| 6 | Deterministic and dynamic regimes | interventions | covered |
| 7 | Known stochastic regimes | none | N3 |
| 8 | Value of a learned treatment rule | none | N3 |
| 9 | Continuous modified treatment policies | interventions (`Shift` with a cap) | covered |
| 10 | Modified treatment policies on a vector treatment | none | N4 |
| 11 | Continuous policies at declared boundaries, with learned and tuned inputs | sequential-pricing | covered |
| 12 | Incremental propensity-score interventions | interventions (binary `Incremental`) | covered |
| 13 | Incremental interventions over time | none | N5 |
| 14 | Categorical incremental interventions | none | N4 |
| 15 | Point and longitudinal MSM projections | point: msm-projections. Longitudinal: none | covered; no page adds the longitudinal projection (its supported rows G19 and G20 need a two-node binary law with dropout, which no new page's question uses) |
| 16 | Longitudinal end-of-study TMLE | sequential-offers, sequential-pricing | covered |
| 17 | Sequentially doubly robust longitudinal estimation | none (sequential-pricing names SDR in a table, with no fit) | N5 |
| 18 | Sequential g-computation and IPW over time | g-computation: sequential-offers. IPW: none | covered; no page adds `IPWMethod` (its only supported row, G28.g, needs a bounded outcome with dropout, which conflicts with N6's g-formula and SNMM law) |
| 19 | Structural nested mean model | none | N6 |
| 20 | Parametric g-formula over time | none | N6 |
| 21 | Longitudinal survival and competing risks | longitudinal-survival | covered |
| 22 | Longitudinal repeated outcomes, `IPSI` | none | N5 |
| 23 | Longitudinal repeated outcomes, `SDR` | none | N5 |
| 24 | Longitudinal evidence at three to five decisions | sequential-offers (three weekly decisions) | covered |
| 25 | Longitudinal repeated outcomes (`LTMLE`) | none | N5 |
| 26 | Point-treatment survival | none (longitudinal-survival has two schedule decisions, not one baseline treatment held over the nodes) | N7 |
| 27 | Collaborative TMLE | collaborative-tmle | covered |
| 28 | DR-TMLE | none (tutorial retired in #348) | N2 |
| 29 | Adaptive-propensity IPTW | none | N2 |
| 30 | Cross-fitting and CV-TMLE | cross-fitting, and every cross-fitted page | covered |
| 31 | Targeting and fitting options | none (the `early_stopping=` hits are learner settings) | N2 shows `Targeting(step_bound=..., iterate="best")` |
| 32 | Inference, diagnostics, and sensitivity | every page (X86) | covered |
| extra | cluster-robust longitudinal variance, `cluster=` on `LongitudinalTreatment` (named by the roadmap entry) | none since the health longitudinal tutorial was deleted | N7, second analysis |

Sixteen families are covered today and sixteen are not (4, 7, 8, 10, 13, 14, 17, 19, 20, 22, 23,
25, 26, 28, 29, 31), plus the cluster-robust longitudinal variance. Pages also extend five covered
families (1, 3, 5) with a part no page shows. Item Z lands this table in
`docs/development/example-notebooks.md` as a contributor table, so X69 and later rows keep it
current.

## 2. The new pages

Seven pages, grouped by the reader's question. Each page answers one decision a data scientist
could bring. The main-path budget is 2,000 words; a page that carries two analyses may take 2,600
with `--budget 2600`, and says why in its review record.

Every configuration below printed `supported` in the review's probes (rev 1 and rev 2), with the
support row named.
Each page thread reruns that probe on its own law before writing prose (rule 3.2), because a label
reads the configuration and the law's shape (outcome type, node count, splitting), and a law change
can move it.

Stems are working names; a page thread may rename its stem before its first push.

### 2.1 N1 `population-impact` (health program)

Questions: how much better would 30-day transitions be if every eligible patient got the offer,
and what does current practice already achieve over offering no one? And how much of the offer's
effect remains when the patient's primary-care visit within 7 days is held fixed?

| part | families | API | support |
| --- | --- | --- | --- |
| current practice and the population gain | 4 | `NaturalCourseMean`, `PopulationAttributableRisk`, `PopulationAttributableFraction` | T26.binary, cross-fitted (page probe; T01.binary and T02.binary on complete data) |
| relative scales | 1 | `RiskRatio`, `OddsRatio` with the same method | T26.binary, cross-fitted (in sample with missing outcomes they read `experimental`) |
| the controlled direct effect with the 7-day visit held fixed | 5 | `ControlledDirectEffect` with `PointTreatment(intermediate=..., missingness=...)`, in sample | T30 |

The two PAR readings name their reference arm. PAR is E(Y) minus E(Y under a0)
(`point-treatment-tmle.md:85-90`). "How much better if everyone got the offer" is minus the PAR at
reference 1; "what current practice achieves over offering no one" is the PAR at reference 0. The
PAF reads each as a share.

The intermediate is a primary-care visit within 7 days of discharge, which patients in both arms
can have. The page holds it at one level, as the law's T30 reading supports, and reads the result as
the offer's effect that does not run through that visit. Completed navigator contacts are not used:
patients without the offer cannot complete one, so holding contacts at any level but zero has no
support in the comparison arm, and holding them at zero makes every fit print a `PositivityWarning`
about the other level (the re-review's probe: "50.0% of estimated P(Z = 1 | A, W) below the
nuisance bound 0.01"), which item U's warning scan would flag. The page says in plain words the two
added conditions: every kind of patient, offered or not, had a real chance of each visit outcome
(positivity for the intermediate), and no unrecorded factor drives both the visit and the
transition (exchangeability for the intermediate).

The only supported controlled-direct-effect configuration is T30: binary outcome, binary
intermediate, outcomes missing at random under a declared `missingness=` column, fitted in sample.
So N1's law has a binary top-box outcome, a binary intermediate and unreturned surveys under
missing at random, and the controlled direct effect is fitted in sample. The page's label probe
(`reviews/x68/population-impact/label-probe.md`) found that the ratios with missing outcomes read
`experimental` in sample, so the population parts are cross-fitted with ten folds (T26.binary). A complete-data controlled direct effect reads
`experimental`, and a cross-fitted fit with missing outcomes is refused; the page shows neither.
`make_missing_outcome_binary` and `make_cde` are the starting points; a new generator follows 3.4.
The evidence is the comparator-backed study `method-evidence/controlled-direct-effect-tmle.md`
(R `tmle` 2.1.1, binary intermediate, MAR outcomes, in sample). Its gap, stated on the page:
the study supplies exact nuisance predictions, so it does not check learned nuisance models.

The failure mode for the index: reporting the ATE when the manager asks for the gain over current
practice, which overstates it when current practice already reaches part of the patients who
benefit.

### 2.2 N2 `randomized-pilot` (health program)

Question: a pilot drew who got the offer at random, with a recorded chance that depended on
discharge risk. What did the offer do, and what does recording the chances buy?

| part | families | API | support |
| --- | --- | --- | --- |
| TMLE with the recorded chances | 3 | `PointTreatment(treatment_probabilities={0: "p0", 1: "p1"})` | T31, T32, in sample and cross-fitted |
| a doubly robust interval | 28 | `DRTMLEMethod` with the declared mechanism, in sample, with a regressor as `reduced_outcome_learner=` | D06 |
| a weighting-only estimate | 29 | `AdaptiveIPTWMethod` with the declared mechanism, cross-fitted | AI.known_arms.targeted |
| a bounded targeting step | 31 | `Targeting(step_bound=..., iterate="best")`, under "Go deeper" | T01.binary |

The splitting differs by estimator: DR-TMLE with a declared mechanism is supported in sample only,
adaptive IPTW with a declared mechanism cross-fitted only. TMLE is supported both ways, so the page
fits TMLE in sample beside DR-TMLE and cross-fitted beside adaptive IPTW, and says in one sentence
why the two pairs differ in splitting (each estimator's interval is checked in that form).

What recording the chances buys, in the reference's terms
(`point-treatment-tmle.md` "Known treatment mechanism", lines 1070-1078 on fa202b44): TMLE's
interval then holds for any outcome model, because the treatment model is right by construction. It
does not always give a narrower interval: when the outcome model is wrong, a correct parametric
model fitted to the same assignments can give a smaller true variance, and its reported standard
error is then conservative. The page says this and does not claim the declared chances always win.

DR-TMLE and adaptive IPTW: `docs/technical-reference/dr-tmle/index.md` ("What this solves") states
that in every case an analyst can name before a fit, the ordinary TMLE interval is valid or
conservative whenever the DR-TMLE interval is. The page shows the three estimates side by side,
says in one plain sentence that neither adds protection over TMLE once the chances are recorded,
and says when a reader would still pick each (adaptive IPTW: no outcome model at all; DR-TMLE: the
reference page's case table). It does not present either as a fix for a problem TMLE has. The
sentence "No tutorial covers DR-TMLE" changes in N2's PR to name this page and keep the same claim.

The failure mode for the index: replacing the recorded chances with a fitted treatment model when
both the treatment model and the outcome model can be wrong. The page shows it on TMLE only, with a
deliberately misspecified treatment model and a deliberately misspecified outcome model, beside the
fit that uses the recorded chances with the same misspecified outcome model, so the comparison
isolates the treatment model. Adaptive IPTW with an estimated mechanism reports no interval
(`.ci` raises), so the page never fits it that way.

`outcome_by_arm=`, `stopping=`, `patience=` and `treatment_adjustment=` read `experimental`
(`src/cleverly/estimators/_option_support.py`). They stay on their reference sections, which carry
code. Section 2.8.

### 2.3 N3 `treatment-rules` (health program)

Question: the office can offer navigation to only some patients. Who should get it, and what would
a rule learned from these data achieve? And what if capacity forces a lottery among the eligible?

| part | families | API | support |
| --- | --- | --- | --- |
| learn a rule and estimate its value | 8 | `LearnedRuleValue` with `CrossFitting(n_folds=5, fold_evaluation=True)` and the logistic outcome learner the gated study declares, n at least 2,000 | T24 |
| a known lottery | 7 | `Stochastic(..., density_kind="known")` in `RegimeMean` / `RegimeContrast`, in sample | T20 |

Reading constraints. The value is the average of the values of the fold-learned rules, not the
value of one final rule. The page uses a law that meets the limiting-rule condition and says the
condition in plain words. The evidence (`docs/user-guide/estimands.md:186-195`): the gated study
`learned-rule-cvtmle` covers 0.9465 and 0.9413 at two laws that meet the conditions; the boundary
study `learned-rule-cvtmle-boundary` covers 0.8938 (no effect for any unit) and 0.8948 (a weak
effect), so the interval can under-cover when the effect is zero or near zero for a share of
patients.

The failure mode: judging a rule by its fit on the rows that chose it. The page computes that naive
value outside `cleverly`, as the plain average of full-sample predictions under the rule learned on
the full sample, and says in one sentence why it has no valid interval. It does not pass that rule
to `Rule(..., rule_kind="known")`: the library would accept the false declaration and print
`supported`, because the label reads the configuration.

`refute` and every sensitivity analysis read `unavailable` on the learned-rule fit
(`estimands.md:238-240`). "Try to break the result" and "What if a confounder is missing?" run on
the lottery fit, and the conclusion says in one sentence that the rule's value has no such check.

### 2.4 N4 `schedules-and-intensity` (health program)

Question: two policy ideas for a program with several kinds of treatment. Raise the odds of the
more intensive contact schedules, and raise navigation intensity and the number of contacts
together.

| part | families | API | support |
| --- | --- | --- | --- |
| odds tilt over three schedules | 14 | `Incremental({level: factor, ...})` on a three-level treatment with a continuous score | T35.in_sample, T35.cross_fitted |
| a joint shift of two continuous components | 10 | a joint modified treatment policy over two doses with `ratio="classifier"` and a named classifier, in sample | T33.classifier |

The categorical tilt is supported only with a continuous outcome (a binary top-box outcome reads
`experimental`), so the first part reuses the three-schedule continuous-score law of
`msm-projections` (`make_multi_arm`). The tilt reads relative to current practice, per level.

The vector policy uses the classifier density-ratio route with its learner named in the page. The
review's density-route probe with a poor density learner gave an interval of about plus or minus
7,900, so the page does not use that route. The law carries a nonzero interaction between the two
doses, so the failure mode is visible: shifting each component alone and adding the two effects
misses the interaction. The page shows the support check for the joint shifted values; the thread names the call and
confirms that `check_policy_support` (or the joint policy's own check) accepts a joint policy
before the prose relies on it.

### 2.5 N5 `weekly-outcomes` (retailer program)

Question: the retailer counts full-price orders every week, not only at the end. What does each
offer policy do to the weekly order curve, and what would a policy that doubles each customer's
odds of getting an offer do?

| part | families | API | support |
| --- | --- | --- | --- |
| the weekly curve under static and dynamic policies | 25 | `LTMLE` with `Repeated(...)`, in sample | G27 |
| the same curve with SDR | 17, 23 | `SDRMethod`, cross-fitted | G38.cross_fitted |
| an odds-doubling policy over weeks | 13, 22 | `IPSIMethod` with `Repeated(...)`, cross-fitted or in sample | G37 |

The weekly outcome is binary (the customer placed a full-price order that week); a count would be
a continuous repeated outcome, which the SDR row calibrates only at n = 32,000 with `q_bounds`.
The weekly offer is binary (an offer sent or not), in a wide layout with one column per week, for
the whole page. Three-level offer nodes make `LTMLE` and `SDR` with `Repeated` read
`experimental`, and a `LongPanel` takes one outcome column, so the offers generator's layout cannot
carry a weekly outcome. The thread adds a retailer repeated-outcome generator under 3.4 (it may
start from `make_longitudinal_repeated`), with its own protocol helper beside `offers_protocol()`.

SDR reading: the repeated-SDR in-sample interval runs below nominal at n = 2,000, and the gated
in-sample cells use n = 32,000 (`method-evidence/repeated-outcome-sdr.md:406` on fa202b44). So the
page fits SDR cross-fitted and does not imply that SDR is generally worse than LTMLE. The LTMLE
in-sample size follows the G27 study's smallest rung.

The failure modes the page names: fitting each week while leaving earlier orders out of the
history that later offers respond to, and adding week-by-week intervals as if the weeks were
independent, when the fit reports a joint curve and band (`longitudinal-tmle.md:347`). The
repeated-outcome fit is, by construction, the end-of-study fit truncated after each week with the
earlier outcomes in the history (`longitudinal-tmle.md:330-341`), so the page does not call
week-by-week reading itself the mistake.

`IPWMethod` refuses a `Repeated` outcome (X71); family 18 is covered by sequential-offers.

### 2.6 N6 `model-based-over-time` (health program, three decisions)

Question: three navigation decisions after discharge (for example at discharge, day 10 and day
20), and a continuous 30-day score. What do "always offer" and "never offer" give when the whole
process is modelled, and what does each decision add?

One law serves the page: three binary decisions, a continuous outcome, no dropout, GLM learners.
The review's probe printed `supported` on such a law for both parts. The longitudinal MSM
(three nodes read `experimental`) and `IPWMethod` (G28.g needs dropout and a bounded outcome) are
not on this page; families 15 and 18 are covered elsewhere (section 1).

| part | families | API | support |
| --- | --- | --- | --- |
| forward simulation of each plan | 20 | `ParametricGFormulaMethod`, in sample, `GLM(family="gaussian")` for the outcome | G29.g2_g5 |
| the effect of each decision | 19 | `snmm()` / `StructuralNestedMean`, cross-fitted, `n_folds=5`, blip features on baseline covariates and earlier treatments | G42.three_nodes |

Readings. The g-formula answer is only as right as every model of the process, and its interval
carries the Monte Carlo error (`docs/user-guide/longitudinal.md:933-937`); under common random
numbers that share is near zero for a contrast, so the page reads it on the plan levels. The page
shows a deliberately wrong process model, and says that it still prints `supported` because the
label reads the configuration, not whether the model is right. The SNMM reports `ey_regimen` and
`ate_regimen` for static plans and `check_model()` refits LTMLE on the same rows and folds
(`longitudinal.md:861-881`); the page compares those keys and uses `check_model()` as its model
check. A blip feature that reads a time-varying covariate reports blips only and refuses levels
(G42.covariate_feature), so the blips use baseline features and earlier treatments.

The page links both technical entries (`parametric-gformula.md`, `structural-dynamic-effects.md`),
and each links back, as sequential-offers serves two entries.

### 2.7 N7 `discharge-to-readmission` (health program)

Question: the offer happens once, at discharge. How does it change the chance of readmission by
day 30, 60 and 90, when some patients leave follow-up? And when patients share navigator teams,
how wide is the honest interval for the effect of the discharge offer plus a day-30 follow-up call?

| part | families | API | support |
| --- | --- | --- | --- |
| arm risks and their difference over a time grid | 26 | `TimeToEvent(time=..., event=..., treatment=..., grid=...)`, unclustered, in sample | G14 |
| team-robust intervals on a two-decision design | extra | `LongitudinalTreatment(cluster=...)`, end-of-study binary readmission by day 90, cross-fitted, at least 40 teams | G05.cross_fitted |

`TimeToEvent(cluster=...)` reads `experimental` at every cluster count, so the cluster lesson uses
`LongitudinalTreatment`, which the roadmap names. The team-count rule for a longitudinal fit
(`longitudinal-tmle.md:1713`, `:1743`; `inference.md:316-322`): 3 to 19 clusters report no Wald
interval, 20 to 39 use a t reference with J minus 2 degrees of freedom, and bands need 40 or more.
The page uses at least 40 teams, so it shows the normal reference and needs no t reading; if the
runtime budget forces 20 to 39, the page reads the t reference in plain words (G07). The failure
mode: treating teammates as independent, shown by the narrower interval of the same fit without
`cluster=`.

The two-decision law includes loss to follow-up, declared as censoring: the clustered fit read
`supported` (G05.cross_fitted, 40 teams) only with censoring declared, and complete data read
`experimental`. A readmission before the day-30 call enters the second decision's history, and the
page states how death before day 90 counts (the law has no deaths, or a composite outcome, as the
program's design table allows).

Data: `cleverly.datasets.survival_point` for the first part; a two-decision clustered generator for
the second (`make_clustered` and `datasets/longitudinal.py:_shared_within_clusters` are the
starting points), under 3.4.

### 2.8 Options not shown

Family 31 is covered by N2's `Targeting(step_bound=..., iterate="best")`. `stopping=`,
`outcome_by_arm=`, `patience=` and `treatment_adjustment=` read `experimental` and stay on their
reference sections (`point-treatment-tmle.md`, `collaborative-tmle.md`), which carry code. The
inventory row says so.

## 3. Rules for every page

### 3.1 Writing and outline

Each page is a new data-scientist page under `docs/development/writing-for-readers.md` and follows
the outline of `docs/development/example-notebooks.md` "The page outline". A section the method
cannot run is left out, and the conclusion says in one sentence which check the page could not run
and why. No refusal is shown as a lesson.

The sensitivity analysis is the one `example-notebooks.md` "Sensitivity analysis for each kind of
fit" names for the fit. A family the table does not list gets the nearest applicable analysis or
none, with the reason in the review record.

### 3.2 Labels, code and runtime

- Before building prose, the page thread runs a label probe for every part on its own law and
  records each fit's printed support label and row in the page's review record. The main estimate
  of every part prints `supported`. A part that cannot is redesigned, or moved with a plans change.
- Explicit, cheap learners; linear and logistic where the lesson allows; every seed set; `n_jobs=1`.
- Non-refit cells under 60 seconds with `scripts/execute_notebook.py`.
- Refit cells under 2 minutes in total per page, so the seven pages add at most 14 minutes to the
  slow CI job (45-minute limit; the longest notebook took 3 minutes on 2026-10-23). A page that
  needs more records why, and item Z checks the job total.
- Sample sizes as small as the lesson allows, and at least the smallest rung of the registered
  study that the page cites for that configuration.

### 3.3 Evidence

"How we know the method works" names the registered study that checks the method, the conditions
it covers, and what it does not cover, as `example-notebooks.md` "How we know the method works"
says. Every number quoted is read from the method-evidence page or artifact, never from the page's
own draw. Pending R comparators are named as pending.

### 3.4 Data generators

Prefer an existing generator, renamed to program columns with the mapping that
`example-notebooks.md` "The data step" gives. A new generator goes in its own module under
`src/cleverly/datasets/`, returns exact truths computed by quadrature or enumeration, and gets a
unit test that checks each truth against a large Monte Carlo draw at a tolerance justified by its
standard error. The page's protocol starts from `navigation_protocol()`,
`longitudinal_navigation_protocol()` or `offers_protocol()` with `dataclasses.replace`, or a new
helper beside them in the generator's module.

Generators touch two shared files: the sorted imports and `__all__` of
`src/cleverly/datasets/__init__.py`, and the table of `docs/api/datasets.md`. Pages merge in the
order they finish; each brings in main and resolves its one-line additions just before it merges.

### 3.5 Tests

Per page: the callback module `tests/unit/tutorial_semantics/<module>.py` with `check`,
`check_refits`, and (after item P0) its own refit-cell pin `REFIT_CELLS`; the narrated-decimal and
link tests. The callback asserts each claim the prose makes about the output (direction, whether an
interval holds the truth where the prose says so, label values), not a statistical guarantee.

Local checks before the PR (cloud rule: targeted only): `pytest -q
tests/unit/test_documentation_runtime.py -k <stem>`, the same with `-m slow`, the generator's unit
test, `tests/unit/test_documentation_links.py`, `python -m tests.prose` with the ledger update,
ruff, mypy on changed source, and `nox -s docs`. CI runs the full suite.

### 3.6 Reader review

The full reader review of `writing-for-readers.md` "The reader review": mechanical report, answer
key with Q7 approved by the accuracy reviewer before round 1, persona rounds with a fresh Opus
medium reviewer each round until the pass criteria hold, and an Opus medium accuracy review with
repository access. Records go to `reviews/x68/<stem>/` in the plans repo. A new page has no
"before" claims, so the claim ledger lists every scientific claim of the page with its source.

### 3.7 Shared files, index and cross-links

A page PR edits its notebook, its callback module, its generator module, its own sections of
technical-reference pages, and the one-line generator additions of 3.4. It edits no shared header,
footer or table row on a technical-reference page, so several page PRs can edit `point-treatment-tmle.md`
(N1, N2, N3, N4) and `longitudinal-tmle.md` (N5, N7) without conflict.

It does not edit `docs/examples/index.md`. It sets `"orphan": true` in the notebook's top-level
metadata, so the `-W` docs build accepts a page outside every toctree (the review built a scratch
project with myst-nb 1.4.0 and Sphinx 8.2.3: with the flag it built clean; without it, it warned
`toc.not_included`). The page PR adds the links between the page and its technical entry in both
directions, and edits sentences on the entry that say no tutorial exists. Item Z adds the index
rows and toctree captions, removes the orphan flags, and updates the count sentences in
`docs/examples/index.md` and `docs/README.md` "The examples contract".

Each page PR brings in main and reruns ruff and `python -m tests.prose --update` just before it
merges, as `example-notebooks.md` "Own one notebook" asks.

## 4. Existing notebooks (the roadmap's "update" task)

X88 rewrote all ten notebooks between 2026-10-23 and 2026-10-24 with accuracy reviews against the
code, so the update task reduces to what changed after them: X83 (DR-TMLE reduced regressions; no
notebook fits DR-TMLE) and X89's summaries. X89 T6 re-executes each notebook whose output changed.
Item U runs after both T6 and N1 to N7 have merged:

| check | how |
| --- | --- |
| each notebook executes on main | `scripts/execute_notebook.py` per notebook, and the fast and slow runtime tests by stem |
| no warning or deprecation in stored outputs | scan stored outputs for `Warning`, `Deprecat` and `FutureWarning`; fix the cell, not the filter |
| each claim the code no longer supports | diff `src/` from each notebook's recorded execution commit to main; read the prose claims tied to any changed seam |
| each stored summary matches the library | re-execute any notebook whose stored output differs from a fresh execution, including X68 pages that merged before T6 (the execution stamp does not detect a library change) |
| the inventory still holds | rerun the section 1 survey |

## 5. Items and order

| item | what | model | starts after |
| --- | --- | --- | --- |
| P | this plan, Opus medium review, remediation, plans PR | Opus medium | none |
| P0 | prep PR in cleverly-tmle: move each notebook's refit-cell pin from `EXPECTED_REFIT_CELLS` in `tests/unit/test_documentation_runtime.py` into its own callback module as `REFIT_CELLS`; the pin test reads it through `callback_module(stem)`, and a notebook module without `REFIT_CELLS` fails the test (no empty default). Update the refit-cell rows of `example-notebooks.md` (near lines 51 and 62) and the `tutorial_semantics` package docstring's convention paragraph. Behaviour unchanged; the ten pins move as they are. Word budgets stay in the script: a page that needs 2,600 words records `--budget 2600` and its reason in its review record | Opus medium, this thread | P merged; Eric's OK (shared test infrastructure) |
| N1 to N7 | one thread and one cleverly-tmle PR per page: label probe, law, write, test, reader review, implementation review, merge on green | Opus medium writes (law design and reading are judgment work) and reviews; Sonnet medium may run mechanical re-execution | P0 merged. At most four page threads at once: N1, N2, N5, N7 first (most families, and the entries with no tutorial); N3, N4, N6 as threads free up |
| U | section 4 | Sonnet medium; Opus medium review of any claim fix | X89 T6 and N1 to N7 merged |
| Z | index rows and captions, orphan flags off, contract counts, the inventory table in `example-notebooks.md`, the slow-job total, a cross-page check of the seven new "At a glance" cells and headings for template sameness (X88 (z) practice) | Opus medium | N1 to N7 merged |

X69 starts after Z merges.

## 6. Composition with X89

Page threads write `print(result.summary())` and read structured parts, as the X88 pages do. Each
page thread merges main before its final execution, so its stored outputs match main at merge. A
page's callback reads structured fields, not summary strings. When a page merges, this thread
sends the X89 thread its stem, so T6 re-executes it, and asks T6 not to replace a hand-built print
on an X68 page without telling that page's owner. Item U catches any page T6 missed.

## 7. Acceptance

- The inventory shows a page for each of the 32 families and the cluster-robust longitudinal
  variance, with section 2.8's options note.
- Each new page's main estimates print `supported`; each page's review record holds its label
  probe.
- Every notebook, old and new, executes in the documentation build, and the fast and slow runtime
  tests pass by stem. The slow CI job stays under its limit, with the total recorded by item Z.
- Each new page passed the reader review and an accuracy review, recorded in `reviews/x68/`.
- Each new page and its technical entry link to each other, and the index lists every page.

## 8. Open questions

| question | default |
| --- | --- |
| Q1. Seven new pages, or fewer longer pages? | seven. Fewer pages break the 2,000-word main path or mix unrelated questions, which the reader review fails |
| Q2. Is a DR-TMLE example honest when the reference page says TMLE's interval is valid whenever DR-TMLE's is? | yes, as N2 frames it: normal use beside TMLE under a known mechanism, saying it adds no protection there |
| Q3. P0 edits shared test infrastructure | asks Eric once; without it, page PRs add pin entries and resolve the two collision pairs (N2 with N4, N3 with N5) by bringing in main before merge |

## 9. Review remediation (rev 2)

| finding | change |
| --- | --- |
| B1 N7 cluster variance | 2.7: cluster lesson on a cross-fitted two-decision `LongitudinalTreatment` with at least 40 teams (G05); `TimeToEvent` part unclustered, in sample (G14); team-count rule replaced by the longitudinal rule |
| B2 N1 controlled direct effect | 2.1: Z = 0 (no completed contact) or an intermediate both arms reach; T30 law (binary outcome and intermediate, MAR outcomes, in sample); positivity and exchangeability for the intermediate stated; evidence study named |
| B3 N2 failure mode | 2.2: failure mode is replacing recorded chances when both models can be wrong, on TMLE only; what the chances buy restated per `point-treatment-tmle.md:1070-1078`; no estimated-mechanism adaptive IPTW |
| M1 N5 parts | 2.5: binary weekly offers in a wide layout; LTMLE in sample, SDR cross-fitted, IPSI; IPW moved to N6 |
| M2 N5 failure mode | 2.5: the two named mistakes; the truncation construction stated |
| M3 N6 law | 2.6: one health law, three binary decisions, continuous complete outcome, GLM; labels per part |
| M4 N2 splitting and family 31 | 2.2: in-sample DR-TMLE, cross-fitted adaptive IPTW, TMLE both ways; family 31 by `step_bound=` with `iterate="best"`; `outcome_by_arm=` dropped; 2.8 |
| M5 N3 and N4 configurations | 2.3 and 2.4: splitting, continuous outcome for the categorical tilt, classifier ratio route, nonzero interaction |
| M6 N3 naive value | 2.3: naive value computed outside the library; refutation and sensitivity on the lottery fit |
| M7 conflicts | item P0 moves the refit pins and budgets into each callback module; 3.4 merge order for generators; 3.7 bring-in-main rule; `:hidden:` fallback dropped |
| m1 ATC | inventory row 2 |
| m2 counts | section 1 count sentence |
| m3 learned-rule numbers | 2.3 |
| m4 SDR reading | 2.5 |
| m5 g-formula reading | 2.6 |
| m6 SNMM comparison | 2.6 |
| m7 PAR references | 2.1 |
| m8 slow-job budget | 3.2 (2 minutes per page), item Z total |
| m9 word budget file | item P0 |
| m10 X89 sequencing | section 6 and item U start condition |
| m11 acceptance | 3.2 label probe; section 7 |

## 10. Re-review remediation (rev 2.1)

| finding | change |
| --- | --- |
| R1 N6 IPW and longitudinal MSM still experimental | both dropped from N6; inventory rows 15 and 18 say why; the families stay covered by msm-projections and sequential-offers |
| R2 N7 dropout | 2.7: loss to follow-up declared; readmission before the call in the history; death handling stated |
| R3 N1 positivity warning | 2.1: the 7-day primary-care visit is the intermediate; the evidence gap sentence added |
| R4 refit-pin details | P0: no empty default; doc rows and docstring updated |
| R5 word budgets | dropped from P0; `--budget` in the review record |
| R6 N2 comparison | 2.2: the same misspecified outcome model in both fits |
| R7 N5 outcome | 2.5: binary weekly order |
| R8 merge order | 3.4: order of finishing, bring in main |
| R9 text fixes | section 2 intro; N6 table; N4 support-check call |

