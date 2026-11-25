# Reader review: results-assessment (data scientist, first time with cleverly)

## 1. Flags

Blocking
- Reading a summary, "a continuous outcome then needs its known range ([quickstart, on your own data])": I am told to use the default (cross-fitting) on my own data, but not what "known range" means (the min and max the score can take? observed or theoretical?) or which argument takes it. That argument is only named deep in Go deeper ("`q_bounds`"). This is the one line I would change for my own data, and the page gives no hint where it goes.
- Reading a summary, "a continuous score with no fixed range has no other route": unclear. No other route than `cross_fit=False`? Then why does the next sentence tell me to use the default? The reasoning reads as circular.
- Read the support label: the page never says which label the quickstart's `ate` carries. I have to work out that it is `supported` because "The summary prints a `support` column and a note only when an estimate is experimental" and the output has neither. Say it in one sentence after the output.
- Read the support label, "a support entry covers this kind of fit ... its limits record the conditions": "support entry" and "kind of fit" are library vocabulary with no plain meaning. "limits" clashes with "Probability limits" in the header. I cannot tell what to check against my own fit.
- Read the support label, "such as the learners or the smallest number of rows": "learners" is used here for the first time and never defined. I guess it means the outcome and treatment models.
- Change the level or add a bootstrap, `result.identified_effect.estimate(result.method, ...)`: "identified_effect" is library vocabulary. The gloss "the question the result answered, on the data it was fitted to" helps but does not explain why the question object is what estimates. Readable to copy, not to adapt.

Tell
- Reading a summary, "Numbered notes follow the table ... A warning prints before an ordinary note. A summary with no notes has nothing to flag.": a run of one-idea sentences.
- Reading a summary, "`summary(detail="full")` adds the assumptions the causal reading needs": abstract vocabulary ("the causal reading"). The same goes for "kind of fit" throughout the support section.
- Reading a summary, "The block above the table says what was asked and how it was fitted.": mild narration of the page.
- Run a coverage study, "The summary has three numbers to read.": a generic signpost (Go deeper, so minor).
- "X, not Y" habit: "does not replace it", "not a `CausalStudy`", "and not by parsing the printed name", "does not mean the estimate is wrong". These are spread out, and only the last one is the point.
- Clusters, "A lower floor holds only for a contrast that a simulation study measured at few clusters for that kind of fit": stacked qualifiers (Go deeper).

Minor
- Note [1], "The p-value is the level at which the interval would just reach the null value": the term "null value" is not defined, and the wording differs from the prose ("tests whether the effect is zero").
- Reading a summary: `<0.0001` gets no plain reading for a manager. Neither does `Treated share: 0.506`.
- "covariates": I know the word from regression. "Adjusted for" makes it clear enough.
- Bootstrap output, "iid resampling": not defined. "..." hides part of the output, so I cannot see what else is printed.
- Save and load, "cloudpickle ... by reference ... by value": this is contributor detail on a reader page. The practical rule (load under the same Python minor version, trust the file) is what I need.
- Headings mix "Reading a summary" with "Read the support label". The grammar is inconsistent.

## 2. Quiz

Q1. How to read a fitted result's answer (effect, uncertainty, setup), judge whether its interval has been checked by simulation, and save it. Source: the intro, "Print `result.summary()` to see a fitted result's answer ... `result.save()` keeps the whole result."

Q2. Reading a summary gives the template: "offering navigation raised the mean score by about 1.5 points, and the data are consistent with an effect between 1.42 and 1.60 points." The condition goes with it: it "is causal only if the adjusted covariates include everything that drove both the offer and the score." If the label is experimental, add "no simulation study has checked this interval for this kind of analysis" (Read the support label).

Q3. Confidence intervals, the bootstrap and bands: "It is not always the estimate plus or minus two standard errors." A yes/no mean's interval "stays between 0 and 1". A continuous outcome's interval "is widened on the side where a skewed outcome makes it more likely to miss". A t distribution with fewer than 250 df widens it further. Note [1] says the quickstart's interval "need not be centred on the estimate."

Q4. `supported`: "a support entry covers this kind of fit and its simulation study passed". Its "limits record the conditions the study checked, such as the learners or the smallest number of rows", so my fit must sit inside those conditions. It also holds only for 95% intervals ("the studies behind a `supported` label checked 95% intervals"). Separately, the causal reading needs no missing confounder. "it does not show that the effect is causal." `experimental`: "the package computes the estimate but makes no coverage claim"; it "does not mean the estimate is wrong." Partly answerable: I still do not know how to see the limits for my own fit in the main text. Where the label appears gives `estimate.support.limits`.

Q5. Only partly supported. In Save and load: "Change the file name to your own." In Change the level: `alpha`, `n_bootstrap` ("use a few hundred"). The fit itself is not on this page. Reading a summary points me to the quickstart and says to use cross-fitting with a "known range", without naming the argument. I cannot answer this from the page.

Q6. Do not read the effect as causal unless the covariates include every common driver of offer and score, which "no data can check" (Reading a summary). Do not take `supported` as proof of causality, and do not take `experimental` as "wrong" (Read the support label). Do not use per-row intervals to pick the largest of several effects; use the band (Confidence intervals...). Do not treat a 20-replicate bootstrap as an analysis (Change the level...).

Q7. Bands that cover several estimates at once: "The band carries its own label ... apart from the labels of the intervals. A band reads `supported` only when a simulation study measured that band, with the same settings, for that kind of fit. So the default band can read `experimental` while every interval reads `supported`." Read the support label also lists "the band of several estimates" as a separately checked number.

## 3. Structure from headings

Read and save results > Reading a summary > Read the support label > Confidence intervals, the bootstrap and bands (> Change the level or add a bootstrap) > Save and load a result > Go deeper (coverage study, where the label appears, derived labels, summary in code and plots, interval forms, bootstrap options, clusters, bands, result structure, ratios and tests, what a loaded result can redo, cache memory).

The order fits the task: read, judge, then save, with reference material after.

Headings that did not predict their content:
- "Reading a summary": also holds the explanation of how TMLE works, the cross-fitting advice for my own data and the probability caps. The cross-fitting advice is the part I most needed, and I would not have looked for it under this heading.
- "Confidence intervals, the bootstrap and bands": the bands are only pointed to here. They are explained under a separate Go deeper heading.
- "What a loaded result can redo": also covers the assessment cache of `dataclasses.replace` results and saving `effect_curve()` curves.
- "Labels of ratios and other derived estimates": the restricted-mean rule is not predicted.
- "Go deeper": fine as a gate, but it holds 12 subsections of uneven depth.
