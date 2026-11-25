# Persona review: assessment.md (data scientist, has a fitted result, reports tomorrow)

## 1. Flags

**Check a fitted result (intro)**
- "TMLE, the default method": the acronym is never spelled out. I can work out what it does from the next sentence, so this is minor.
- "a fitted result stores what it takes to check them": the opener spends three sentences on theory before the page says what I should do. Minor; the third paragraph does answer the caveat question well.

**Run every check at once (the printed report)**
- The output block repeats itself. Lines "Assessment of the fit ... outcome and treatment models" print a second time after Notes. I cannot tell whether `summary()` really prints twice or this is a paste error. Blocking (I would think my own output is wrong).
- "unmeasured confounding" and "robustness value" rows have identical text. The prose ("repeats that number on its own") explains it only two sections later. Minor.
- "see report.report('elements')" / "report.report('contour')": my variable is `battery`, so what is `report`? The prose later says `battery.report(...)`, but the output itself does not. Blocking.
- Not run rows: "DR-TMLE corrections: the fitted method does not use the correction system" and "the identified functional has no observation mechanism: missingness_tilt requires a fit with missing outcomes". This is library vocabulary with no plain meaning. The prose glosses it only as "missing-outcome analyses on complete data". Blocking for reading the output, though the prose says I can ignore it.
- "not run by default because it retargets the fit": "retarget" is defined later ("reruns the correction step (a retarget)"). Minor.
- "Look first at the header ... For a manager, the header is the summary": a clear reading. No flag.
- "one such estimating equation per estimate": "estimating equation" gets only a loose gloss. Minor; the conclusion ("needed for the standard error ... does not show that the standard error is right") is plain.

**Read the confounding rows**
- "two strengths, each a share between 0 and 1": the definitions are dense ("share of the outcome's variation, left after adjusting"), but I can follow them. Minor.
- "3.52 ... and 3.34 to pull the interval to no effect": both numbers are restated, though only the interval one changes the conclusion. Tell (output restated).
- "Neither number has a fixed cutoff": honest, but I am left without a verdict until I read another page (the benchmark). Blocking for Q2. I cannot say "robust" or "fragile" from this page alone.

**Run the slower checks before you report**
- "It skips two slower kinds of check" is followed by a list that includes the covariate benchmark and the planted confounder. The report said those two were skipped because they need arguments, not flags. So which ones do the flags actually run? Blocking (step purpose unclear).
- Worst-case bounds bullet: "It counts as a refit because it fits extra regressions on the fit's folds ... without refitting the estimator", while the report says "refits the models". This contradicts itself and stacks qualifiers. Tell (stacked qualifiers) + minor.
- "Choose values near the strengths of your recorded covariates, which Sensitivity analysis shows how to read": I do not know what grid values to type without leaving the page. Blocking (code I must change with no usable hint).
- The code uses `("W1", "W2")`, but the output shown uses `discharge_risk`, `prior_utilization`. This is explained in the prose, so minor.
- New rows output: "cap on extreme weights ... moves by at most 0 (0 std. errors)" has no reading in this section. Minor. "covariate benchmark see report.report('benchmark')" and "worst-case bounds see report.report('marginal_bounds')" have no reading on this page, and the refutation table is not shown at all ("compare each mean with the expected column"). Blocking: these are the checks the page says to run "before you report", and I cannot read their results here.

**What each status means**
- "the status contract", "cost flag", "`warning` uses an existing diagnostic rule": library vocabulary. "Existing" relative to what? Blocking (minor impact; I mostly need "failed and warning need attention", which is clear).
- "`estimand`, the name of the estimate as `result.estimates` lists it": acceptable.

**Run one check at a time**
- `influence()` reading: "(the Kish count)", "SE uncertainty ... above 0.125, close to 64 effective rows" is hard to parse: is 0.125 a threshold on SE uncertainty, and how does it relate to 64 rows? "A fit of a treatment over time also warns ... (SparseInfluenceWarning)" is an aside I don't need. Minor; the conclusion "a few rows do not drive this estimate" is plain.
- The opening "Most rows ... are also calls of their own" leaves unclear why I would run these after `assess()`. Minor.

**Check covariate balance**: clear. The term is defined, there is a 0.1 threshold, a reading, and a limit. No flag.

**Tells elsewhere**
- "X, not Y" habit: "A skipped row is not a failure", "It does not show that the effect is causal", "not a cost flag", "not the generic overlap function". Tell, mild (four or five instances).
- Narration: "[More on rows that did not run](#...) gives the details." Tell, mild.
- Backticks on every token: Go deeper sections (`nuisance.repeat_spread`, `calibration_omission`, ...). Tell.
- Abstract vocabulary in output: "the identified functional", "observation mechanism", "correction system". Tell.

**Go deeper** (optional): mostly reference-dense but readable. "How concentrated the weights are in each equation" ($w_i H_{ij}$, "Kish load ratio", "targeted rows") and "More on rows that did not run" (the refusal taxonomy) are close to unreadable even for a reader who chose to go there. Minor.

## 2. Quiz

- **Q1.** Whether a fitted result's estimate was computed soundly, and how strong a missing confounder would have to be to change the answer. The intro says the checks ask "whether the two models predict well, whether the weights are extreme, whether the correction step finished its job, and how strong a missing confounder would have to be."
- **Q2.** "8 checks ran and none needs attention" (Run every check at once: "For a manager, the header is the summary"). That means no problem with how the estimate was computed. It does not prove causation (intro: "A clean report says ... It does not show that the effect is causal"). I can add that a hidden confounder would need both strengths around 0.51, about half on each side, to erase the effect (Read the confounding rows). I cannot call that "robust" without the benchmark ("Neither number has a fixed cutoff"). The page also says to run the refutation tests and the benchmark first, and it does not show how to read their results.
- **Q3.** The estimate depends on two models and on weights that can be extreme. A bad model, extreme weights, or an unsolved correction step would make it or its standard error misleading (intro: "a row with a near-zero chance gets an extreme weight"; "equations solved": "needed for the standard error to describe the estimate"). A missing confounder could also move it.
- **Q4.** Conditions: every confounder is among the adjusted covariates (intro); the treatment model is close to right for the correction to remove bias (intro: "when the treatment model is close to right"); predicted chances are not near 0/1 (overlap row). The checks cannot confirm the first: "no check can see a variable the data do not hold." They also cannot show the standard error is right ("does not show that the standard error is right"), and the calibration slope "cannot detect a wrong model" (Go deeper).
- **Q5.** In the full call (Run the slower checks): `result`, the `("W1", "W2")` covariates ("Replace W1 and W2 with covariates of your own"), the grid values `treatment=(0.0, 0.1), outcome=(0.0, 0.5)` ("Choose values near the strengths of your recorded covariates"), and optionally `random_state`. The first `battery = result.assess()` needs no change.
- **Q6.** That the effect is causal (intro). That a skipped row means failure ("A skipped row is not a failure"). That the standard error is right because the equations solved. That a given strength or E-value is "robust enough" ("no fixed cutoff"). That balance covers covariates you did not adjust for ("it ignores covariates you did not adjust for"). From Go deeper: that a calibration finding says anything about bias.
- **Q7.** Because it fits extra regressions (a "refit") and so is slow. `assess()` with no flags "fits no new model, so it is fast" (Run the slower checks; report: "not run by default because it refits the models"). Ask with `include_refits=True` on `assess()` or call `result.sensitivity.marginal_bounds()` directly (Notes [1]).

## 3. Structure from headings

Check a fitted result > Run every check at once (Read the confounding rows; Run the slower checks before you report; What each status means) > Run one check at a time (Check covariate balance) > Go deeper (calibration slope; other single checks; combined report; costs; rows that did not run; balance over time; model report on other fits; repeated cross-fitting; weight concentration; weight-cap curve; score tolerance).

The main path is clear from the headings: run all, read rows, run the slow ones, read statuses, then single checks. Headings that did not predict their content:
- "Run the slower checks before you report": it also lists checks that are skipped because they need arguments (benchmark, planted confounder), not because they are slow. It does not tell me how to read their results.
- "Run every check at once": the default does not run every check. Eight of sixteen are "Not run".
- "Check covariate balance": it sits under "Run one check at a time", but `covariate_balance(result)` is not part of the report at all. That is fine, but the heading gives no sign that it is outside `assess()`.
- "Read a calibration-slope finding" sits under Go deeper but is linked from the main path. Readable.
- "Other single checks": it covers `run_all()` and seed defaults too.
- "More on the combined report": in practice it is mostly about argument refusals for `score_equations`.
- "How concentrated the weights are in each equation": it turns out to be about the `group_score_load` table and its limits, not a plain weight-concentration reading.
