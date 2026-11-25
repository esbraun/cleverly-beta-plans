# Persona review: refutation page (data scientist, first time with causal inference and cleverly)

## 1. Flags

**Try to break the result (intro)**
- blocking: "It cannot show that no confounder is missing". "Confounder" is never defined, and the whole limit of the page depends on it.
- blocking: "information leaking between rows" and "a wrong setting". I don't know what these mean for a causal fit or how a test would show them.
- minor: two ways to call it (`result.diagnostics.refute` vs `cleverly.validation.refute`) before I know what it does.

**Run the default checks**
- blocking: the code builds a new `ate_result` from `make_linear_ate`, but I came with my own fitted result. Nothing says "skip this if you already have a result" or which lines (`gaussian_frame`, `outcome=`, `treatment=`, `adjustment=`, the learners) to change for my data.
- blocking: `PointTreatment`, `adjustment=`, `ATE()`, `outcome_learner`/`treatment_learner`, `cross_fit=False` get no plain meaning. Why is there a treatment model at all?
- blocking: "the estimate named by `estimand`, `"ate"` by default". "Estimand" isn't defined.
- blocking: `print(report.summary())` shows no output, and nothing tells me what this fit printed or whether it passed.
- blocking: "0 for a difference, or 1 for a ratio, read on the log scale". What does "read on the log scale" mean for me?
- blocking: "a fit over time always draws a whole treatment history (`"markov"`)", "On a fit over time, `noise_nodes=True`...; a fit of one treatment refuses it". "Fit over time", "treatment history" and "nodes" are all undefined.
- blocking: "a new random split of the rows into folds". I know CV folds, but why does an effect estimate use folds, and how does that relate to `cross_fit`?
- minor: "so the call costs about 60 fits". Is that seconds or hours? No sense of time.

**Read the report**
- blocking: no example report is shown, so "the mean and SD of the refits, what to expect of them, and the result" has nothing I can look at. What value of the t statistic or "moved in standard errors" should worry me?
- blocking: "only where a simulation study or an exact reference backs it for this kind of fit". Will *my* fit get a verdict? I'm sent to the technical reference to find out.
- blocking: "A level, such as the mean outcome of one arm or the natural course (`NaturalCourseMean`)". "Level", "arm" and "natural course" are undefined.
- blocking: "In a combined report the row then defers on `tests`". I can't parse this.
- minor: the advice about `bool(report)` raising `TypeError` is useful but buried mid-paragraph.

**Check against a known answer**
- blocking: "coverage", "a bias within 0.20 standard deviations of the draws" and "its 95% interval lies inside its band" lack a plain reading. Standard deviation of what: the outcome or the estimates?
- blocking: "That call refits 400 times". How long will that take? Did this example pass? The summary gets described, but no result is shown or read.
- blocking: "child seed, estimate, standard error, family, or refit failure". "Child seed" and "family" are undefined.
- minor: `EquivalenceBands` is named with no example.

**Which outcome to declare**
- blocking: `q_bounds`, "cross-fitted `TMLE`", `adjustment_scale`, "an event over time", "competing events". `TMLE` first appears here, undefined. I can't tell which row I'm in.
- blocking: "default logit link", `link="identity"`, "an intercept and an effect that keep every row's chance between 0 and 1". No example values or code are given.
- blocking: "takes the same value at every row of the generated data". Why does that matter for the SE ratio?

**Which fits take a generated outcome**
- blocking: "collaborative TMLE, `DRTMLE` or `AdaptiveIPTW`", "regimes, policies and working-model coefficients", "incremental target", "continuous dose", "structural nested mean model", "continuous-time survival fit", `n_folds=1` are all undefined. I can't find my row.
- minor: the "what prints" cells are long sentences inside a table.

**Check for hidden bias with a control**
- blocking: "shares the confounding of your real outcome". I need a plain example of such an outcome to know whether I have one.
- blocking: `negative_control_floor` has no plain meaning or typical value. "Node `future_treatment_node + 1`" and "history the fit adjusts that treatment for" are undefined.
- blocking: there's no code example, and I don't know how to pass the array (a column name or a numpy array?).

**How stable is the estimate**
- blocking: "keeps that person's fold and the fit's seeds, so the shift... carries no noise". I don't know why this matters or what shift is large.
- blocking: "assess estimate stability under declared covariate error", "rebuild its complete indicator block", `DEFAULT_TESTS`, "tail probability", `EmpiricalInclusionRule`. Why would I add noise to covariates, and how do I read the result?
- minor: the second half reads like a different author (line 201 onward), and the heading doesn't mention measurement error.

**Count the refits first**
- minor: "a drawn fold where a binary target has one class needs no model" is opaque, but it's harmless.

**Refute a sample of a large fit**
- minor: "stratum" is undefined. Otherwise clear.

**Tells**
- tell (X, not Y): "The test checks the code path, not the confounding in your data"; "never those of the full fit". These are mild. Keep the first, since the contrast is the point there.
- tell (repeated defensive caveats): "with no pass or fail" / "no pass or fail" / "without a verdict" appear about ten times. The link to "refutation operations" appears about ten times too.
- tell (abstract vocabulary): "Each test reads up to three numbers", "A reading passes", "descriptive readings", "reads the bias alone".
- tell (runs of one-idea sentences): lines 201-203 ("Use bootstrap measurement error... The operation samples rows first. It then perturbs...") and lines 224-228.
- tell (narration of the page): "The two tables list every test and every argument of `refute()`."
- tell (stacked qualifiers): "declare `link="identity"` with an intercept and an effect that keep every row's chance between 0 and 1, or run `plasmode`, which reads all three for every target on a fit that reports an interval".
- tell (backticks on every token): dense in "Run the default checks" and both tables.

## 2. Quiz

**Q1.** Whether my fitted result breaks when the problem is changed so the right answer is known, which can expose a bug, leakage or a wrong setting. Source: intro, "changes the problem so that the right answer is known in advance... It can expose a bug, information leaking between rows, or a wrong setting." Correct.

**Q2.** Only partly answerable. Placebo: with the treatment shuffled, the refits should average near zero effect ("the refits should show no effect"). Noise column: the estimate barely moved ("prints how far the estimate moved, in standard errors"). Subset: the spread matched the SE ("should match what the standard error predicts"). The page shows no output and gives no threshold for "barely" or for the t statistic, so I couldn't put numbers on it. Partial.

**Q3.** These checks cannot show that no confounder is missing. Sources: intro, "It cannot show that no confounder is missing, which is the question sensitivity analysis asks"; Run the default checks, "checks the code path, not the confounding in your data"; control section, "a zero estimate does not prove that nothing is missing". Correct, but "confounder" is never defined.

**Q4.** A pass or fail means something only where "a simulation study or an exact reference backs it for this kind of fit" (Read the report). A negative control must be "an outcome that the treatment cannot affect but that shares the confounding". The future-treatment control must be measured before the later treatment ("The code cannot check when the control was measured"). The checks cannot detect a missing confounder (intro). A sampled check "can miss a problem that only shows with more data" (Refute a sample). The page has no single statement of these conditions, so I had to assemble them. Partial.

**Q5.** No supporting text. I'd guess: drop the setup block and use my own result in place of `ate_result`, or change `gaussian_frame`, `outcome="Y"`, `treatment="A"`, `adjustment=(...)` and the learners. The page never says so. Wrong (unsupported).

**Q6.** That nothing important is missing from the adjustment set ("cannot show that no confounder is missing"). That the data are free of confounding ("checks the code path, not the confounding in your data"). That a zero negative control proves nothing is missing (control section). That a sampled pass holds at full size (Refute a sample). Correct.

**Q7.** Under the default logit link, a nonzero effect differs from row to row, and the SE ratio and coverage print only when the quantity is the same at every row. To get all three readings, declare `link="identity"` with an intercept and effect that keep every row's probability in [0, 1], or run `plasmode`. Source: Which outcome to declare, "The standard-error ratio and the coverage print only when... Under the default logit link... For all three readings on a yes/no outcome...". Correct, though I couldn't write the declaration without an example.

## 3. Structure from headings

From the headings alone I'd expect: an intro on breaking the result, then running the defaults, reading the report, known-answer checks (which outcome, which fits), a control-based bias check, stability, cost, then advanced material (checkpointing, sampling, a reference table).

Headings that didn't predict their content:
- "How stable is the estimate": half of it is about measurement error in covariates, which the heading doesn't suggest. It's also a question without a question mark.
- "Read the report": no report is shown. The second paragraph is about which estimates refuse the placebo.
- "Check for hidden bias with a control": also covers `future_treatment`, a different test that only applies to fits over time.
- "Which fits take a generated outcome": I expected a yes/no list, but it's a dense matrix of method names I don't know.
- "Run the default checks": also holds the dataset and fit setup, plus option details for fits over time.
