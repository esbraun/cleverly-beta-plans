# Persona review: results-assessment ("Read and save results")

Reader: data scientist, 5 years, Python/sklearn, no causal-inference training, holds a fitted result, must report tomorrow.

## 1. Flags

### Main path (before "Go deeper")

1. **blocking**: Bootstrap section, "such as the fit above of the average effect on a yes/no outcome, which reads `supported`". The fit above is the quickstart's continuous `transition_score` (LinearRegression, "Outcome: transition_score (continuous)"). Is my bootstrap label `supported` or not? The page contradicts itself, or "the fit above" means some other fit I never saw.
2. **blocking**: Change the level or add a bootstrap, "Here `study` is the `CausalStudy` you built". I came with a fitted *result*. The page never says how to get the study back from a result, or whether I have to rebuild it.
3. **blocking**: Read the support label, "The package holds a fixed list of rows, each pairing a kind of fit ... with a simulation study". "Row" already means a data row and a summary-table row on this page. Here it means a catalogue entry. I re-read this three times. That is library vocabulary with no plain name.
4. **blocking**: Read the support label, "makes no coverage claim". "Coverage" is first explained in Go deeper ("counts how often the interval holds the truth"). On the main path I need it to understand what `supported` promises.
5. **blocking**: Read the support label, "no simulation evidence for the interval, the band, or the derived value you read". "Band" is defined only in the next section, and "derived value" only in Go deeper ("a ratio or a contrast").
6. **blocking**: Reading a summary, "`Out-of-fold predictions: no` means both models were fitted and scored on every row (`cross_fit=False`)". My result says `no`. Is that worse? The notes paragraph says a note flags "the models were fitted and scored on the same rows", which suggests it is a concern, but the page never says whether it weakens the interval or whether I should refit.
7. **minor**: Reading a summary, "this cap on extreme weights changed no patient here". Nothing in the printed output shows this. Is it the absence of a note? Say so.
8. **minor**: Reading a summary, "predicts the score from the offer". "The offer" means the treatment, but only someone who read the quickstart knows that.
9. **minor**: Reading a summary, "`summary(detail="full")` adds ... the settings that change how to read the numbers". Vague. Which settings?
10. **minor**: Read the support label, "the label names the study and states its limits". I don't know what "limits" means here (sample size? learners?) or where I would see them.
11. **minor**: Confidence intervals, "comes from how much each row moves the estimate". Interesting, but I can't tell if it matters to me.
12. **tell (stacked qualifiers)**: Confidence intervals, first paragraph: "In a TMLE fit without clusters, the interval of the mean of a yes/no outcome is built on a scale that keeps it between 0 and 1 ... widened on the side where a skewed outcome makes misses more likely ... `att`, `atc` keep the ordinary interval ... and so does a fit with clusters." Five cases in one paragraph on the main path. I only need to know that my interval may be asymmetric and why. The case list could go in a dropdown. Also, "misses" of what?
13. **minor**: Confidence intervals, "`df` column ... fewer than 250 of them ... and on a clustered fit below 40 clusters". Hard to parse. Two conditions are joined to one clause.
14. **minor**: Bootstrap section, "For a treatment given once with cross-fitting". "Given once" (as opposed to over time) is never explained. Also "in sample" is used as a term.
15. **minor**: Save and load, "a result keeps the rules, policy densities, and learners you wrote inline". I don't know what "rules" and "policy densities" are. "By reference / by value" is pickle jargon, but acceptable.
16. **minor**: Save and load, "Its statuses, reports, and cached checks can differ". I don't know which statuses. The advice "fit the analysis again" is clear, though.
17. **tell (narration of the page)**: intro, "This page reads a fitted result: its summary, its support label, its intervals, and how to save it." and "Each check prints a summary laid out like the one below: a header, a table, and numbered notes."
18. **minor**: The headings "Reading a summary" and "Read the support label" use different grammatical forms.

### Go deeper (optional)

19. **blocking (unreadable even by choice)**: What a loaded result can redo, paragraphs 3 to 5: "`refit_nuisances` slot", "`replayability.retarget_cached_nuisances`", "a `DRTMLE` fit with a guard ... refits its smaller (reduced) regressions", "`targeting="one_step"` with `reduced_crossfit="foldwise"`", "`point_replay_refit_configuration`". These are internal names stacked with no plain meaning ("nuisance" is never defined). I could not say what action to take.
20. **tell (abstract vocabulary)**: Run a coverage study, `my_law` and `dgp=`. The text gives a plain meaning ("simulates data like yours"), but the code names stay abstract.
21. **minor**: Where the label appears, final paragraph, "A restricted mean from a grid of check times needs its own kind". This is unrelated to anything earlier on the page, and "restricted mean" and "plan" are undefined.
22. **tell (backticks on every token)**: Result structure, What a loaded result can redo, and Limit the memory are dense with backticked names (for example "`point.plugin_std_error` and `point.plugin_interval`").
23. **minor**: Ratios table, "$f(0)$, so pass `wald_test(null=...)` when 0 is outside the domain". The default null being f(0) is surprising, and the page does not explain why.
24. **tell ("X, not Y")**: Used several times ("does not mean the estimate is wrong", "does not replace it", "not a `CausalStudy`", "not by parsing the printed name"). Each is defensible, so this is a mild flag.

## 2. Quiz

**Q1.** It shows how to read a fitted result's summary, its support label and its intervals, and how to save and reload it (intro: "This page reads a fitted result: its summary, its support label, its intervals, and how to save it"). In effect: what did my analysis estimate, how uncertain is it, and how far can I trust the interval?

**Q2.** Reading a summary: "In words: offering navigation raised the mean score by about 1.5 points, with a 95% interval from 1.42 to 1.60". Add the condition: "That sentence is causal only if the adjusted covariates include everything that drove both the offer and the score". If the label is experimental, add "no simulation study has checked this interval for this kind of analysis" (Read the support label). The page does not give a plain-words meaning of "95% interval" for a manager. I would rely on my own knowledge for that.

**Q3.** Confidence intervals: "it is not always the estimate plus or minus two standard errors". A yes/no mean is built "on a scale that keeps it between 0 and 1". A difference of two such means is built from the two means' intervals. A continuous outcome "uses a t distribution and is widened on the side where a skewed outcome makes misses more likely". With few degrees of freedom the t value exceeds 2 (`df` column).

**Q4.** `supported`: "the package holds a row for this kind of fit, backed by a simulation study that passed; the label names the study and states its limits". Its limits must match my setup, and the studies "checked 95% intervals" (Change the level). It "does not show that the effect is causal". That still needs the covariates to include every common driver (Reading a summary). `experimental`: "the package computes the estimate but makes no coverage claim". Either no row covers the fit or a condition applies, such as too few clusters. It "does not mean the estimate is wrong".

**Q5.** In Save: "Change the file name to your own". Drop the asserts. In Bootstrap: `study` (your CausalStudy), `outcome_learner`/`treatment_learner` and `cross_fit` ("give the call the learners and the `cross_fit` setting of your own fit"), `alpha`, and `n_bootstrap` ("use a few hundred"). In Coverage (optional): `my_law`, `fit_kwargs` column names, learners and `cross_fit`, `n`, `n_replicates` ("several hundred"). No line of the bootstrap code tells me how to get `study` from a result I already hold (flag 2).

**Q6.** Do not conclude causation unless all common drivers are adjusted, which "no data can check". A `supported` label does not prove causation. An `experimental` estimate is not wrong. A bootstrap interval does not replace the usual interval. Your own coverage study does not change the label. Do not pick the largest of several effects from per-row intervals: use the band. A plug-in SE on a fit that withholds intervals "is a diagnostic ... neither is a confidence statement".

**Q7.** Bands that cover several estimates at once: "The band carries its own label ... A band reads `supported` only when a simulation study measured that band, with the same settings, for that kind of fit. So the default band can read `experimental` while every interval reads `supported`." The band and the intervals are separate quantities with separate evidence.

## 3. Structure from headings

From the headings alone, I would expect this: read the summary, then read the support label, then intervals, bootstrap and bands (with level and bootstrap settings), then save and load. After that, an optional reference covers your own coverage study, where labels appear, using summaries in code and plotting, interval types, bootstrap options, clusters, bands, result structure, contrasts, what a loaded result can redo, and cache memory.

Headings that did not predict their content:
- **What a loaded result can redo** opens with saving effect curves from conditional effects, and most of it is about refit refusals of modified estimators and cache keys under `dataclasses.replace`.
- **Where the label appears** ends with rules for derived estimates and restricted means, which is support logic, not location.
- **Clusters** also covers DRTMLE subgroup rules and bootstrap diagnostics below the floor.
- **Confidence intervals, the bootstrap and bands**: the parent section says little about the bootstrap, which lives in its subsection.
- **Limit the memory of saved answers**: the heading fits, but "saved answers" is first named "the assessment cache" only in the previous section.
