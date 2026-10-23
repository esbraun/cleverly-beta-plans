# X88 (0b) baseline: interventions.ipynb

- Page: cleverly-tmle main b20827c6, `docs/examples/interventions.ipynb`, before any X88 rewrite.
- Mechanical report: `python scripts/render_for_reader_review.py docs/examples/interventions.ipynb`
  (guide `docs/development/writing-for-readers.md`, "The mechanical report").
- Persona review: one fresh Opus 5.5 medium reviewer, isolated (it read only the rendered reader's
  view and a packet with the data-scientist card, the tells table, and the persona prompt from the
  guide, plus two baseline additions: say whether each flag sits in prose, code, or output, and
  group repeated instances). Its text follows verbatim, unedited.
- Baseline Q7 (set by (0b) for this round; not an approved key). The owning thread writes its own
  key, claim ledger, and Q7 before its first persona round, as the guide says.
  > Why does comparing 'offer everyone' with 'offer no one' not answer the office's questions, and what does each of the three proposals need from the data to be estimable?
- Quiz answers below are the persona's own and are not graded; grading needs the owner's key.
- Library-output flags are collected, with a recommendation each, in
  [`../library-output.md`](../library-output.md).

## Mechanical report

Gated measures: FAIL: repeated bold opener, step numbers, main-path words.

| measure | value | pass |
| --- | --- | --- |
| repeated bold openers | 1 | no |
| step numbers | 32 | no |
| main-path words | 6855 of 2600 | no |
| dropdowns | 0 | reviewed |
| tables with fewer than three rows | 10 | needs a reason |
| "on this draw" | 7 | judged as a tell |
| "X, not Y" | 10 | judged as a tell |

## Bold openers

| label | uses | cells |
| --- | --- | --- |
| What this output tells you. | 18 | setup-reading, data-reading, protocol-reading, identify-reading, regime-fit-reading, regime-support-reading, incremental-identify-reading, incremental-fit-reading, dose-data-reading, dose-identify-reading, dose-fit-reading, failure-reading, shift-support-reading, refute-regimes-reading, generated-reading, bound-reading, sensitivity-reading, sensitivity-other-reading |

## Step numbers

- plan: rametric models \| in-sample targeting \| Step 11 gives the reason: a cross-fitted densit
- setup-heading: ## Step 1: set up The setup imports the learners
- data-heading: ## Step 2: the offer data `navigation_data` draw
- protocol-heading: osal 1: the screen, a known regime ### Step 3: write the protocol A `StudyProtocol`
- identify-heading: ### Step 4: identify the regime contrasts `Static
- regime-fit-heading: ### Step 5: estimate the regime contrasts \| setti
- regime-fit-heading: e law's assignment has a step in `age`. Step 8 explains why the page uses it rather th
- regime-support-heading: ### Step 6: check the support of each plan A rule
- incremental-identify-heading: offer are twice the current odds. ### Step 7: write the protocol, then identify the
- incremental-identify-heading: y the nudge The nudge uses the data of Step 2 and the design of Step 4. Its protocol
- incremental-identify-heading: es the data of Step 2 and the design of Step 4. Its protocol changes the strategies, t
- incremental-fit-heading: ### Step 8: estimate the nudge contrast The fit r
- incremental-fit-heading: contrast The fit reuses `method` from Step 5, so only the estimand and the protocol
- dose-data-heading: units keeps the current intensity. ### Step 9: the intensity data `make_shift_dose`
- dose-data-heading: ap and the size of the raise change, in Steps 12 and 13.
- dose-data-reading: tions-final/truth.py`). The protocol in Step 10 therefore calls the exposure an intensi
- dose-data-reading: ve different values, 0.7761 and 0.8125. Step 12 explains the gap.
- dose-identify-heading: ### Step 10: write the protocol, then identify the
- dose-fit-heading: ### Step 11: estimate the policy contrasts \| setti
- dose-fit-reading: ce of a warning is not a support check. Step 13 reads the support. \| policy against cu
- failure-heading: ### Step 12: the cap is part of the question The c
- shift-support-heading: ### Step 13: check the support of each raise The s
- refute-heading: ## Step 14: refutation, what a refit can show `re
- refute-heading: w, and the page skips it for cost only. Step 15 gives the nudge and the raise generated
- generated-heading: ## Step 15: generated outcomes A generated-outcom
- generated-heading: s repeat the two positivity warnings of Step 11, and the code silences them here. The r
- sensitivity-heading: ## Step 16: sensitivity to an unmeasured common ca
- method-evidence: aw of the study \| \| --- \| --- \| --- \| \| Step 5, the screen \| [Deterministic point-trea
- method-evidence: treatment-regimes.md) \| another law \| \| Step 8, the nudge \| [Incremental propensity in
- method-evidence: ity-interventions.md) \| another law \| \| Step 11, the raise \| [Continuous modified treat
- method-evidence: s-modified-treatment-policies.md) \| the Step 9 intensity law, with another curvature \|
- method-evidence: data, as this page does. The checks of Steps 14 to 16 are descriptive readings. The reg

## Dropdowns

None.

## First use of each library word

| term | cell | context |
| --- | --- | --- |
| estimand | title | vigation policy: three proposals, three estimands A regional health plan offers care-tra |
| design | title | rogram needs them, as the [shared study design](index.md#the-shared-study-design) expl |
| ATE | title | ment-tmle.ipynb) is the analysis for an ATE \| \| no node after A other than Y \| comp |
| protocol | plan | ned through g \| the raise and the cap \| protocol review \| [Kennedy (2019)](../reference |
| identify | plan | se the patient receives now \| ### What identifies each estimand \| assumption \| screen \| |
| nuisance | plan | imands](../user-guide/estimands.md) \| \| nuisance \| a model the estimate needs but the qu |
| targeting | plan | r-data score is a share of a maximum \| `Targeting(q_bounds=(0.0, 1.0))` \| keeps every pre |
| clever covariate | plan | ffect` with `Shift(0.5, cap=5.0)` \| the clever covariate is a ratio of conditional densities, so |
| influence curve | plan | own rule adds no estimation term to the influence curve. Positivity is needed only for the arm |
| positivity | plan | judgment. No data check confirms it \| \| positivity \| each patient needs some chance of the |
| support report | plan | density given W \| partly checkable: the support reports describe the fitted models, not the law |
| cross-fitting | plan | \| gradient boosting for Q, with 3-fold cross-fitting \| each row's prediction comes from mode |
| folds | plan | tions \| gradient boosting for Q, with 3-fold cross-fitting \| each row's prediction c |
| q_bounds | plan | re is a share of a maximum \| `Targeting(q_bounds=(0.0, 1.0))` \| keeps every prediction o |
| fingerprint | protocol-reading | t tells you.** The first line gives the fingerprint `3f91dfe6affe6445`. Every result fitted |
| CV-TMLE | regime-fit-heading | come from models fit without that row. [CV-TMLE](../technical-reference/cv-tmle.md) def |
| registered study | regime-fit-reading | . The note under the table says that no registered study covers this configuration. The [support |
| review probe | regime-fit-reading | One draw is not a coverage result. The review probe `reviews/notebook-review/probes/interve |
| method evidence | regime-fit-reading | rt-label) makes no coverage claim, and [Method evidence](#method-evidence) names the gap. |
| experimental | regime-fit-reading | umn marks both contrasts and the bands `experimental`. The note under the table says that no |
| truncation | regime-support-reading | ity of the arm the plan assigns, before truncation \| 0.007032 \| \| max ratio \| the largest |
| double robustness | incremental-identify-reading | g \| The second assumption has a cost. Double robustness means that the point estimate stays con |
| fluctuation | incremental-fit-reading | 4137. The score-equation check has two fluctuation rows. `ipsi (mechanism)` is the targeti |
| verdict | incremental-fit-reading | pe of 0.9353 and finds no problem. That verdict describes the out-of-fold fit on these |
| L0, L1, L2 | dose-fit-heading | rning rate 0.05, 200 iterations, and an L2 penalty of 1.0 limit it. scikit-learn s |
| refute | refute-heading | ## Step 14: refutation, what a refit can show `refute` refits |
| placebo | refute-heading | imate should do \| \| --- \| --- \| --- \| \| placebo \| permutes the recorded offers, so the |
| random_common_cause | refute-heading | to the other contrasts of the fit, and `random_common_cause` applies to the screen as well. The pag |
| subset | refute-heading | d outcome \| return the null of zero \| \| subset \| refits on 70% of the patients \| scatt |
| generated outcome | refute-heading | . Step 15 gives the nudge and the raise generated outcomes, which suit their estimands. |
| registry | refute-regimes-reading | s you.** No check prints a verdict. The registry prints a verdict only for a fit that on |
| plasmode | generated-heading | \| \| nudge \| `BoundedAdjustmentOutcome`, plasmode \| a tilt multiplies the odds of the tru |
| sensitivity analysis | sensitivity-heading | can detect an unmeasured confounder. A [sensitivity analysis](../user-guide/results-assessment.md#se |
| Riesz representer | sensitivity-heading | f residual outcome variation and of the Riesz representer's second moment that a conf |
| robustness value | bound-reading | that strength \| bias-adjusted bounds \| robustness value RV \| RVa \| \| --- \| --- \| --- \| --- \| -- |
| cf_y, cf_d | bound-reading | sumes the default confounder strength: `cf_y` and `cf_d` both 0.03, with a correlati |
| E-value | bound-reading | reads a fitted conditional density. An E-value needs a discrete arm contrast, so none |
| MSM | where-next | us price at three decision times. Read [MSM projections](msm-projections.ipynb) for |

## Tables in prose

| cell | rows | columns |
| --- | --- | --- |
| title | 3 | 2 |
| title | 2 | 5 |
| title | 8 | 3 |
| plan | 3 | 4 |
| plan | 3 | 2 |
| plan | 5 | 5 |
| plan | 6 | 3 |
| plan | 7 | 3 |
| data-reading | 3 | 2 |
| protocol-reading | 3 | 2 |
| identify-reading | 2 | 2 |
| regime-fit-heading | 5 | 3 |
| regime-fit-reading | 3 | 4 |
| regime-support-reading | 3 | 3 |
| incremental-identify-reading | 2 | 2 |
| incremental-fit-reading | 2 | 4 |
| dose-identify-reading | 2 | 2 |
| dose-fit-heading | 4 | 3 |
| dose-fit-reading | 3 | 4 |
| shift-support-reading | 4 | 3 |
| refute-heading | 2 | 3 |
| refute-regimes-reading | 2 | 3 |
| generated-heading | 3 | 3 |
| generated-reading | 3 | 4 |
| sensitivity-heading | 2 | 3 |
| bound-reading | 2 | 6 |
| sensitivity-other-reading | 2 | 4 |
| method-evidence | 3 | 3 |
| interpret | 3 | 4 |

## Persona review (verbatim)


Reader: a data scientist with five years of Python, pandas and scikit-learn. I know regression, CV,
confidence intervals and p-values. I have no formal causal inference and have never used cleverly.
I must explain whether a program worked to my manager tomorrow.

Overall: I finished the page knowing roughly what the three proposals are and that each gets one
number, but I could not tell my manager which proposal to pick, I could not say what half the
outputs mean, and I would not know which lines to change for my own data. Steps 14 to 16 lost me
completely.

## Flags

### Blocking (most important first)

**B1. The page never says what TMLE is, and the title assumes "estimand".**
Cells: title, plan. Where: prose.
- title: "Choosing a navigation policy: three proposals, three estimands"; "chooses the TMLE
  variant that the estimand needs, fits it, checks it".
- plan: "Each estimand needs its own TMLE variant."
TMLE is never expanded or described anywhere on the page. "Estimand" is used in the title and the
first paragraph, and only defined in the glossary table at the end of "The method". "Causal
quantity" (title) is also undefined.

**B2. Formulas carry the definitions, with no plain-words version beside them.**
Cell: plan. Where: prose.
- "$E[Y^{d}] - E[Y^{0}]$", "$E[Y^{q_2}] - E[Y]$", "$E[Y^{d(A, W)}] - E[Y]$",
  "offer with odds $2\,g(1 \mid W) / \{1 - g(1 \mid W)\}$", "$d(a, w) = a + 0.5$ when $a + 0.5 \le 5$".
What $Y^{d}$, $Y^{q_2}$ and $d$ stand for is not said. The superscript notation for a counterfactual
outcome is never introduced. "ATE" is used in the title cell ("The omitted-variable bound ... is
the analysis for an ATE") before the plan cell says "which is the ATE", and the expansion "average
treatment effect" never appears.

**B3. Causal-graph vocabulary is used without explanation.**
Cell: title (graph table). Where: prose.
- "it forms the back-door path A ← W → Y. Adjustment for W blocks that path"
- "`caregiver_support` enters only the score, so it is a precision covariate, not a confounder"
- "the effect, on the logit scale, grows with `discharge_risk`"; "The effect modification by risk"
- "Adjustment would block part of the effect"
I don't know what a back-door path is, what "blocks" means, or what a precision covariate is.
"Confounder" and "confounded" (data-reading) are never defined in plain words.

**B4. Library and method vocabulary with no plain meaning, or a circular one.**
Cells: plan (method table and glossary), protocol-heading, identify-heading, identify-reading,
regime-fit-heading, regime-fit-reading, incremental-identify-reading, incremental-fit-reading,
regime-support-reading, refute-regimes-reading, generated-heading, generated-reading,
sensitivity-heading, method-evidence. Where: prose.
- "nuisance", "targeting ... removes first-order bias", "clever covariate: the weight each row
  carries in targeting", "influence curve: how much each row moves the estimate"
- "A `StudyProtocol` records the scientific design"; "Step 4: identify the regime contrasts";
  "fingerprint"
- "in-sample targeting", "joint influence curve", "Q", "g", "the law", "the synthetic law"
- "review probe", "registered study", "registry", "row", "level L1/L2", "plasmode", "held design",
  "Riesz representer's second moment", "Kish"
The glossary defines some of these but in terms of each other (targeting uses clever covariate,
clever covariate uses targeting). "First-order bias" is not defined. "Identify" is used as a verb
for a step without saying what that step does for me. Q and g are named as letters in the plan
table and never as "the outcome model" and "the model of who gets offered" in the main text.

**B5. The "why the ATE does not answer" reasons for the nudge and the raise are unclear (Q7).**
Cell: plan. Where: prose.
- nudge: "under the nudge, one patient can receive either arm. No static contrast describes that
  world"
- raise: "it needs support for that dose at every W"
I don't know what "static contrast" or "support" means here. The screen row is understandable; the
other two are not.

**B6. The assumptions table assumes I know what identification and positivity checks mean.**
Cell: plan ("What identifies each estimand"). Where: prose.
- heading "What identifies each estimand"
- positivity row: "the raised intensity needs positive density given W"; "partly checkable: the
  support reports describe the fitted models, not the law"
- "Kennedy (2019) ... Section 3.2, identifies the nudge without positivity"
- "the policy is fixed before the data ... protocol review"
"Positive density given W", "the law" and "support reports" are not explained. I can't tell what
"identifies" means as a claim about my data.

**B7. The method table gives reasons I cannot follow, so I cannot tell why a step is there.**
Cell: plan ("The method"); also regime-fit-heading and dose-fit-heading settings tables.
Where: prose.
- "a known rule adds no estimation term to the influence curve"
- "The influence curve carries a term for g, so the fit targets g as well as Q"
- "the clever covariate is a ratio of conditional densities, so the fit estimates the density of
  the intensity given W"
- "a cross-fitted fit of a continuous outcome must declare its range. Without it the fit refuses,
  because the scale would come from the held-out rows as well"
- dose-fit-heading: "fits the conditional density of the intensity as a pooled hazard over bins";
  "The standard error of a shift fit reads the estimated density ratio"; "its mean standard error
  was 3.91 times the empirical SD"
I can't tell when I would use cross-fitting and when not (Step 5 uses 3 folds, Step 11 turns it
off), or how to choose `q_bounds` and `density_bins` for my own data.

**B8. The "identify" outputs are walls of notation that the readings only partly cover.**
Cells: identify, incremental-identify, dose-identify. Where: output.
- "identified regime-indexed plug-in functional of E(transition_score | transition_navigation=a, W)
  for a in [0, 1] with influence correction"
- "g* does not depend on the observed-data law ... and is ey_ipsi"
- "the clever covariate is delta_a/D at level a with D = sum_b delta_b*g_b ..."
- "the influence function carries a term for the pathwise derivative through it and the estimator
  fluctuates the mechanism as well as Qbar"
- "A cap read from the data is a declared tuner with a declared target instead (X40 part (e))"
- "d is piecewise smooth invertible (Diaz, Williams, Hoffman & Schenck 2023, Assumption 4)"
- "with delta=: missingness at random ...", "with intermediate=: ..."
- "interpretations ... strong sequential randomization ... stochastic intervention (LMTP-SI)"
The dose-identify reading tells me two lines don't apply and explains two others. It does not say
what the "interpretations" block means or which one I should use. Each summary also reprints the
whole protocol, which I already saw.

**B9. The estimate header has many lines with no reading.**
Cell: regime-fit (output); reading in regime-fit-reading. Where: output.
- "outcome family: gaussian; fluctuation: logistic (iterative)"
- "stacked CV-TMLE (Levy): nuisances cross-fitted over 3 folds; targeting: pooled"
- "propensity truncated to [0.0114, 0.9886]; ATT/ATC to [0.025, 0.975]"
- "experimental: No registered study covers this configuration. Nearest row: T02.continuous
  (canonical-cvtmle), differing on family."
- "simultaneous 95% bands (multiplier bootstrap, critical value 2.212 vs 1.960 pointwise)"
- "data 17a5d0ba630bf0d3 | folds 2357f29b62daa39f"
The reading says the summary "names the construction" and gives the truncation bound, but not what
truncation is or whether 0.0114 is good. "Experimental" makes me worry the number is unreliable, and
the reading only says it "makes no coverage claim". "Use [the bands] when a report reads both regime
contrasts together" doesn't tell me when that is or why. ATT/ATC, "gaussian" for a 0-to-1 score, and
"pooled" are unexplained.

**B10. Estimand labels are library codes, and one key does not match the label printed.**
Cells: regime-fit, incremental-fit, dose-data, dose-fit, failure-mode, refute-regimes, generated.
Where: output and code.
- "ate_regime[offer to all vs offer to none]", "ate_ipsi[double odds vs current odds]",
  "ate_policy[...]", "ey_policy[...]"
- incremental-fit code: `incremental_truth["ate_ipsi[odds x2 vs natural course]"]` next to
  `incremental_result["ate_ipsi[double odds vs current odds]"]`
"ipsi", "ey" and "regime" are never expanded. The dose-data reading says `ey_policy` is "each policy
mean" but I still had to guess `ey` = expected Y. I have to type these strings exactly to pull a
result, and the page never says where they come from. The second key in incremental-fit looks like a
typo to me and I don't know where "natural course" comes from.

**B11. The answer comes only at the end, and it is not stated as a recommendation.**
Cells: regime-fit-reading, interpret. Where: prose.
- regime-fit-reading: "The last row answers the office's question. An offer to every patient,
  instead of the flagged patients only, adds 0.056 to the mean score."
- interpret: "To choose between them, the office needs both policy means against one reference,
  with a joint interval. `cleverly` fits one intervention class at a time, so this page cannot give
  that joint interval."
There is no "At a glance" and no summary near the top. The final section says the page cannot rank
the screen against the nudge. So I can't say which proposal to choose. The units ("adds 0.056 to the
mean score") are not converted into something a manager would follow; the score is a "share of the
maximum score", so I infer 5.6 percentage points, but the page never says so. The screen's own value
(0.115 against no offer) is not in the final table, only the difference from offer to all.

**B12. The support checks print columns and a "needs attention" flag with no threshold and no
next step.**
Cells: regime-support (output), regime-support-reading, shift-support (code and output),
shift-support-reading. Where: output, code and prose.
- regime-support output: "score load ... 1295.4/3000 (draw 01/01)", "unsupported",
  "score load reads the truncated mechanism of the targeting step, as Kish-equivalent mask rows from
  abs(w_i * H_ij), not estimator ESS."
- shift-support output: "needs attention: ('support',)"; "min g(A|W)=0.00243, max ratio=9.46,
  ESS=2028 (67.6% of n), moved=97.5%, capped=2.5%, unsupported=0, score load=..."; the long
  "mean ratio -- ... (under the true density: P(d(A, W) in the conditional support) ..." line
  repeated four times
- shift-support code: `print(f"Kish fraction under the true density ratio ...")`
- shift-support-reading: "These zeros describe the fitted model. The true conditional density is
  positive at every intensity."
The reading explains three of the regime columns but not "score load" or "unsupported". It doesn't
say what value of min g, max ratio or effective n would be a problem. For the raise, "needs
attention" fires and the reading tells me the true density makes it fine. On my data I have no true
density, so I don't know what I would do with this flag. "Kish" is undefined.

**B13. The nuisance diagnostics and the double-robustness passage leave me without an action.**
Cells: incremental-fit (output), incremental-identify-reading, incremental-fit-reading.
Where: output and prose.
- output: "auc brier log_loss r2 mse cal_slope cal_se reg_slope"; "A finding needs the 95.0%
  interval to lie above 0 and exclude 1, a Bonferroni level over 1 tested model(s)."
- "score-equation check: ipsi (mechanism) fluctuation solved; |score| / threshold below 0.01"
- incremental-identify-reading: "Double robustness means that the point estimate stays consistent
  when either nuisance model is consistent."
- incremental-fit-reading: "A real analysis cannot run this check, so it needs a treatment model
  chosen for its flexibility and calibration."
Only cal_slope is discussed. "Score equation", "fluctuation" and "solved" are not explained, nor why
I should care. "Consistent" is used in its statistical sense without saying so. The page says the
nudge depends on getting g right, then shows that calibration cannot tell a good g from a bad one,
then tells me to choose a model "for its flexibility and calibration". I don't know how.

**B14. Steps 14 and 15 run checks whose purpose and outputs I cannot read.**
Cells: refute-heading, refute-regimes (output), refute-regimes-reading, generated-heading,
generated (output, three blocks), generated-reading. Where: prose and output.
- "`refute` refits a contrast on data that a check changes."
- output: "rung L0", "ok -", "VERDICT: none. At least one test is descriptive, and no test with a
  verdict failed.", "Covered: methods ['LTMLE']; estimands ['ate_regimen']; outcome families
  ['survival'] ..."
- generated output: "process=bounded_beta_adjustment_dependent (phi 20)", "standard-error ratio and
  coverage withheld (covariate part of the curve)", "bias 0.472 [-0.1478, 1.092] outside [-0.2, 0.2]"
- generated-heading: "a Gaussian process refuses a bounded fit"; "The plasmode draws the treatment
  from a frozen model"; "roadmap item X82"
- generated-reading: "The probe lives in the plans repository under `reviews/x86d/`"; "the
  finite-sample remainder of the booster on this bounded law"
Every check ends with "VERDICT: none" and every bias is marked "outside", and the reading says the
mark doesn't mean bias. I end the section not knowing whether anything passed, or whether I should
run these on my own data. The output quotes coverage of LTMLE and survival outcomes, which I don't
use.

**B15. The omitted-variable bound has no scale for what is a large or small confounder.**
Cells: sensitivity-heading, bound (output), bound-reading. Where: prose and output.
- output: "bias scale sqrt(sigma^2 nu^2) = 0.22682"; "cf_y = 0.03, cf_d = 0.03, rho = 1";
  "the share of the Riesz representer's second moment only it adds"; the long "confidence limits:
  ... learners [\"Pipeline(memory=None,steps=[...\" line
- bound-reading: "A confounder would have to explain 39.4% of the residual outcome variation, and
  add 39.4% of the representer's second moment, to move the screen estimate to zero."
I understand "39.4% of the residual outcome variation". I don't understand the second half. The page
doesn't say whether 39% is reassuring, or how to compare it with a variable I know about (for
example, how much `discharge_risk` explains). The default 0.03 is called "a default, not a finding",
so why is it used?

**B16. The stress surface shows a large movement and then says it is not confounding.**
Cells: surface-intro, sensitivity (output), sensitivity-reading, sensitivity-other-reading.
Where: prose and output.
- surface-intro: "flips the treatment of each row whose latent value lies in the top 10% of a
  standard normal"
- output: "seeds: root=31, latent=2459163703 ...", "association population:
  full_fitted_population", "induced association", "An association near zero says the treatment axis
  moved the estimate by misclassification and not by confounding."
- sensitivity-reading: "a movement of -6.1 standard errors ... The movement therefore comes from
  misclassification of the treatment, not from confounding"
I don't know what "latent value" is, what the cell is meant to simulate, or why I run something whose
result is about misclassification when the heading promised an unmeasured common cause. A -6 SE
movement is alarming and the reading does not tell me if it should change my conclusion.

**B17. No hint which lines to change for my own data.**
Cells: data, protocol, identify, regime-fit, incremental-identify, dose-data, dose-identify,
dose-fit. Where: code.
- `frame, truth = navigation_data(n=3_000, seed=31)`; `law = nonlinear_bounded_dgp()`;
  `law.expectation(...)`; `law.incremental_truth(...)`; `against_truth(...)`
- `program = navigation_protocol()` then `replace(program, ...)`
- `dose_frame.rename(columns={"Y": ..., "A": ..., "W1": ...})`
Much of the code computes "population values" that only exist for synthetic data, mixed into the
fitting cells. The protocol is built by editing a ready-made one from the datasets module, so I
don't see how to write one from scratch, or whether I need one at all to get an estimate. The
learner choices are justified by the known law ("correctly specified for this synthetic law"), which
I won't have. Nothing marks "replace this with your data" vs "demo only".

### Tell

**T1. Boilerplate opener on every reading.** "**What this output tells you.**"
Cells: setup-reading, data-reading, protocol-reading, identify-reading, regime-fit-reading,
regime-support-reading, incremental-identify-reading, incremental-fit-reading, dose-data-reading,
dose-identify-reading, dose-fit-reading, failure-reading, shift-support-reading,
refute-regimes-reading, generated-reading, bound-reading, sensitivity-reading,
sensitivity-other-reading (18 times). Where: prose.

**T2. Tables where a sentence fits.**
Cells: title (graph "element / what it asserts" table), plan ("why a simpler estimand fails";
"feature / choice / reason"), protocol-reading (3-row field table), identify-reading (2 rows),
incremental-identify-reading (2 rows), dose-identify-reading (2 rows), regime-support-reading,
regime-fit-heading and dose-fit-heading (settings tables), refute-heading (2 rows),
generated-heading, sensitivity-heading (2 rows). Where: prose.

**T3. Narration of the page.**
Where: prose.
- title: "This notebook writes each proposal as an estimand, chooses the TMLE variant ..., fits it,
  checks it, and states what the result supports."
- plan: "The table connects each feature of the problem to a choice in the fit." / "The table
  defines the terms that this notebook uses most."
- regime-fit-heading: "The code prints the result, then each contrast beside its population value."
- identify-reading: "The summary ends with the protocol fingerprint."
- data: "The code also prints how often current practice offers navigation in each screen group."
- dose-identify-heading: "It changes six fields, which the code lists."

**T4. Output restated digit by digit.**
Where: prose.
- regime-fit-reading: table repeats the output table; "its lower end is 0.10533"
- regime-support-reading: "15.58, 35.73, and 26.06"
- failure-reading: "0.0047 ... 0.0133 and 0.0123"
- dose-fit-reading: table repeats the output; "0.131 against 0.052 and 0.048"
- shift-support-reading: table of 67.6% / 70.9% / 25.4% and "1.04, 1.03, and 1.08"
- refute-regimes-reading: "mean +0.0009427 ... t = +0.7714 on 19 degrees of freedom (p = 0.45)";
  "0.0026376 ... 0.0031383 ... 0.84046 (p = 0.367)"
- generated-reading: table "0.049828 | 0.051083 | 0.472 (-0.1478 to 1.092)" and three more numbers
  per row; "0.6573 ... 0.9 ... 0.424 to 1.019 and 0.555 to 0.9975"; "0.11473, 0.024976 and 0.7774"
- bound-reading: full table re-typing the output

**T5. Repeated defensive caveats.**
Where: prose.
- "on this draw": regime-fit-reading, regime-support-reading, incremental-fit-reading,
  dose-fit-reading, failure-reading, shift-support-reading, interpret ("the estimate on this
  draw"); plus "One draw is not a coverage result" (regime-fit-reading).
- "describe the fitted model(s), not the law": plan, regime-support-reading, shift-support-reading,
  incremental-fit-reading ("It does not show that the model has the law's form").
- "not a bound": sensitivity-heading, sensitivity-reading, sensitivity-other-reading (twice).
- "descriptive / no verdict / no registered row": regime-fit-reading, refute-regimes-reading,
  generated-reading, bound-reading, method-evidence.

**T6. Stacked qualifiers and side-trips in the main reading.**
Where: prose.
- incremental-identify-reading: "In practice it estimates them, so the policy it runs is built from
  an estimated g. The cited sources do not establish inference for that realized policy."
- dose-fit-heading: the cross-fitted probe paragraph (3.91 vs 0.98 times the empirical SD).
- generated-reading: last three paragraphs on `reviews/x86d/` and `reviews/x86d-bounded/`
  ("so the probe leaves a small finite-sample bias unexplained. It did not test two candidates").
- refute-heading: "The placebo on the nudge is one example: its null is zero under the placebo law,
  and the page skips it for cost only."

**T7. "X, not Y" as a habit.**
Where: prose.
- title: "a precision covariate, not a confounder"
- plan: "The cap is declared, not estimated"; "It is not the precision of the estimate";
  "describe the fitted models, not the law"
- dose-data-reading: "an intensity index, not a count of contacts"
- failure-reading: "That is a fact about these data, not about the estimand."
- generated-reading: "not whether it recovers the real effect"; "It does not show a defect in the
  check."
- bound-reading: "a default, not a finding about these data"
- sensitivity-reading, sensitivity-other-reading: "from misclassification ..., not from confounding"
- dose-identify-reading: "the cap comes from the staffing plan, not from the data"

**T8. Runs of one-idea sentences.**
Where: prose.
- identify-heading: "`Static` assigns one arm to every patient. `Rule` assigns an arm from a
  function of W. `rule_kind="known"` declares that the function is fixed before the fit. A fit
  accepts only this value. The reference plan is offer to none."
- incremental-identify-heading: "`Incremental(1.0)` keeps the current odds, so it is current
  practice. `Incremental(2.0)` doubles the odds. `law.incremental_truth` returns ..."
- dose-fit-reading first paragraph.

**T9. Generic signposts and summary closers.**
Where: prose.
- "The last row answers the office's question." (regime-fit-reading)
- "The second assumption has a cost." (incremental-identify-reading)
- "Two limits apply." (bound-reading)

**T10. Checklist of what is not concluded.**
Cell: interpret ("what it does not mean" column). Where: prose.

**T11. Abstract vocabulary.**
Where: prose.
- "the law" / "the synthetic law" / "the known law" (title, data, plan, regime-support-reading,
  incremental-fit-reading, and others); "names the construction" (regime-fit-reading); "the held
  design" (generated-heading); "readings" (generated-reading); "this configuration"
  (regime-fit-reading, method-evidence).

**T12. Backticks on output tokens.**
Cells: regime-fit-reading (`support`, `experimental`), regime-support-reading (`needs attention`),
dose-data-reading (`ey_policy`, `ate_policy`, `+0.5`), dose-fit-reading, shift-support-reading
(`support`, `+0.5 uncapped`, `+1.0 uncapped`, `mean ratio`), incremental-fit-reading
(`ipsi (mechanism)`). Where: prose.

**T13. The same template repeated per proposal.**
Headings "write the protocol / identify / estimate / check the support" repeat for each proposal
(protocol-heading, identify-heading, regime-fit-heading, regime-support-heading,
incremental-identify-heading, incremental-fit-heading, dose-identify-heading, dose-fit-heading,
shift-support-heading). Where: prose.

### Minor

**M1.** dose-data-reading: "an index on a synthetic scale with no physical zero. In this sample 5.1%
of the values are below zero" — a negative navigation intensity is confusing and I'm not told how
to read 0.5 units. Where: prose.

**M2.** Protocol fingerprints printed and restated many times (protocol-reading,
identify-reading, incremental-fit code and output "protocol fingerprint on the result",
incremental-identify-reading, dose-identify-reading, dose-fit code/output/reading). I don't know why
I should check them. Where: prose, code, output.

**M3.** data-reading: "above the population average" turns into `discharge_risk > 0` only because
the covariates are standard normal. On my data I would need to set the cut-off myself; the page
doesn't say so. Where: prose and code.

**M4.** regime-fit output: "P(A=1) = 0.4833" has no reading. Where: output.

**M5.** Repeated positivity warning text: "Identification requires the policy to preserve
conditional treatment support; a cap alone does not establish this." (dose-fit output, twice; also
in dose-identify output). Where: output.

**M6.** Paths to scripts I can't reach: `reviews/notebook-review/probes/...` (regime-fit-reading,
incremental-fit-reading, dose-data-reading, shift-support-reading, method-evidence),
`src/cleverly/datasets/synthetic.py` (dose-data-reading), "roadmap item X82" (generated-heading,
sensitivity-heading). Where: prose.

**M7.** regime-fit-heading: "Step 8 explains why the page uses it rather than a booster" — the
explanation in Step 8 is a sweep table at the end of a long reading. Where: prose.

**M8.** Heading levels: Steps 14 to 16 are top-level sections after Proposal 3, but Steps 3 to 13
sit under proposals. I wasn't sure whether 14 to 16 apply to all three. Where: prose.

**M9.** dose-fit code: `warnings.catch_warnings(record=True)` plumbing adds noise to the main fit
cell. Where: code.

**M10.** data output: the treatment prints as `1.0` / `0.0` floats, and the covariates as
standardized values, so the head of the frame doesn't look like program records. Where: output.

**M11.** regime-support-reading: "Truncation therefore leaves the influence-curve weights unchanged
on this draw. Targeting also updates Q at the assigned arm of every row." I couldn't follow why
this matters. Where: prose.

**M12.** failure-reading: "Do not judge a gap between two estimates of one fit against the standard
error of one estimate." Useful, but buried in the cap step. Where: prose.

## Quiz answers

**Q1. What decision or question does this analysis answer?**
Which of three navigation proposals to adopt as next year's standard: screen (offer only to
higher-risk patients), nudge (double each patient's odds of an offer), or raise (add 0.5 to each
patient's navigation intensity, up to a capacity of 5). For each, how much it would change the mean
30-day transition score. (title, plan, interpret.) But interpret says the page cannot rank screen
against nudge, and the raise is on another dataset, so the page answers "what does each proposal
do" rather than "which one to pick".

**Q2. What is the answer, with its uncertainty, in words a manager understands?**
- Screen: offering only to flagged patients raises the mean score by 0.115 (95% CI 0.105 to 0.124)
  against offering to no one. Offering to everyone instead would add another 0.056 (0.048 to 0.065).
  (regime-fit-reading, interpret.)
- Nudge: doubling the odds of an offer raises the mean score by 0.025 (0.023 to 0.027) against
  current practice. (incremental-fit-reading, interpret.)
- Raise: +0.5 intensity within capacity raises the composite score by 0.777 (0.751 to 0.803) against
  current practice, on a different scale. (dose-fit-reading, interpret.)
I can't put these into manager words with confidence: the page doesn't say what 0.056 of "share of
the maximum score" means in practice (I'm inferring 5.6 percentage points), and the composite scale
of the raise has no units I could explain. The intervals are narrow, but the page also says the
numbers depend on assumptions it can't check.

**Q3. Why is the simple comparison wrong here?**
Current practice offers navigation more often to high-risk patients (0.581 vs 0.383), and risk also
affects the score, so comparing offered and unoffered patients mixes the effect of the offer with
the difference between the patients (data-reading; title graph table, arrow W → A). Separately,
offer-to-all vs offer-to-none is not any of the proposals (plan). The page never calls the raw
difference in means out explicitly or shows its value, so I can't say how wrong it would be.

**Q4. What must be true for the answer to be trusted, and which of those conditions can the data
not check?**
From the plan table: consistency (the score observed equals the score under the treatment
received), no interference between patients, no unmeasured common cause of the offer and the score
given W, positivity (patients have some chance of the treatment the policy asks for, except the
nudge), and the policy fixed before seeing the data. No unmeasured confounding cannot be checked
("No data check confirms it", plan; "No diagnostic can detect an unmeasured confounder",
sensitivity-heading). Consistency and interference are judgment/design. Positivity is "partly
checkable" (plan, Steps 6 and 13). For the nudge, the model of who gets offered must also be good,
because the estimate isn't doubly robust (incremental-identify-reading, incremental-fit-reading).
I could not state the condition on model accuracy for the screen and raise in plain words; the page
doesn't give one.

**Q5. Which lines would you change to run this on your own data?**
Guess, not stated by the page: the data-loading line (`navigation_data(...)`, data cell), the
column names in `PointTreatment(...)` (identify, dose-identify), the rule lambda and its cut-off
(identify), `Incremental(2.0)` (incremental-identify), `Shift(0.5, cap=5.0)` (dose-identify), the
learners and `q_bounds` (regime-fit, dose-fit), and the protocol text (protocol, incremental-identify,
dose-identify). I'd drop everything with `law`, `truth`, `against_truth`, and `population value`.
The page gives no hint which lines are demo-only, and builds the protocol by editing
`navigation_protocol()`, which I won't have. Counts as unanswered from the page.

**Q6. What should you not conclude from this page?**
- Don't rank the proposals by their numbers; their reference worlds differ, and the raise is on
  another dataset and scale (plan, interpret).
- Don't carry the screen's value to another population or another risk cut-off (interpret).
- The nudge result is for the true current odds, not for a nudge the program runs with estimated
  odds (incremental-identify-reading, interpret).
- The raise is not a dose-response value and not valid for another capacity (interpret,
  failure-reading).
- The refit checks and stress surfaces do not test unmeasured confounding and are not bounds
  (refute-regimes-reading, sensitivity-reading, sensitivity-other-reading).
- The intervals' coverage on one synthetic draw is not proof the method is reliable
  (regime-fit-reading, method-evidence).

**Q7. Why does comparing "offer everyone" with "offer no one" not answer the office's questions,
and what does each of the three proposals need from the data to be estimable?**
Offer-everyone vs offer-no-one (the ATE) describes a policy the office can't staff. Because the
effect grows with risk, the screen's value depends on which patients it selects and can't be
derived by scaling the ATE (plan "Why the ATE ..."; data-reading shows the screen keeps 0.648 of the
ATE). The nudge doesn't assign anyone a fixed arm; teams keep their judgment and patients can still
end up offered or not (plan, incremental-identify-heading). The raise moves each patient from their
current intensity, not to one fixed intensity for everyone (plan).
What each needs: all three need consistency, no interference, and no unmeasured confounding given
the recorded baseline variables (plan). The screen needs flagged patients to have some chance of an
offer and unflagged patients some chance of usual support in current practice, plus models of the
score and of who gets offered (identify-reading, regime-support-reading). The nudge needs no
positivity, but needs a good model of current offer probabilities, because the estimand is built
from them (plan, incremental-identify-reading). The raise needs a recorded continuous intensity, the
raised intensity to occur in the data for patients like each one ("positive density given W"),
an estimate of how intensity is distributed given the covariates, and a capacity fixed in advance
(plan, dose-identify-reading, shift-support-reading).
Weak spots: I had to read "no static contrast describes that world" and "support for that dose at
every W" (plan) through later cells to make sense of them, and "density" is not explained.

## Structure

From headings alone: a scenario with three proposals; "The situation" and "The causal graph"
(data and assumptions); "The problem" (definitions); "The method" (which tool); then a set-up step,
the data, and for each proposal a run of steps (write protocol, identify, estimate, check support);
then refutation, generated outcomes and sensitivity checks; then method evidence, interpretation,
and next steps. It reads as a 16-step procedure rather than as "here's the answer, here's how to get
it, here's how sure we are".

Headings that did not predict their content:
- "The problem": it is formal estimand definitions and two assumption tables, not the business
  problem.
- "The method": a design table of library classes plus a glossary.
- "What identifies each estimand", "Step 4: identify the regime contrasts", "Step 7: write the
  protocol, then identify the nudge", "Step 10: write the protocol, then identify the policies":
  "identify" has no meaning to me.
- "Step 3: write the protocol": not clear why a protocol is needed to get an estimate.
- "Proposal 1: the screen, a known regime", "Proposal 2: the nudge, an incremental intervention",
  "Proposal 3: the raise, a modified treatment policy": the subtitles are method names I don't know.
- "Step 12: the cap is part of the question": turned out to be an estimate of the cost of the cap.
- "Step 14: refutation, what a refit can show", "Step 15: generated outcomes": I couldn't predict
  either, and after reading I still couldn't say what they showed.
- "The stress surface of the screen": unknown term.
- "Method evidence": about registered studies and review probes, not the evidence for the answer.

"At a glance": there is none. No answer appears before the code. The first clear answer is in
regime-fit-reading (around Step 5), and the summary for all three proposals is the second-to-last
section, "What the results mean for the office".

## Top five changes

1. Open with the answer: one short paragraph per proposal with its estimate, interval and a
   plain-units reading (for example, "about 5.6 percentage points of the maximum score"), what it is
   compared against, and a sentence saying the page cannot rank screen against nudge and why.
2. Explain TMLE, estimand, counterfactual, confounding, positivity and the ATE in plain words the
   first time each appears. Replace the formula table with sentences, and use "the outcome model"
   and "the model of who gets offered" instead of Q and g. Drop or put in Details: influence curve,
   clever covariate, targeting, back-door path, Riesz representer, plasmode, Kish, registry.
3. Separate demo-only code (population values, `law`, `against_truth`, the synthetic generators,
   probe results) from the analysis I would run, and mark the lines to change for my own data,
   including how to write a protocol without `navigation_protocol()`.
4. For each output, say what to look at and what value would be a problem, then what to do. Keep the
   readings short instead of re-typing the output. Hide or explain the jargon in the summaries
   (identification blocks, "experimental", "VERDICT: none", score load, Kish). Several of these are
   library outputs and may need the library to print plainer text.
5. Cut Steps 14 and 15, or move them to a Details block with one sentence each on what they can and
   cannot show. Keep one sensitivity analysis with a plain reading of whether the result holds up
   to a plausible unmeasured confounder. Replace the 16 numbered steps with landmark headings such
   as "Is offering only to high-risk patients enough?", "What if teams offered more often?", "What
   if navigators did more per patient?", "How much can we trust this?".

