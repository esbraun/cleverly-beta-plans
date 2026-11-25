# Reader review: results-assessment (persona: data scientist, first cleverly use)

## 1. Flags

**Read and save results (intro)**
- minor: "their reports use the same layout": I don't know yet what layout, and the line doesn't help me read my result.

**Reading a summary**
- blocking: the header says "Effect estimate (TMLE)" and "targeted maximum likelihood (TMLE)". The page never says what TMLE is or why I would mention it to my manager.
- blocking: the table row is labelled `ate`, and the page never says that this is the average treatment effect.
- blocking: "Out-of-fold predictions: no" and "Probability limits: [0.01471, 0.9853]" get no reading. "the number of rows, and the models" skips both. I can't tell if "no" is bad, or what these limits are.
- blocking: "Outcome model" / "Treatment model". Why are there two models, and what does each one predict?
- blocking: "The `estimate` is the effect on the scale of the outcome". There is no plain sentence for 1.513, such as "transition_navigation raises transition_score by about 1.5 points on average". The conclusion is never stated, and no line says what I may claim causally or under which condition.
- blocking: "the cap on extreme weights changed some units". The page never says which weights.
- minor: "experimental because no validation study covers that kind of fit". This is a forward reference, and the label is explained four sections later.
- minor: plotting paragraph: "overlap, learner and calibration plots", "a fit that borrows external rows" are undefined.

**Confidence intervals, the bootstrap and bands**
- minor: "how much each row moves the estimate" is a vague way to say where the standard error comes from.
- blocking: "averages per-fold estimates (`fold_evaluation=True`)". I don't know what a fold estimate is in this context.
- tell (backticks / abstract): `"range_logit"`, `"mover"`, `"skew_t"`, `"identity"` are library names. Do I need them for reporting?
- minor: the paragraph at "Each estimate records which interval it carries" runs about 7 sentences and mixes df rules, clusters and missing intervals.

**Change the level or add a bootstrap**
- blocking: "The support label does not change with the level, and the studies behind a `supported` label checked 95% intervals". The page uses "support label" before it defines it.
- blocking: `cross_fit=False` in the example. Should I copy it? The reason only comes two paragraphs later ("in sample ... fitted and scored on the same rows"), and the page never says which setting to use.
- minor: "Collaborative TMLE", "bias-corrected `bca`", "a treatment given once" vs "fits over time" are undefined.

**Clusters**
- minor: "declared in the design" and "a nonzero weight". Which design, and which weight? "DR-TMLE" and "stratum" are also undefined.
- tell (stacked qualifiers): "Below 40 clusters that hold at least one row with a nonzero weight, the interval uses ...".
- minor: "It is lower only for the one contrast that a simulation study measured at few clusters" is hard to parse.

**Bands that cover several estimates at once**
- tell (backticks): "`multiplier_kind`, `band_scale`, `band_reference` or `n_multiplier`" are listed and never explained.
- minor: "on the matching scale for differences" is vague.

**Read the support label**
- blocking: "A configuration that no row covers". Which "row" is meant here? A registry I can't see?
- blocking: "study slugs", "roadmap ids, such as `X54`" are library vocabulary with no plain meaning. Should a manager see them?
- blocking: when my label reads `experimental`, the section says nothing about what to do next. The answer ("Check your own configuration") sits under "Go deeper" with no link from here.
- tell (abstract vocabulary): "configuration" is used repeatedly.
- tell (repeated caveat): "a collaborative fit with the default `"greedy"` strategy ... refuses `ci`" appears here, in Bands, and again in Result structure.

**Save and load a result**
- blocking: "complete result graph, including nuisance estimator templates, so successfully restored results retain refit-based assessment". The terms "nuisance" and "refit-based assessment" are undefined.
- minor: the three `assert` lines. Are they a required check or just a demonstration?

**Go deeper**
- minor: an empty heading with a generic name.

**Check your own configuration**
- tell (abstract vocabulary): `my_law`, `dgp=` ("the law").
- minor: "`ReplicationRecord`", "`summarize_replications`", "plasmode test" are undefined.
- (good: coverage, bias, SE ratio and MC error are each explained.)

**Where the label appears**
- blocking: "the Wald interval" is used for the first time here and never defined. The page also never says that it is the default interval in the summary.
- blocking: "its row lists the `derived` kind": this is registry vocabulary. "license" and "classified under" are too.
- tell (backticks on every token): the table is mostly code tokens.
- minor: "A restricted mean from a grid of check times" is an unrelated case.

**Result structure**
- blocking: `point.psi` is never said to be the point estimate. "stable aliases", `ParameterKey` and "influence curve" are undefined.
- minor: "Display aliases are not a serialization format" and "diagnostic of the reported curve". Which curve?

**Contrasts and simultaneous inference**
- blocking: "retains influence curves", "smooth contrasts", "refit nuisance models" are all undefined.
- blocking: the example uses `"ey[1]"`, `"ey[0]"`. The page never says these names exist or what I would type for my own result.
- minor: there is little here on simultaneous inference despite the heading. The formula $f^{-1}(f(\hat h) \pm z\,se)$ is heavy for this page.

**Persistence and replayability**
- blocking: "retarget", "cached-nuisance retargets", `truncation_curve()`, "guarded DR-TMLE curve", "reduced regressions", `targeting="one_step"`, `reduced_crossfit`, "slot" are dense library vocabulary with no plain meaning.
- tell (narration): "The table gives what such a result keeps."
- tell (a table where a sentence fits): the first table cell is a six-sentence paragraph.
- minor: I don't know why I would have "a copied or modified estimator".

**Limit the memory of saved answers**
- minor: "omitted-confounder elements", `nu2_estimator`, `elements()`, `run_all()`, `assess()` are undefined. The line at "Those answers count toward the cap" is very long.

## 2. Quiz

- **Q1.** How do I read a fitted result's summary, intervals and support label, and how do I save it? Source: intro, "This page reads a fitted result: its summary, its intervals, its support label, and how to save it."
- **Q2.** Partial. From the table (`ate 1.513 0.046 [1.422, 1.603] <0.0001`) and "The `estimate` is the effect on the scale of the outcome ... The `95% CI` is the interval built from it", I would say: "On average, transition_navigation (vs none) changes transition_score by about +1.5 points, with a 95% interval of 1.42 to 1.60. That is clearly not zero (p < 0.0001)." I would add that the summary has no notes, citing "A summary with no notes has nothing to flag", and that a `supported` label means a simulation study checked this kind of fit ("Read the support label"). The page gives no plain wording for the causal claim or the condition it needs. It only points to "the assumptions" in `summary(detail="full")`, so I can't state that condition to my manager from this page.
- **Q3.** "it is not always the estimate plus or minus two standard errors". A yes/no mean uses a scale that keeps it between 0 and 1, and a difference of such means is built from the two intervals. A continuous outcome uses a t distribution, widened on the skewed side. A t with few degrees of freedom or few clusters is wider still (Confidence intervals, the bootstrap and bands; Clusters).
- **Q4.** `supported` means "a simulation study checked this kind of fit and passed; the label names the study and states its limits". So my fit must match the studied kind of fit and stay within those limits, and "the studies behind a `supported` label checked 95% intervals" (Change the level). `experimental` means "the package computes the estimate but no such study covers this kind of fit, or a stated condition applies ... makes no coverage claim", and it "does not mean the estimate is wrong". The page does not say whether `supported` also requires the causal assumptions to hold, so I can't answer that part.
- **Q5.** Partial. The main path assumes an existing `result`, and no line is marked "change for your data". By inference: `study` (my `CausalStudy`), the learners, `alpha` and `n_bootstrap` ("use a few hundred") in the bootstrap block, and the file name in `result.save("analysis.joblib")`. In the coverage block, "`my_law` is the part you write", plus `fit_kwargs` column names, `n` and `n_replicates` ("an analysis needs several hundred"). The names `"ey[1]"`/`"ey[0]"` in Contrasts presumably change too, but the page does not say so.
- **Q6.** Don't conclude that `experimental` means wrong ("does not mean the estimate is wrong"), and don't conclude that one fit shows coverage ("One fit cannot tell you this"). My own `CoverageStudy` does not change the label ("Your study does not change the support label"). The bootstrap does not replace the usual interval ("does not replace it"), and a 90% interval is not what the studies checked ("checked 95% intervals"). Don't trust statuses from an artifact saved by another version ("fit the analysis again with this version"). The page never says that a `supported` label is not proof that the effect is causal.
- **Q7.** "A band reads `supported` only when a simulation study measured that band, with the same settings, for that kind of fit. So the default band can read `experimental` while every interval reads `supported`" (Bands that cover several estimates at once). The band has its own label in `result.simultaneous.support`.

## 3. Structure from the headings

Going by the headings alone, I would expect this order: read the summary, then intervals (level and bootstrap, clusters, bands), the support label, and save/load. After that, a "Go deeper" appendix covers checking your own setup, where the label shows up, the result object, contrasts, persistence, and cache memory.

Headings that did not predict their content:
- "Reading a summary" also covers plotting, `repr` and HTML output.
- "Read the support label" ends with cluster floors, bootstrap diagnostics and withheld intervals. It also comes after the label is already used in three earlier sections.
- "Go deeper" is empty and generic.
- "Check your own configuration" is really "run a coverage simulation". "Configuration" does not tell me that.
- "Where the label appears" belongs with "Read the support label" but is split from it, and it introduces new rules (derived estimates, restricted means).
- "Result structure" also covers withheld intervals and inference status.
- "Contrasts and simultaneous inference" covers ratios and Wald tests, and says almost nothing about simultaneous inference, which was handled earlier.
- "Persistence and replayability" opens with conditional-effect curves and goes on to refused refit configurations and cache behaviour after `dataclasses.replace`.
