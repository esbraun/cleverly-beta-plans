# Persona review 2 (fresh isolated Opus medium reviewer, verbatim; page at cbb1ab8)

# Reader review: collaborative-tmle.ipynb (persona: data scientist, no causal-inference training, must brief a manager tomorrow)

## 1. Flags

### Blocking

1. **`title`, `At a glance` (prose).** "Collaborative TMLE", "standard TMLE", "estimate stays on target if either of its two models is", "A bound on the standard estimate". The page does not explain TMLE until `tmle-heading`, so in the summary I don't know what TMLE is, which two models are meant, or what a "bound" is. "Readiness" also shows up before `plan` introduces it.
2. **`At a glance` and `interpret` (prose).** "a missing confounder a little more tied to the offer than readiness could pull the lower end of its interval to zero". The condition is missing. `sensitivity-reading` says this only holds *at readiness's success-side strength* (a weight-side strength of 0.058, about 1.3× readiness's). As written, a manager would hear a weaker claim than the one the page supports.
3. **`interpret` (prose).** "real standard errors should be grouped by day, as the grouped-patients example shows". This says the interval I would report is probably too narrow. The page doesn't say by how much or whether to rerun before reporting, and `At a glance` leaves the caveat out completely. I can't tell whether "9 to 20 points" is safe to give my manager.
4. **`plan` (prose).** "Without it, adjusting is still valid but costs precision, so the analysis keeps it." Read literally, "costs precision, so keeps it" doesn't follow. The real reason is the dotted path in the previous sentence. Q7 depends on this sentence.
5. **`identify` output.** "E_W[E(transition_success | transition_navigation=a, W)] … for a in [1]", "almost surely", "explicit-adjustment". `identify-reading` explains `Y^a` and the averaging. It does not explain `E_W`, "almost surely", "for a in [1]", or what "explicit-adjustment" means.
6. **`tmle` output.** "psi", "outcome family: binomial; fluctuation: logistic (iterative)", "data f2d08ca0daecfd33 | folds e36af2092414a1d7". The reading covers truncation, fluctuation (vaguely: "the form of the correction step") and ATT/ATC. It never says that `psi` is the estimate, and the hashes and "binomial" get no explanation. The reading also doesn't say where the cap values 0.01765/0.9823 come from.
7. **`collaborative-reading` (prose).** "a large gap warns of a wrong one … the gap stayed below 0.038 on 95% of draws, but that cut-off holds only for this design". On my own data I would have no threshold and no next step if the gap is large. The page tells me what to watch for but not what to do about it.
8. **`assessment-reading` (prose).** "No check tests whether the outcome model has the right form." Collaborative TMLE's main condition can't be checked, and the page gives no substitute, such as a residual or calibration check, or a comparison with a flexible model. What should I do to gain confidence?
9. **`sensitivity-heading` / `sensitivity` code / output.** "nu^2, an input to the bound: 8.042", "one-sided 95% limits". Main text never explains `nu^2`; only the Details block does. "One-sided" limits are also explained only in Details. Why is `nu^2` printed in the main output?
10. **`sensitivity-reading` (prose) and `sensitivity` code.** "(0.0005 on the benchmark's scale, 0.0074 at staffing's share)", "The benchmark's weight-side value is the gain … its share … is gain / (1 + gain)". There are two scales for one quantity, and the reason only appears in Details. I can't tell which number to quote. The `tipping` bisection's purpose is clear, but it is heavy code for a reader.
11. **`sensitivity-reading` (prose).** "It covers the standard estimate only, and the collaborative one sits closer to zero." The headline answer (collaborative, 15 points) has no sensitivity bound, so the page reports one estimate and assesses robustness on another. It needs one plain sentence on what this means for the headline claim.
12. **`sensitivity` code.** `readiness, staffing = records["baseline_readiness"], records["navigator_staffing"]` and the three `tipping(...)` lines. Column names are hard-coded, and no comment says to change them or how to choose which characteristics play the "readiness" and "staffing" roles in my own data. Only `records = …` has a "For your own data" hint.
13. **`stress-intro` / `stress` code / `stress-reading`.** `ConfounderStrengthGrid`, `simulated_confounding`, "So no cell here is a confounding scenario". The code names say confounding and the reading says it isn't confounding, so I don't know why this step is on the page or what decision it informs. The intro's "shows how much each estimate reacts to mislabeled data" doesn't connect it to my question.
14. **`stress` output / `stress-reading`.** "strength of each recorded characteristic (share of predicted classes that change)" … "on a scale that does not match the grid's". The page prints a table and then tells me it can't be compared with the grid. "Share of predicted classes that change" is never explained.
15. **`collaborative` code.** `ParametricMechanism(degree=3)`, `strategy="oat"`, `oat_design="per_arm"`. No hint whether I would change these for my own data. That matters because `collaborative-heading` says an interval exists only for this learner pair.
16. **Evidence I can't open (prose, Details in `refutation`, `sensitivity`, and `method-evidence`).** "`reviews/notebook-review/probes/collaborative-tmle-refuters/probe.log`", "`reviews/notebook-review/probes/collaborative-tmle-oat/truth.log`", "`reviews/notebook-review/probes/collaborative-tmle-oat/`". These are repository paths, not links a reader can follow. The 2,000-draw table in `method-evidence` rests on one of them.

### Tells

17. **Output restated digit by digit (prose: `evalue-reading`, `sensitivity-reading`, `generated-reading`, `stress-reading`).** "Standard TMLE puts the risk ratio at 1.397 and collaborative TMLE at 1.361, with E-values of 2.14 and 2.06, and 1.74 and 1.71 for the interval limits"; "(`se_ratio`, 0.9735 and 1.023) … (`coverage`, 0.94 and 0.95)"; "-0.1665 … -0.1355 … 0.4267 … 0.3727". Each reading should give one number and a conclusion.
18. **Repeated defensive caveats (prose: `At a glance`, `collaborative-heading`, `collaborative-reading`, `assessment-reading`, `interpret`).** "collaborative TMLE needs its success model to be right" / "The price is that the outcome model must be right" / "a small gap does not show that the outcome model is right" / "No check tests whether the outcome model has the right form" / "a right outcome model". This caveat is the page's key one, but it appears five times with no added action. The "simulation we ran … holds only for this design" and "one simulated sample does not show …" caveats repeat in the same way.
19. **Stacked qualifiers (prose: `collaborative-reading`).** "In a simulation we ran with data like these and the right models, the gap stayed below 0.038 on 95% of draws, but that cut-off holds only for this design, and a small gap does not show that the outcome model is right." The same pattern appears in `method-evidence`: "inside a correct parametric outcome model it is at least as efficient".
20. **Narration of the code (prose: `sensitivity-heading`, `evalue-intro`).** "The code also measures each recorded characteristic's strengths, bounds the estimate …, and searches for …"; "The code converts each fit's two success rates into a risk ratio without refitting."
21. **Abstract vocabulary (output in `evalue`, code in `generated`, prose in `collaborative-reading`).** "No calibration covers this configuration"; `generated_law`; "holds only for this design". The output line never names which configuration it means.
22. **Heavy backticks (prose: `refutation-reading`, `collaborative-heading`, `generated-reading`).** "`refuted_sd` against `scatter`). The `verdict` column reads `descriptive`: `cleverly` gives …". This is moderate, not extreme.

### Minor

23. **`tmle` code.** `LogisticRegression(C=np.inf, max_iter=1000)`. Nothing says that `C=np.inf` turns off regularization.
24. **`tmle-heading` (prose).** "Both models are logistic regressions in the form of the simulated data". With real data I won't know the form, so the page should say how to choose.
25. **`protocol` output / `protocol-reading`.** "composite strategy", "interference unit", "support consistency". These appear before `identify-reading` defines consistency and interference. "the program's shared description, `navigation_protocol()`" is also unclear: whose description is it?
26. **`identify-reading` (prose).** "'Positivity', called overlap here". Does "here" mean this page or this library?
27. **`failure-reading` (prose).** The reading never mentions the output row "share at the cap" (0.0100 vs 0.0000).
28. **`generated` output.** "bias 0.0547 in (-0.0433, 0.1527)". The reading explains the band but not the interval in parentheses. `level L2` comes from `test.rung`, and the page never says what the other levels are.
29. **`evalue` output / reading.** Only collaborative prints a "limit:" note, and the page doesn't say whether standard TMLE's limit is covered by a study.
30. **`where-next` (prose).** "DR-TMLE, a variant that keeps the interval valid in some such cases". This is vague about which cases.
31. **`method-evidence` (prose).** "the selector strategies". The term is never defined.
32. **Ordering (structure).** The E-value and the stress test come after "What we can and can't conclude", so the conclusion doesn't take them into account.

## 2. Quiz

**Q1. What decision or question does this analysis answer?**
Would offering the navigation program to every eligible patient going home raise the share with a successful 30-day transition, compared with offering it to no one? Cells: `At a glance`, `plan` ("how much the share of successful transitions would change if every eligible patient got the offer, compared with no one … average treatment effect").

**Q2. What is the answer, with its uncertainty, in manager terms?**
Offering it to everyone would raise successful transitions by about 15 percentage points, with a 95% interval of roughly 9 to 20 points. That comes from collaborative TMLE, 0.148 (0.093 to 0.204). Standard TMLE gives 16 points (9.5 to 23). The interval covers sampling variation only. Patients discharged on the same day share staffing, so the true interval is probably wider. The data are simulated (true effect 0.119). Cells: `At a glance`, `collaborative` output, `collaborative-reading`, `tmle-reading`, `interpret`.

**Q3. Why is the simple comparison wrong here?**
Offered patients were already readier, and readier patients succeed more anyway. The raw gap of 0.183 therefore mixes the program's effect with readiness and overstates the true 0.119. Staffing also differs sharply between groups because it drives the offer. Cells: `association` output, `association-reading`, `At a glance`.

**Q4. What must be true for the answer to be trusted, and which conditions can't the data check?**
- **No unmeasured confounding.** The three recorded characteristics capture every common cause of offer and success. The data can't check this. Cells: `plan`, `identify-reading`, `At a glance`, `interpret`.
- **Consistency (the offer means the same for everyone) and no interference.** These rest on judgment, not data. Cells: `identify-reading`, `interpret`.
- **Positivity/overlap.** Every kind of patient had a real chance of either option. The data can partly check this. Cells: `identify-reading`, `assessment-reading`.
- **For collaborative TMLE, a correct outcome model.** No check tests this. Cells: `collaborative-heading`, `assessment-reading`, `interpret`.
- **Independent patients.** This is probably violated, because errors should be grouped by day. Cell: `interpret`.

**Q5. Which lines would I change for my own data?**
- `data`: replace `frame = draw_discharges(...)` with `pd.read_csv(...)` and drop every `truth` line. That includes the `population ATE` prints in `association` and `collaborative`. Cell: `data` comment.
- `association`: the `covariates` list.
- `identify`: the outcome and treatment names. Cell: comment.
- `protocol`: build `StudyProtocol(...)` with the ten fields. Cell: comment.
- `tmle`: choose an outcome model, and use `CrossFitting(n_folds=5)` with flexible learners. Cell: comments.
- `sensitivity`: `records` over every recorded confounder. Cell: comment.
- `generated`: `intercept` and `effect`. Cell: comment.

There are gaps. Nothing guides the hard-coded `records["baseline_readiness"]` and `records["navigator_staffing"]` lines in `sensitivity` (flag 12), or the collaborative learner settings (flag 15). Per `collaborative-heading`, other learners give no interval.

**Q6. What should I not conclude?**
- That the interval already accounts for patients sharing a discharge day. Cell: `interpret`.
- That staffing doesn't affect success. Cell: `interpret`.
- That no hidden confounder exists. Neither the refutation checks nor the AUCs detect one. Cells: `refutation-heading`, `assessment-reading`.
- That a small gap between the methods proves the outcome model right. Cell: `collaborative-reading`.
- That one simulated sample shows how the methods perform in general. Cell: `interpret`.
- That the sensitivity bound covers the collaborative estimate. Cell: `sensitivity-reading`.
- That the E-value is a bias bound. Cell: `evalue-reading`.
- That the stress grid's cells are confounding scenarios. Cell: `stress-reading`.
- That ATT/ATC are answered. Cell: `tmle-reading`.

**Q7. Why keep navigator_staffing, what does it do to standard TMLE, and when to choose collaborative TMLE?**
- **Why keep it.** A path from staffing to success through rushed discharges can't be ruled out, and with that path staffing is a confounder. If there is no path, adjusting is still valid but costs precision. Cells: `At a glance`, `plan`, `protocol` (assumption rationale). The `plan` wording is confusing (flag 4).
- **What it does to standard TMLE.** Staffing strongly predicts the offer, so the standard treatment model pushes about 14% of patients below 0.1 or above 0.9. That gives a largest weight of 29.8, an effective size of only 0.45 of the offered group, and 1% of patients at the cap. The result is a wider standard error: collaborative's is 0.815 times standard's. Over 2,000 simulated draws, standard TMLE's interval covered 93% instead of 95%. Cells: `failure-mode` output, `failure-reading`, `method-evidence`.
- **When to choose collaborative TMLE.** Choose it when a variable strongly predicts treatment but barely matters for the outcome, and you trust the outcome model. To get an interval you must use the `ParametricOutcome` + `ParametricMechanism` pair, because other learners give an estimate alone. If the outcome model is the part you trust least, use standard TMLE with flexible models. Cells: `collaborative-heading`, `method-evidence`, `where-next`.

## 3. Structure from the headings

The headings alone tell this story:
1. The question.
2. The data.
3. Why the naive comparison fails.
4. Set up the analysis.
5. Estimate two ways: standard, then collaborative.
6. Why they differ: staffing and the treatment models.
7. Check the fit.
8. Stress the result.
9. Missing-confounder sensitivity.
10. Conclusions.
11. A "Go deeper" block: method evidence, a known-effect test, the E-value, and a mislabeling stress test.
12. Where next.

This is a sensible arc.

These headings did not predict their content:
- **"Set up the analysis"** covers both the optional protocol and the `identify` step, which has no heading of its own and is where the assumptions appear.
- **"Mislabel offers and outcomes on purpose"** matches its intro, but the code calls it `simulated_confounding` and the reading says it isn't a confounding scenario. Its place among the confounder-sensitivity material is misleading.
- **"The data"** starts with seeds and imports before any data.
- **"Check the fit"** is mostly about the treatment models' AUC, which the page then says is *expected* to be poor. It does not say how to check that the outcome model is right, which is the fit that matters for collaborative TMLE.

**Did "At a glance" give the answer before any code?** Yes: 0.148, about 15 points, 95% CI 0.093 to 0.204, alongside standard TMLE's 0.163 and the naive 0.183. It still falls short in three ways:
- It uses "TMLE", "two models" and "bound" before defining them.
- Its confounder-bound sentence drops the condition it needs (flag 2).
- It leaves out the day-level grouping caveat, which `interpret` says should widen the interval (flag 3).
