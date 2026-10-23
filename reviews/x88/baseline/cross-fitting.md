# X88 (0b) baseline: cross-fitting.ipynb

- Page: cleverly-tmle main b20827c6, `docs/examples/cross-fitting.ipynb`, before any X88 rewrite.
- Mechanical report: `python scripts/render_for_reader_review.py docs/examples/cross-fitting.ipynb`
  (guide `docs/development/writing-for-readers.md`, "The mechanical report").
- Persona review: one fresh Opus 5.5 medium reviewer, isolated (it read only the rendered reader's
  view and a packet with the data-scientist card, the tells table, and the persona prompt from the
  guide, plus two baseline additions: say whether each flag sits in prose, code, or output, and
  group repeated instances). Its text follows verbatim, unedited.
- Baseline Q7 (set by (0b) for this round; not an approved key). The owning thread writes its own
  key, claim ledger, and Q7 before its first persona round, as the guide says.
  > Why does the page predict each patient's outcome and treatment with models trained without that patient, and what changes in the analysis when patients share a navigator team?
- Quiz answers below are the persona's own and are not graded; grading needs the owner's key.
- Library-output flags are collected, with a recommendation each, in
  [`../library-output.md`](../library-output.md).

## Mechanical report

Gated measures: FAIL: repeated bold opener, step numbers, main-path words.

| measure | value | pass |
| --- | --- | --- |
| repeated bold openers | 1 | no |
| step numbers | 59 | no |
| main-path words | 5481 of 2000 | no |
| dropdowns | 0 | reviewed |
| tables with fewer than three rows | 2 | needs a reason |
| "on this draw" | 5 | judged as a tell |
| "X, not Y" | 5 | judged as a tell |

## Bold openers

| label | uses | cells |
| --- | --- | --- |
| What this output tells you. | 16 | setup-reading, data-reading, protocol-reading, identify-reading, estimate-reading, failure-mode-reading, team-clusters-reading, repeated-folds-reading, assessment-reading, 23c93e87, 71659ec2, dc7bd9d7, sensitivity-reading, 416596d8, 5d478c62, 2cc94633 |
| Random common cause. | 1 | 23c93e87 |
| Subset. | 1 | 23c93e87 |
| Limits. | 1 | affef4ed |

## Step numbers

- title: to teach. A real program has no truth. Steps 2 to 6 use a law with no teams, which iso
- title: h no teams, which isolates one problem. Step 7 uses a second law with teams. ## The c
- title: . Their outcomes are then dependent, so Step 7 makes the team the independent unit \| \|
- title: ding assumption. Data cannot verify it. Step 10 measures how strong a violation must be
- title: t it leaves unsolved \| why this method, Steps 5 and 6 \| \| which unit is independent whe
- title: t when patients share navigator teams \| Step 7 \| \| how to report an estimate that depe
- title: e that depends on a random fold split \| Step 8 \| \| what the diagnostics, the refits an
- title: itivity analysis can and cannot check \| Steps 9 to 11 \|
- plan: ct in one team \| it describes one team. Step 7 shows that teams differ \| The four ass
- plan: of $A$ given $W$ \| scientific judgment. Step 11 measures sensitivity to a violation \| \|
- plan: chance of each arm \| the data, in part. Step 9 describes the fitted propensity model,
- plan: totals in the variance \| enough teams. Step 7 states the rule \| No outcome is missin
- setup-heading: ## Step 1: set up Every fit below passes its lea
- data-heading: ## Step 2: the data `navigation_data` draws the
- data-reading: the support belongs to the instrument. Step 5 declares it \| \| the law draws each pati
- data-reading: h patient independently, with no team \| Steps 5 and 6 isolate the data-reuse problem. S
- data-reading: 5 and 6 isolate the data-reuse problem. Step 7 uses a second law with teams \| The tru
- protocol-heading: ## Step 3: write the protocol This page asks the
- protocol-reading: l` has no field for that dependence, so Step 7 declares it through the design's `clust
- identify-heading: ## Step 4: design and identification The design
- estimate-heading: ## Step 5: estimate with cross-fitting \| setting
- estimate-reading: , $5 / (\sqrt{n} \ln n)$ at $n = 3000$. Step 9 shows that no unit reaches it. The est
- estimate-reading: he true ATE of 0.163 on this draw. The Step 2 law draws patients independently, so th
- estimate-reading: nterval treats patients as independent. Step 7 shows the declaration that a program wi
- failure-mode-heading: ## Step 6: compare with in-sample nuisance fits
- failure-mode-heading: - \| --- \| --- \| \| estimand \| the ATE of Step 4 \| the same ATE \| \| what the interval ne
- team-clusters-heading: ## Step 7: declare navigator teams The program h
- team-clusters-heading: nce in this teaching law. It is not the Step 2 ATE on the score. In this law, the team
- repeated-folds-heading: ## Step 8: the fold draw The fold split is rando
- repeated-folds-reading: a standard error of 0.0055. The single Step 5 draw had a standard error of 0.005444.
- assessment-heading: ## Step 9: diagnostics The assessment of the Ste
- assessment-heading: p 9: diagnostics The assessment of the Step 5 fit lists the checks that ran and the r
- assessment-heading: support detail of the in-sample fit of Step 6.
- 1aa01f74: ## Step 10: refutation, what a refit can show `re
- 1aa01f74: on_cause` with `seed_spread=True` \| the Step 5 cross-fitted fit \| how far the estimate
- 1aa01f74: old draw gives alone \| \| `subset` \| the Step 5 fit \| whether refits on 70% of the pati
- 1aa01f74: design generated outcome, bounded \| the Step 5 fit \| whether the estimator recovers a
- 1aa01f74: \| \| clustered plasmode, 400 draws \| the Step 7 team fit \| the same question, on whole
- affef4ed: ** `bootstrap_stability` applies to the Step 8 repeated fit. It resamples patients wit
- affef4ed: . - The placebo needs no more than the Step 5 fit, but it asks about the estimator an
- affef4ed: nmeasured-confounding assumption, which Step 11 probes.
- sensitivity-heading: ## Step 11: sensitivity to unmeasured confounding
- sensitivity-reading: the fitted propensity has an error, and Step 9 shows that it misses part of the tail.
- 5d478c62: output tells you.** The repeated fit of Step 8 has three fold draws, so the report com
- 5d478c62: it is 0.3925. The single-draw values of Step 5 and the cell above are 0.419 and 0.398.
- 5d478c62: to the first decimal, as the spread of Step 8 suggests. The report states no verdict
- method-evidence: aw of the study \| \| --- \| --- \| --- \| \| Steps 5 and 6, cross-fitted and in-sample fits
- method-evidence: int-treatment-cv-tmle.md) \| this page's Step 2 law \| \| Step 7, navigator teams \| [Clus
- method-evidence: v-tmle.md) \| this page's Step 2 law \| \| Step 7, navigator teams \| [Clustered point-tre
- method-evidence: tered-point-treatment-cv-tmle.md) \| the Step 7 team law \| No registered study uses th
- method-evidence: f this page. The refutation readings of Step 10 are descriptive. The [point-treatment r
- interpret: -- \| \| what the estimate means \| in the Step 2 law, the estimated effect of an offer t
- interpret: dependent, which holds only because the Step 2 law has no teams \| \| with teams \| the p
- interpret: mary analysis must declare them. In the Step 7 law, the team-level interval of the top
- interpret: (#method-evidence), the review probe of Steps 5 and 6, the diagnostics of Step 9, the r
- interpret: be of Steps 5 and 6, the diagnostics of Step 9, the refutation readings of Step 10, an
- interpret: s of Step 9, the refutation readings of Step 10, and the sensitivity analysis of Step 1
- interpret: tep 10, and the sensitivity analysis of Step 11 \| \| assumptions that stay unverified \|
- interpret: every patient or team benefits. In the Step 7 law, about 46% of teams have a negative

## Dropdowns

None.

## First use of each library word

| term | cell | context |
| --- | --- | --- |
| CV-TMLE | title | # CV-TMLE: flexible learners and navigator teams |
| estimand | title | \| the offer can change the score \| the estimand measures this effect \| \| $U \to Y$, and |
| protocol | title | le would remove part of the effect. The protocol uses the score regardless of readmissio |
| identify | title | confounder, so adjustment for $W$ still identifies the effect. With this arrow, $U$ would |
| cross-fitting | title | mand \| \| whether flexible learners need cross-fitting, and what it leaves unsolved \| why this |
| folds | title | rt an estimate that depends on a random fold split \| Step 8 \| \| what the diagnostics |
| sensitivity analysis | title | hat the diagnostics, the refits and the sensitivity analysis can and cannot check \| Steps 9 to 11 \| |
| nuisance | plan | teractions \| flexible learners for both nuisances \| the product of the two nuisance error |
| targeting | plan | int-treatment-tmle.md) defines both \| \| targeting \| a small update to the outcome model, |
| influence curve | plan | r its rows train on the other parts \| \| influence curve \| how much each row moves the estimate. |
| positivity | plan | measures sensitivity to a violation \| \| positivity \| every kind of patient has a nonzero c |
| q_bounds | plan | between 0 and 1 \| the declared support `q_bounds=(0.0, 1.0)` \| a cross-fitted continuous |
| ATE | plan | stimand \| the average treatment effect (ATE), $\psi = E[Y^1] - E[Y^0]$ \| An estima |
| design | protocol-heading | asks the question of the [shared study design](index.md#the-shared-study-design). It |
| fingerprint | protocol-reading | **What this output tells you.** The fingerprint is `623fc2c240615d26`. The [point-treat |
| L0, L1, L2 | estimate-heading | Depth 2, a small learning rate, and an L2 penalty keep the fitted propensities fr |
| truncation | estimate-reading | date on all rows. The line `propensity truncated to [0.0114, 0.9886]` gives the default |
| registered study | estimate-reading | on of the estimates. The probe is not a registered study. |
| review probe | estimate-reading | ion that a program with teams needs. A review probe, `reviews/notebook-review/probes/cross- |
| method evidence | failure-mode-reading | d CV-TMLE study](../technical-reference/method-evidence/stacked-point-treatment-cv-tmle.md#theo |
| refute | 1aa01f74 | ## Step 10: refutation, what a refit can show `refute` refits |
| random_common_cause | 1aa01f74 | \| what it asks \| \| --- \| --- \| --- \| \| `random_common_cause` with `seed_spread=True` \| the Step 5 c |
| subset | 1aa01f74 | t that a new fold draw gives alone \| \| `subset` \| the Step 5 fit \| whether refits on 7 |
| plasmode | 1aa01f74 | covariates and treatments \| \| clustered plasmode, 400 draws \| the Step 7 team fit \| the |
| generated outcome | 1aa01f74 | standard error predicts \| \| held-design generated outcome, bounded \| the Step 5 fit \| whether the |
| verdict | 23c93e87 | tput tells you.** Neither test prints a verdict. The registry calibrates the subset rul |
| registry | 23c93e87 | u.** Neither test prints a verdict. The registry calibrates the subset rule on fits of o |
| placebo | affef4ed | and each has a stated condition. - The placebo needs no more than the Step 5 fit, but |
| double robustness | sensitivity-heading | `truth.py`). The code uses the default doubly robust estimate of $\nu^2$ and the default str |
| robustness value | sensitivity-heading | ts align. `rho=1` is the worst case \| \| robustness value \| the equal `cf_y` and `cf_d` that move |
| cf_y, cf_d | sensitivity-heading | term \| plain meaning \| \| --- \| --- \| \| `cf_y` \| the share of the remaining outcome v |
| nu squared | sensitivity-heading | point estimate to zero at `rho=1` \| \| $\nu^2$ \| the second moment of the Riesz repre |
| Riesz representer | sensitivity-heading | explains \| \| `cf_d` \| the share of the Riesz representer's second moment that only t |
| benchmark | sensitivity-reading | mitted-variable-bounds-robustness-value-benchmark-and-contours) section defines each quan |
| E-value | 416596d8 | **What this output tells you.** The E-value for the point estimate is 3.092, and 2. |

## Tables in prose

| cell | rows | columns |
| --- | --- | --- |
| title | 6 | 2 |
| title | 6 | 3 |
| title | 5 | 2 |
| plan | 4 | 2 |
| plan | 3 | 2 |
| plan | 4 | 3 |
| plan | 6 | 3 |
| plan | 5 | 2 |
| data-reading | 4 | 2 |
| estimate-heading | 5 | 3 |
| failure-mode-heading | 2 | 3 |
| failure-mode-reading | 3 | 3 |
| team-clusters-heading | 3 | 3 |
| team-clusters-reading | 4 | 2 |
| assessment-reading | 4 | 2 |
| 1aa01f74 | 4 | 3 |
| sensitivity-heading | 5 | 2 |
| method-evidence | 2 | 3 |
| interpret | 7 | 2 |

## Persona review (verbatim)


Reviewer persona: data scientist with five years of experience (pandas, scikit-learn, regression,
CV, CIs, p-values), no formal causal inference, never used cleverly, has to explain an effect
estimate to a manager by tomorrow.

Overall: I could not get the answer before the code. The page has no "At a glance". The number I
would give my manager appears only in the "Interpret the result" table at the very end, and it is
for synthetic data. Most of the page argues about proof conditions, internal registries and
"review probes". Between those parts sit huge library outputs that the readings either restate
digit by digit or do not read at all.

---

## Flags

### Blocking (most important first)

**B1. No answer up front, and the final answer is not in plain words.**
- Cells: title, plan, interpret.
- Quoted: there is no "At a glance" section. The answer first appears in interpret: "the estimated effect of an offer to every eligible discharge is 0.15731 of the maximum score".
- Class: blocking. Where: prose.
- I read about 1,200 lines before I learned what to tell my manager. The final table also gives two answers (the score ATE from the no-team data, and the top-box risk difference from the team data) and does not say which one the program would report.

**B2. The title and the method are never named in plain words.**
- Cells: title ("# CV-TMLE: flexible learners and navigator teams"), plan ("point-treatment TMLE", "cross-fitting, which is CV-TMLE"), estimate output ("Targeted maximum likelihood estimation", "stacked CV-TMLE (Levy)").
- Class: blocking. Where: prose (title, plan) and output (estimate).
- TMLE is never expanded or described in plain terms in the prose, and CV-TMLE is only equated with "cross-fitting". "Point-treatment", "stacked" and "(Levy)" are never explained.

**B3. Library and field vocabulary is used without a plain meaning.**
- Cells: title, plan, data-reading, protocol-heading, protocol-reading, identify-heading, identify-reading, estimate-heading, estimate-reading, 23c93e87, 71659ec2, 5d478c62, method-evidence.
- Quoted: "each law has a known true effect", "Steps 2 to 6 use a law with no teams" (title); "the support belongs to the instrument" (data-reading); "write the protocol", "fingerprint" (protocol cells); "design and identification", "study.identify(...)", "required nuisances" (identify); "targeting", "outer fold", "influence curve" (plan); "A review probe" (estimate-reading and later); "The registry calibrates" (23c93e87); "no registry row covers this fit" (5d478c62); "registered study" (failure-mode-reading, method-evidence).
- Class: blocking. Where: prose, plus code (`identify`) and output (`required nuisances`).
- "Law" is the worst one. It appears on almost every cell, and I had to guess that it means "the simulated data-generating process". "Nuisance", "targeting" and "influence curve" do have a glossary in plan, but the glossary sits after the words are first used, and its definitions use more jargon ("first-order bias", "weighted by the treatment model"). "Protocol" and "fingerprint" get no meaning, and neither does what a reader gains from them. "Review probe", "registry" and "registered study" are project internals.

**B4. The case for cross-fitting rests on proof jargon (affects Q7).**
- Cell: plan ("Why this method").
- Quoted: "the product of the two nuisance errors must shrink faster than $1/\sqrt{n}$"; "flexible learners can fail the complexity condition of in-sample proofs"; "An interval proof that reuses observations controls an empirical-process term with a complexity condition, such as a Donsker condition."
- Class: blocking. Where: prose.
- The plain reason, that overfitted models make the standard error too small and the interval too narrow, arrives only in failure-mode-heading (Step 6). The plan cell should lead with it.

**B5. The rest of the plan cell is a wall of undefined terms.**
- Cells: plan, title.
- Quoted: "A stochastic or shift intervention would answer a different policy question"; "the page fits no marginal structural model"; "missing-outcome method"; "Longitudinal and survival methods do not apply"; "back-door path"; "effect modifier"; "identifies the effect"; "censoring node"; "Riesz representer" (sensitivity-heading); "first-order bias" (plan glossary).
- Class: blocking. Where: prose.
- Telling me what the page does *not* use, in terms I don't know, costs reading time and gives me nothing.

**B6. Notation is used without plain words.**
- Cells: title, plan.
- Quoted: "$\psi = E_W[\bar Q(1, W) - \bar Q(0, W)]$, where $\bar Q(a, W) = E[Y \mid A = a, W]$"; "$g(W) = P(A = 1 \mid W)$"; "$Y^a$ is independent of $A$ given $W$".
- Class: blocking. Where: prose.
- $\bar Q$ and $g$ come back in later readings (Steps 9 and 11). The plain names, "outcome model" and "propensity / treatment model", appear only in passing.

**B7. `q_bounds` / "declared support": the purpose is unclear, and I can't tell what to set for my data.**
- Cells: data-reading, estimate-heading, estimate.
- Quoted: "the support belongs to the instrument. Step 5 declares it"; "`Targeting(q_bounds=(0.0, 1.0))` | the declared score support | fixes the outcome scale before any fold is drawn"; "Without it, the outcome scale would come from all observed scores. Each fold's model would then use a scale that the held-out rows helped set. `cleverly` refuses that fit."
- Class: blocking. Where: prose and code.
- I don't know what "outcome scale" means, or what to put if my outcome is unbounded (revenue, length of stay). Is this required for any continuous outcome? Step 7 says a binary outcome "needs no declaration", but the page never says what to do for a continuous outcome with no natural bounds.

**B8. The estimate output has no guide to which lines matter.**
- Cells: estimate (output), estimate-reading.
- Quoted (output): "outcome family: gaussian; fluctuation: logistic (iterative)"; "stacked CV-TMLE (Levy): nuisances cross-fitted over 5 folds; targeting: pooled"; "propensity truncated to [0.0114, 0.9886]; ATT/ATC to [0.025, 0.975]"; "data e25f7a021cacfaa6 | folds c7f4eafaaf319249"; the column header "psi".
- Quoted (reading): "The construction line reads ... The fit cross-fits both nuisances and then fits one targeting update on all rows."; "$5 / (\sqrt{n} \ln n)$".
- Class: blocking. Where: output (and prose for the reading).
- The reading spends its first two paragraphs on the construction line and the truncation formula. It never says "psi is the estimated effect" or what "fluctuation", "pooled", "ATT/ATC" or the two hashes mean. The answer row is the last line of a 15-line header.

**B9. I can't tell which lines to change for my own data.**
- Cells: data, protocol, identify, estimate, failure-mode, team-clusters.
- Quoted: `frame, truth = navigation_data(n=3_000, seed=34)`; `protocol = navigation_protocol()`; `adjustment=("discharge_risk", ...)`; the helpers `summary_line`, `side_by_side`, `folds_spanned`; the `team_frame.rename(...)` block.
- Class: blocking. Where: code.
- The page never says "replace this frame with yours" or how to build a protocol for my study (Step 3 uses a prebuilt one, "unchanged"). Display helpers are mixed into the analysis cells, so I can't tell which code is analysis and which is page plumbing. `truth` exists only for synthetic data, and the page never says to drop it.

**B10. Step 7 switches to a different dataset without warning.**
- Cells: team-clusters-heading, team-clusters, team-clusters-reading.
- Quoted: "`make_clustered` draws a second synthetic law with this structure. It has its own two covariates, `team_law_w1` and `team_law_w2`, and a binary outcome ... It is not the Step 2 ATE on the score."; "The fitted $\bar Q$ is misspecified ... The estimate therefore relies on the correct propensity model."
- Class: blocking. Where: prose and code.
- In a real program, the team data and the score data are the same data. Here the team step uses unrelated columns and a different outcome, so I can't carry the lesson back to the main estimate. "Top-box" and "risk difference" are not explained. "Relies on the correct propensity model" assumes I know that the method stays valid when only one of the two models is right; the page never says so.

**B11. The graph table contradicts the team sensitivity reading.**
- Cells: title (graph table), 2cc94633.
- Quoted: "no $U \to A$ ... $U$ is not a confounder" versus "so the stress acts at the level where the teams confound."
- Class: blocking. Where: prose.
- First the page says teams do not confound, then it says the stress acts "where the teams confound". I can't tell which to believe or why the Step 11 team surface is there at all.

**B12. The diagnostics output (Step 9) is a dump with a partial reading.**
- Cells: assessment (output), assessment-reading.
- Quoted (output): "group load: mean:h1 1137.7/3000 Kish-equivalent mask rows (37.9%; 37.9% all; draw 01 of 01); not estimator ESS"; "Retained payloads: call report(...)"; "deferred 5 diagnostics.truncation_curve ... sensitivity.marginal_bounds"; "not_applicable 3"; "max |clever covariate| (mean): 17.28"; "target rows are score-mask rows and include structural zeros"; "This is concentration, not estimator information, and no threshold is applied because none is derived."; "A finding needs the 95.0% interval to lie above 0 and exclude 1, a Bonferroni level over 1 tested model(s)."; "PASS: the targeting step solved the estimated efficient score equation."; columns "cal_slope", "reg_slope", "Kish / target".
- Quoted (reading): "The `Returned results` rows are calculations that ran, not passes."; "`cleverly` derives no threshold for it, so the report gives 82.5% no grade."
- Class: blocking. Where: output (most of it) and prose.
- Almost 100 lines of output. The reading covers four numbers and never tells me: is overlap OK? What would a bad result look like? What should I do if one appears? The "Not run / deferred" list reads as if something failed. "Score equation" is not explained.

**B13. The refutation outputs and readings (Step 10) don't say what I learned.**
- Cells: 1aa01f74, fold-check (output), 23c93e87, bounded-truth (output), 71659ec2, team-plasmode (output), dc7bd9d7, affef4ed.
- Quoted (output): "rung  ok ... L0  -"; "VERDICT: none. At least one test is descriptive, and no test with a verdict failed."; "No calibration covers this configuration ... Covered: methods ['LTMLE']; estimands ['ate_regimen']; outcome families ['survival'] ... This fit differs on method 'TMLE'."; "standard-error ratio and coverage withheld (covariate part of the curve)"; "readings inside their bands around 0.1382".
- Quoted (prose): "refute refits an estimator on data that the check changes"; "held-design generated outcome, bounded"; "clustered plasmode"; "the equivalence bands"; "GLM nuisances"; "its curve has a covariate part".
- Class: blocking. Where: output and prose.
- "Refutation", "plasmode", "rung L0/L1/L2", "equivalence band" and "held design" are undefined. In bounded-truth the bias interval is "outside" its band, yet the verdict is none. The reading then cites a probe I can't see, run at 400 draws, which passed. After this step I still don't know whether the estimate is trustworthy or what I'd report.

**B14. The sensitivity analysis (Step 11) is defined in technical terms and never says what is "robust enough".**
- Cells: sensitivity-heading, sensitivity (output), sensitivity-reading.
- Quoted: "`cf_d` | the share of the Riesz representer's second moment that only the hidden confounder adds"; "$\nu^2$ | the second moment of the Riesz representer. For the ATE it is $E[1 / \{g(1 - g)\}]$"; "The bound scales with $\sqrt{\sigma^2 \nu^2}$"; "The expected value of the doubly robust estimate is the law's $\nu^2$ minus the mean squared error of the fitted Riesz representer."
- Class: blocking. Where: prose and output (the RV line repeats "the share of the Riesz representer's second moment only it adds").
- I can't explain `cf_d` to a manager. I don't know whether RV = 0.419 is big or small, or how it compares with the recorded covariates. The page points me to a different tutorial for that calibration. Most of the reading is spent on why $\nu^2$ reads 7% low, which doesn't change any decision.

**B15. The E-value reading is a chain of approximations with no takeaway.**
- Cells: evalue (output), 416596d8.
- Quoted: "Chinn's log(OR) / 1.81 step maps the standardised mean difference to an odds ratio. The subsequent common-outcome square-root conversion..."; "It divides by the outcome standard deviation of 0.2326. It maps the standardized difference to an odds ratio. It then applies the common-outcome square-root rule. Each step is an approximation."
- Class: blocking. Where: output and prose.
- The E-value is never defined before use. There is no guide to whether 3.09 is reassuring.

**B16. The repeated-bounds and team-surface outputs talk about library internals.**
- Cells: repeated-bounds (output), 5d478c62, team-surface (output), 2cc94633.
- Quoted: "confidence limits: No calibration covers this configuration, so the numbers are descriptive"; "a median-rule fit is a configuration that the registry is asked about ... Its silence says nothing about whether its limits are calibrated."; "seeds: root=34, latent=2671121393"; "association population: full_fitted_population"; "conditioning arm: None"; "Treatment is flipped in the declared upper latent-normal tail."; "An association near zero says the treatment axis moved the estimate by misclassification and not by confounding."
- Class: blocking. Where: output and prose.
- I don't know what "flipped", "latent" or "misclassification" mean here. The reading concludes that the surface "states no bound" and "does not show" anything, so I don't know why it was run.

**B17. Step 8 ("the fold draw") has no recommendation.**
- Cells: plan (decisions table: "how to report an estimate that depends on a random fold split"), repeated-folds-heading, repeated-folds-reading.
- Quoted: "Report that dependence rather than pick a convenient split."; "the report defines no threshold for the ratio".
- Class: blocking. Where: prose.
- The decisions table promises a decision, but I never learn whether my main report should use `repeats=`, how many repeats to run, or which number goes in the report. Output headers `ratio_to_standard_error`, "split dispersion" and "within-draw uncertainty" are not read in plain terms (0.0679 is explained, but only as a ratio).

**B18. The protocol and identification steps have no stated purpose for me.**
- Cells: protocol-heading, protocol-reading, identify-reading.
- Quoted: "This page asks the question of the [shared study design] ... the code uses `navigation_protocol()` unchanged."; "The fingerprint is `623fc2c240615d26`. The point-treatment tutorial prints the same fingerprint"; "`StudyProtocol` has no field for that dependence"; "Nothing in it names folds or learners. Those belong to the method, so a change of estimator cannot change the question."
- Class: blocking. Where: prose (and output for the fingerprint and the "explicit-adjustment ... almost surely" lines).
- Is the protocol required? What do I gain from it? How do I write one? The identify output's "explicit-adjustment" and "almost surely" go unread.

**B19. The rule for the number of teams uses undefined terms.**
- Cell: team-clusters-reading.
- Quoted: "The cluster variance includes the factor $m/(m-1)$"; "a normal-reference interval"; "a $t$-reference interval"; "fewer than 10 | a point estimate only".
- Class: blocking (I need this rule for my own data). Where: prose.
- Mostly clear, but it never says what I should do with 10 to 39 teams, or how "fewer than 10" shows up in the output.

**B20. The treatment-learner warning points to a contributor page.**
- Cell: estimate-heading.
- Quoted: "Do not use the default `HistGradientBoostingClassifier` as a treatment learner below 10,000 rows. Below that size, scikit-learn does not stop it early. The [rules for code cells](../development/example-notebooks.md#rules-for-code-cells) give the consequence."
- Class: blocking. Where: prose.
- The consequence is the thing I need, and it is hidden behind a link to a development page.

### Tells

**T1. Boilerplate opener "**What this output tells you.**", 16 times.**
- Cells: setup-reading, data-reading, protocol-reading, identify-reading, estimate-reading, failure-mode-reading, team-clusters-reading, repeated-folds-reading, assessment-reading, 23c93e87, 71659ec2, dc7bd9d7, sensitivity-reading, 416596d8, 5d478c62, 2cc94633.
- Where: prose.

**T2. Bold lead-in labels.**
- Cells: 23c93e87 ("**Random common cause.**", "**Subset.**"), affef4ed ("**Limits.**").
- Where: prose.

**T3. Tables where a sentence fits.**
- Cells: title ("The decisions on this page", and the graph table); plan ("Why this method" feature/choice table, the "simpler quantity" table); data-reading (the "feature of the law" table); estimate-heading (the settings table); failure-mode-heading (the two-row in-sample vs CV-TMLE table); team-clusters-heading (the three-row units table); assessment-reading ("output part | what it shows on this draw"); method-evidence; interpret (a question/answer table in place of a paragraph).
- Where: prose.

**T4. Narration of the page.**
- Cells: data-heading ("The code prints the column names, the first rows, and the true ATE."), identify-heading ("The design names the column roles, and the estimand names the contrast."), identify-reading ("The summary prints the observed-data formula..."), failure-mode-heading ("This comparison shows why the page cross-fits." / "The code prints both fits, whether each interval contains..."), team-clusters-reading ("The fold count shows the other change."), assessment-heading ("The code then prints the support, nuisance-model, and score-equation reports."), method-evidence ("The step readings quote its results.").
- Where: prose.

**T5. Output restated digit by digit.**
- Cells: estimate-reading ("The estimate is 0.15731, with a standard error of 0.005444. The 95% interval [0.14664, 0.16798]"), failure-mode-reading, team-clusters-reading ("0.1237 and 0.1256"; it also restates the fingerprint and outcome field), repeated-folds-reading, 23c93e87 ("-0.165 ... 0.09499 ... 0.2008 ... 0.0035138 ... 0.0035642 ... 0.98586 (p = 0.843)"), 71659ec2, dc7bd9d7 ("The bias reading is 0.02134 [-0.07666, 0.1193], the standard-error ratio is 0.9906 [0.9242, 1.062], and the coverage is 0.945 [0.9179, 0.9652]"), sensitivity-reading, 416596d8, 5d478c62, 2cc94633.
- Where: prose.

**T6. Repeated defensive caveats.**
- "on this draw" / "One draw ...": estimate-reading, failure-mode-reading ("On this draw", "One draw cannot show a coverage rate"), team-clusters-reading (twice), repeated-folds-reading ("On this sample"), assessment-reading, 23c93e87, method-evidence ("one draw of a synthetic law").
- "The probe is not a registered study": estimate-reading, 71659ec2, method-evidence.
- "does not show that no stronger confounder exists": sensitivity-reading, 2cc94633, interpret.
- "resembles ... does not estimate its truth": dc7bd9d7, and three times in the team-plasmode **output**.
- "not estimator ESS / not estimator effective sample size, information, actual influence, precision, or a positivity test": repeated in the assessment **output**.
- Where: prose and output.

**T7. Stacked qualifiers.**
- Cells: plan ("the product of the two nuisance errors must shrink faster than $1/\sqrt{n}$"); sensitivity-reading ("These numbers hold under the omitted-variable model, its worst-case alignment, and the fitted propensity."); interpret ("consistency, no interference, no unmeasured confounding, positivity in the population, and the product-rate condition on the learners"); assessment output ("It excludes the residual and is not estimator effective sample size, information, actual influence, precision, or a positivity test.").
- Where: prose and output.

**T8. "X, not Y" as a habit (about 14 instances).**
- Cells: protocol-reading ("a statistical dependence, not interference"); assessment-reading ("calculations that ran, not passes"; "describe the fitted propensity model, not the treatment law"); plan ("the patients whom staff selected, not a network-wide offer"; "the fitted propensity model, not the population"); team-clusters-heading ("It is not the Step 2 ATE on the score"); affef4ed ("asks about the estimator and not about the fold draw"); 2cc94633 ("by misclassification and not by a strong common cause"); 23c93e87; interpret ("The estimate is not the effect of completed navigation").
- Output: assessment ("This is concentration, not estimator information"); team-surface ("by misclassification and not by confounding").
- Where: prose and output.

**T9. Runs of one-idea sentences.**
- Cells: title ("At the discharge-home order, staff record four baseline variables. A patient then receives ... Thirty days later ... Navigator teams deliver the offer."); plan ("That removes the complexity condition. It does not repair a slow learner..."); 416596d8 ("It divides by ... It maps ... It then applies ... Each step is an approximation."); 5d478c62.
- Where: prose.

**T10. Checklists of what is not concluded.**
- Cells: interpret (the "conclusions the analysis does not support" row); affef4ed ("Three checks do not run" bullets); method-evidence ("No registered study uses ... It does not cover ...").
- Where: prose.

**T11. Abstract vocabulary.**
- Cells: everywhere ("law"); failure-mode-heading ("The expected mechanism is overfitting"); team-clusters-heading ("The expected mechanism is shared effect modification"); estimate-reading ("The construction line"); data-reading ("the instrument"); 71659ec2 ("the bias reading"); 5d478c62 ("configuration").
- Where: prose.

**T12. Backticks on output tokens.**
- Cells: estimate-reading (the whole construction line, `propensity truncated to ...`); protocol-reading (`623fc2c240615d26`); team-clusters-reading (`7df34d840b4e8d1a`); assessment-reading (`Returned results`, `Checks`, `needs attention`, `P(g < t)`); 5d478c62 (`confidence limits:`).
- Where: prose.

**T13. The same template as the other pages.**
- Cells: headings ("The situation", "The causal graph", "The decisions on this page", "Step 1" to "Step 11", "Method evidence", "Interpret the result", "Where to go next").
- Where: prose.
- Numbered method steps with fixed section names, apparently shared with the point-treatment tutorial.

**T14. Generic signposts and summary closers.**
- Cell: plan ("Every estimator on this page targets this one quantity."; "Simpler quantities answer different questions."; "Write it before you choose any model.").
- Cell: 23c93e87 ("Neither test prints a verdict.").
- Where: prose.

### Minor

**M1. Duplicated phrase.**
- Cell: affef4ed.
- Quoted: "Three checks do not run, and each has a stated condition, and each has a stated condition."
- Where: prose.

**M2. Wrong cross-reference.**
- Cell: title (graph table).
- Quoted: "Step 10 measures how strong a violation must be to change the answer"
- Where: prose.
- The sensitivity analysis is in Step 11.

**M3. Broken line wrap and duplicated sentences.**
- Cell: team-clusters-reading ("With it, each team\nspans 1 fold.").
- Cell: 23c93e87 (the random-common-cause bullet repeats "-0.165 ... 0.09499" in two consecutive sentences).
- Where: prose.

**M4. Internal paths and roadmap ids I can't use.**
- Cells: estimate-reading, team-clusters-heading, assessment-reading, 71659ec2, sensitivity-reading, dc7bd9d7.
- Quoted: "`reviews/notebook-review/probes/cross-fitting-final/sweep.py`"; "review probe `truth.py`"; "review probe `summarize.py`"; "(roadmap X82)".
- Where: prose.

**M5. A generator name that never appears in the code.**
- Cell: data-heading.
- Quoted: "the generator `make_nonlinear_bounded`"
- Where: prose.

**M6. Odd-looking data.**
- Cells: data (output), data-reading.
- Quoted: treatment shown as `0.0` / `1.0`; age values such as "-1.008" and "0.482"; "The four covariates are independent standard-normal draws".
- Where: output and prose.
- Age being standardized and negative is surprising, and the page explains it only in passing.

**M7. "ATT/ATC" in the estimate output.**
- Cell: estimate (output).
- Quoted: "ATT/ATC to [0.025, 0.975]"
- Where: output.
- Never defined, and not relevant to this page.

**M8. Rounding mismatch.**
- Cells: 416596d8 vs. evalue (output).
- Quoted: "3.092 ... 2.936" in the reading, then "3.09"; the output shows 3.0920 / 2.9358.
- Where: prose.

**M9. "Wald interval".**
- Cell: interpret.
- Quoted: "the 95% Wald interval"
- Where: prose.
- Not defined anywhere else on the page.

**M10. An unexplained figure.**
- Cell: 23c93e87.
- Quoted: "so the mean is about four standard errors from zero"
- Where: prose.
- The arithmetic behind "four" is not shown.

**M11. Unclear units in the bias reading.**
- Cell: 71659ec2 vs. bounded-truth (output).
- Quoted: "the bias reading is -0.07536 standard deviations of the draws"
- Where: prose and output.
- The output says just "bias -0.07536", and its units are unclear.

**M12. A heading that doesn't parse.**
- Cell: 1aa01f74.
- Quoted: "## Step 10: refutation, what a refit can show"
- Where: prose.
- Hard to parse, and "refutation" is never defined.

**M13. Run times scattered with no note on cost.**
- Cells: 1aa01f74, 71659ec2, dc7bd9d7, affef4ed.
- Quoted: "about five seconds"; "2,071 seconds"; "about 28 seconds"; "about 16 seconds".
- Where: prose.
- Run times are useful, but scattered, and the page never says how expensive the main fit is.

**M14. Equation-style column headings in the support output.**
- Cell: assessment (output).
- Quoted: "group  equation  target rows ... max |w h|  zero load  g bound  clipped"; "(mean): 17.28".
- Where: output.

---

## Quiz answers

**Q1. What decision or question does this analysis answer?**
It answers whether the network should extend the transition-navigation offer to all eligible
patients. The question is how much the mean 30-day transition score would change if every
eligible discharge received the offer, compared with usual support for every discharge.
Cells: plan ("The question and the estimand"), title.

**Q2. What is the answer, with its uncertainty, in words a manager understands?**
In the synthetic no-team data, offering navigation to everyone would raise the mean 30-day score
by about 0.157 of the maximum score. The 95% interval runs from about 0.147 to 0.168, and the true
value was 0.163. With navigator teams, the page uses a different outcome (the top-box rate), so
there is no team-aware answer on the score. In the team data, the offer raises the share of
top-box patients by about 0.126, with a team-level 95% interval of 0.067 to 0.185.
Cells: estimate (output), estimate-reading, team-clusters (output), interpret.
The page never states this in one manager-ready sentence. I had to assemble it, and I'm unsure
which of the two numbers the program would report.

**Q3. Why is the simple comparison wrong here?**
Staff do not assign the offer at random, so offered and non-offered patients differ in their
baseline variables. The raw difference in mean scores mixes the effect with those baseline
differences.
Cells: title ("Staff do not assign the offer at random..."), plan (the simpler-quantity table), data (output only shows rows).
The page never computes the naive difference, so I can't see how wrong it would be.

**Q4. What must be true for the answer to be trusted, and which conditions can the data not check?**
Four assumptions must hold:
- consistency (one version of the offer);
- no interference (one patient's offer doesn't affect another's score);
- no unmeasured confounding (the four recorded variables cover the common causes);
- positivity (every kind of patient has some chance of each arm).

The method also needs both models to be accurate enough (the "product-rate condition"). If
patients share teams, the teams must be declared, with enough teams (40 or more for a normal
interval), and team practice must not affect who gets the offer. The data cannot check
consistency, no interference or no unmeasured confounding; those rest on scientific judgment.
Step 11 only measures how strong a violation would have to be. Positivity is checked only in part,
and the Step 9 diagnostics describe the fitted model, not the population.
Cells: plan (assumption table), title (graph table), assessment-reading, team-clusters-reading, sensitivity-heading, interpret.

**Q5. Which lines would you change to run this on your own data?**
My best guess from the page:
- data: replace the `navigation_data(...)` frame with my DataFrame, and drop `truth`;
- identify: the column names in `PointTreatment(outcome=..., treatment=..., adjustment=...)`;
- estimate: `Targeting(q_bounds=...)` set to my outcome's range, and possibly the learners in `ModelSpec`;
- team-clusters: `cluster="<group column>"` if units share groups.

Cells: data, identify, estimate-heading, estimate, team-clusters.
The page gives no explicit hint. It also does not show how to write my own protocol (Step 3 uses
`navigation_protocol()` "unchanged"), so I can't complete this answer from the page.

**Q6. What should you not conclude from this page?**
- That every patient or team benefits: about 46% of teams in the team data have a negative mean effect.
- That the interval would cover at 95% with other learners or other data.
- That no stronger hidden confounder exists.
- That the estimate is the effect of completed navigation; it is the effect of the offer.
- That a patient-level interval is fine when patients share teams.
- That a better-looking in-sample diagnostic makes the in-sample fit preferable.

Cells: interpret, team-clusters-heading, team-clusters-reading, sensitivity-reading, assessment-reading.

**Q7. Why does the page predict each patient's outcome and treatment with models trained without that patient, and what changes in the analysis when patients share a navigator team?**

*Training without the patient (cross-fitting).* Flexible models such as boosted trees overfit the
rows they later predict. Their errors on those rows are then too small, so the standard error is
too small and the interval too narrow. Reusing the data can also bias the estimate slightly.
Training each patient's prediction on the other folds avoids this. In the page's example, the
in-sample standard error was 0.73 times the cross-fitted one. Over 200 repeats, the in-sample
interval contained the truth only 153 times (about 1 in 4 misses), against 188 for cross-fitting.
Cells: plan ("each patient's nuisance prediction comes from a model that never saw that patient"), failure-mode-heading, failure-mode (output), failure-mode-reading.
The plan cell explains this in proof terms (complexity/Donsker condition). The plain explanation
is only in Step 6.

*Shared navigator teams.* Patients in the same team share unrecorded team practice that changes
how much they gain, so their results move together. Two things change when you declare
`cluster="navigator_team"`:
- whole teams are kept in one fold, so a patient's model never trains on teammates (without the declaration, one team spanned 5 folds);
- the standard error is computed from team totals, so the team is the independent unit.

The estimate barely moves, but the standard error grew 1.54 times. The number of teams sets the
interval type: 40 or more gives a normal interval, 10 to 39 a t interval, and fewer than 10 a
point estimate only. Declaring clusters does not fix a case where teams affect who gets the offer,
and it does not fix interference.
Cells: title (graph table), team-clusters-heading, team-clusters, team-clusters (output), team-clusters-reading, protocol-reading.

---

## Structure

The headings alone describe the page this way:
- "CV-TMLE: flexible learners and navigator teams": opaque. I don't know what CV-TMLE is.
- The situation → The causal graph → The decisions on this page → The question and the estimand → Why this method: a long preamble.
- Step 1: set up → Step 2: the data → Step 3: write the protocol → Step 4: design and identification → Step 5: estimate with cross-fitting → Step 6: compare with in-sample nuisance fits → Step 7: declare navigator teams → Step 8: the fold draw → Step 9: diagnostics → Step 10: refutation, what a refit can show → Step 11: sensitivity to unmeasured confounding.
- Method evidence → Interpret the result → Where to go next.

Headings that did not predict their content:
- **Title**: "CV-TMLE" means nothing to me. "Flexible learners" hints at ML models, and "navigator teams" is clear.
- **The decisions on this page**: a table of contents of steps, not decisions I make.
- **Why this method**: proof theory and a list of methods not used.
- **Step 3: write the protocol**: nothing is written; it loads a prebuilt protocol.
- **Step 4: design and identification**: "identification" is not something I recognize; it is where you name the columns.
- **Step 6: compare with in-sample nuisance fits**: "in-sample nuisance fits" is jargon. A better heading would be "Why not fit the models on all rows?"
- **Step 7: declare navigator teams**: predicts the topic, but not that a new dataset and outcome appear.
- **Step 8: the fold draw**: unclear. It is about whether a different random split changes the answer.
- **Step 10: refutation, what a refit can show**: "refutation" is unclear.
- **Method evidence**: unclear. It is about simulation studies of the method.

"At a glance": there is none. Nothing gives me the answer before the code. The first plain
statement of the result is in the "Interpret the result" table at the end.

---

## Top five changes

1. **Add an opening summary.** Put a short "what we found" section at the top: the question, the
   estimate with its interval in plain words, and the one-line team caveat. Write the closing
   interpretation as a paragraph a manager can read, and say which number the program would
   report.
2. **Replace library and proof vocabulary with plain descriptions.** Cover law, protocol,
   fingerprint, identify, nuisance, targeting, influence curve, review probe, registry, rung,
   plasmode, Donsker and Riesz representer. Open the cross-fitting rationale with "models fit on
   the same rows they predict look too good, so the interval is too narrow". Fix the team
   "confound" contradiction (B11).
3. **Cut or summarize the large outputs** (estimate header, Step 9 assessment, Step 10
   refutations, team surface). For each one, say which line to look at, what good and bad look
   like, and what to do if it is bad. Stop restating digits, and drop the 16
   "What this output tells you" openers.
4. **Mark the lines to change for your own data.** Show the frame, the column names, `q_bounds`
   (and what to do for an unbounded outcome), `cluster=`, and how to write a protocol. Move the
   display helpers out of the analysis cells.
5. **Make the teams example use the same outcome as the main analysis**, or say plainly how its
   lesson carries over. Give a clear rule for reporting: when to declare clusters, how many teams
   are enough, and whether to use repeated fold draws. Retitle the headings as plain landmarks,
   for example "Why not fit the models on all rows?", "Patients who share a team", and
   "Does a different random split change the answer?".

