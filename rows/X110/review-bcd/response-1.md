# X110 (b)(c)(d): response to review round 1

Commit `ff32b0ca0` on `claude/project-thread-p970c8` (on `bbf705bb6`). Main paths after the fix:
results-assessment 1,490, assessment 1,838, sensitivity 1,704, refutation 1,872 of 2,000; every
gated measure passes (renders in `/tmp/claude-0/rr2/`). Printed output on the pages comes from
running the fences (or the quickstart fit) at documented size; scripts in
`/tmp/claude-0/rem1/scripts/`.

## Accuracy findings (`accuracy-1.md`)

| # | finding | disposition |
| --- | --- | --- |
| 1 | blocker: unclosed dropdown, sensitivity | fixed: `:::` on its own line. markdown-it colon-fence parse: the only colon fence on the four pages spans its own five lines; the built HTML has no heading inside `<details>` |
| 2 | major: doubly robust nu-squared gloss | fixed with the reviewer's replacement text, on the main path |
| 3 | major: default `refute()` on a level raises | fixed with the reviewer's text, now under Go deeper "Estimates with no no-effect value"; the "descriptive readings" clause pinned by `test_assessment_contract.py:2247` kept |
| 4 | minor: "worst-case bounds" not named | fixed: assessment names the row twice, and the printed report shows it |
| 5 | minor: default-estimand rule overstated | fixed with the reviewer's text |
| 6 | minor: confidence-limit E-value "nearer" | fixed with the reviewer's text |
| 7 | minor: plug-in refusal drops "nearly binds" | fixed |
| 8 | minor: planted confounder omits yes/no outcome | fixed with the reviewer's text |
| 9 | minor: ATT/ATC three-channel reading lost | fixed: appended to the ATT row (mislabelling for misclassification) |
| 10 | minor: longitudinal row scope | fixed with the reviewer's text and the survival link |
| 11 | minor: future-treatment condition | fixed with the reviewer's text |
| 12 | minor: twins notebook omits sensitivity | fixed; notebook main path unchanged at 1,974 (the cell is after Go deeper) |
| 13 | minor: "row" undefined | fixed: the label section defines the package's rows first, then uses the reviewer's sentence |
| 14 | minor: Edgeworth gloss | fixed: "a correction for skewness and heavy tails" |
| 15 | nit: unseeded fit | fixed |
| 16 | nit: "fit over time always draws" | fixed: "a panel over time" |
| 17 | nit: `random_common_cause` will go stale | fixed: "no fit gets a pass or fail for it today" |
| 18 | nit: unnumbered pull request in roadmap-delivered | not changed: no pull request number exists yet; fill it when the PR opens |
| 19 | nit: ledger miscount | fixed: reason now points at the status contract link at the top of "Rows that did not run" (the sentence moved under Go deeper) |
| 20 | nit: blank lines; "the same way" | fixed: measurement error now has its own heading; "the same way as a result" |

## Persona flags and tells

### results-assessment

| flag | disposition |
| --- | --- |
| intro "same layout" | fixed: says the layout (header, table, notes) |
| TMLE undefined | fixed: defined after the summary, from the quickstart's wording |
| `ate` undefined | fixed |
| Out-of-fold, Probability limits | fixed: both read, with the cap tied to the weights |
| two models | fixed |
| no plain sentence for 1.513, no causal condition | fixed: "offering navigation raised the mean score by about 1.5 points, 95% interval 1.42 to 1.60", then the no-hidden-confounder condition and the link to sensitivity |
| which weights | fixed: one over the predicted chance of the option received |
| label used before defined | fixed: "Read the support label" now follows "Reading a summary" |
| plotting terms; summary/repr/HTML under "Reading a summary" | moved to Go deeper "Use a summary in code, and plot a result", terms glossed |
| fold estimate, interval-scale names, 7-sentence paragraph | moved to Go deeper "Which interval each estimate carries", fold defined |
| `cross_fit=False` in the bootstrap example | fixed: say to copy your own fit's setting; the example is in sample because that is what the study checked |
| Collaborative TMLE, bca, over time | moved to Go deeper "Bootstrap options", glossed |
| clusters: design, weight, DR-TMLE, stratum, stacked qualifiers | fixed under Go deeper "Clusters": cluster defined, sentences split, `DRTMLE` and stratum glossed |
| band setting names | fixed: named once with a link to the settings reference |
| "row", slugs, roadmap ids, what to do when experimental | fixed: rows defined; slugs and ids moved to "Where the label appears"; a caveat sentence to report and a link to the coverage study |
| repeated greedy caveat | fixed: once, in "Result structure" (and once as an example of a refused copied setup) |
| save/load: nuisance, refit-based assessment, asserts | fixed |
| "Go deeper" generic | not changed: the guide (R2, the mechanical report) names this heading |
| Check your own configuration | renamed "Run a coverage study of your own setup"; `my_law`, `ReplicationRecord` glossed |
| Wald interval, `derived` kind, license, classified | fixed |
| Result structure: psi, aliases, ParameterKey, curve | fixed |
| Contrasts: influence curves, `ey[1]`/`ey[0]`, heading | fixed; heading renamed "Ratios, differences and tests of estimates" |
| Persistence and replayability | renamed "What a loaded result can redo" (workflow, longitudinal, scope-and-refusals links updated); table rewritten as plain paragraphs; narration removed |
| Limit the memory: elements, `nu2_estimator`, long line | fixed |
| tell: backticks in the label table | retained: the cells are the attribute names the reader looks up |

### assessment

| flag | disposition |
| --- | --- |
| intro: models, weights, equations, confounder | fixed, plus "what a clean report does and does not show" |
| no good report / what if it fails | fixed: read `Need attention`; failed rows print first and their finding and notes name the next step |
| three buckets | fixed: three kinds of check in the reading; `surface` values under Go deeper |
| what to look at in the summary | fixed: the quickstart report is shown and read |
| E-value undefined | fixed |
| `battery.report("support")` | fixed: the overlap report |
| `arguments` example with undefined `grid` | fixed: runnable fence with `ConfounderStrengthGrid`, which lines to change |
| refute/benchmark/simulated as nouns | fixed: plain names with the call in brackets |
| score_equations and TypeError plumbing | moved to Go deeper "More on the combined report" |
| retarget/refit/summarize; DRTMLE guard, recursion, derivation | fixed on the main path; fit-specific costs moved to Go deeper "Cost classes by fit", glossed |
| should I turn the flags on | fixed: run at least the refutation tests and the benchmark before you report (the quickstart's rule) |
| `report.report(name)` | fixed |
| deferral table | moved to Go deeper |
| estimand; where to find the name | fixed |
| statuses: which matter | fixed: `failed` and `warning` |
| Diagnostics code dump | fixed: heading "Run one check at a time", each call explained |
| influence: Kish, Edgeworth, no threshold | fixed: output shown; "SE uncertainty" above 0.125 (about 64 effective rows) triggers `SparseInfluenceWarning` (`inference/sparse.py`) |
| run_all vs assess | fixed |
| balance: longitudinal too heavy | moved to Go deeper "Balance when treatment repeats over time"; the main balance section shows and reads the quickstart table |
| calibration: slope, recalibration, propensity; Q&A table; "splits a level" | fixed; table turned into two paragraphs; the multiple-testing correction said plainly |
| tell: example warning restated | retained: it is the output itself, shown once, not restated in prose |
| Go deeper terms (pseudo-outcome, node, selector, Kish load ratio, score mask, targeted residual, positivity, regularisation, registered target, relative score, targeting loop) | fixed: each glossed or replaced |
| tell: X-not-Y habit in Go deeper | fixed: the score-load and weight-cap paragraphs rewritten |
| tell: one-idea runs in "The model report" | fixed: joined; heading renamed "The outcome and treatment model report" |
| curly quotes, one-sentence tolerance section | fixed |
| headings | "Run every check at once", "Run one check at a time" |

### sensitivity

| flag | disposition |
| --- | --- |
| adjustment set, shares, risk-ratio scale | fixed |
| `run_all()` with no output | fixed: shown and read on the page's fit (setup moved first, with a "skip this with your own result" line) |
| cheap analyses, simulated surface, other methods, support | fixed; the other methods moved to Go deeper with glosses |
| weights in nu-squared term; doubly robust; one-sided limits; plug-in vocabulary | fixed; plug-in moved to Go deeper "The plug-in estimator of the weight term" |
| example used plug-in without saying why | fixed: the main path uses the default estimator; Go deeper says when the plug-in applies |
| no output or reading of `ci_lower`, `robustness_value_ci` | fixed: the range, limits and robustness value are shown and read; the two fields are glossed in Go deeper |
| admitted set, F26, `rva` | fixed (Go deeper) |
| benchmark hidden in Details | fixed: benchmark on the main path, shown and read, with the manager sentence |
| Details formulas, stray `:::` | fixed (finding 1); the dropdown sits under Go deeper and holds formula and condition only |
| `g_bounds` | fixed |
| E-value: no code, threshold, "there", descriptive | fixed: code, output, reading (1 means none needed; no fixed cutoff), descriptive explained |
| TimeToEvent interrupts | moved to Go deeper |
| marginal bounds: not equal at gamma 1, fit names, descriptive, combined report | fixed; heading renamed "Worst-case bounds on treatment odds" |
| planted confounder: anchor, fold artifact, common randomness, misclassification, Gaussian law, policy names, columns, calibration sentence, backdoor, grid values | fixed: output shown, `displacement` column named, grid chosen from the calibration table; the anchor, policy and capability detail moved to Go deeper "More on the planted confounder" with glosses |
| tell: list of non-conclusions | reduced to one sentence of what the surface does and does not give |
| tells: one-idea runs, abstract vocabulary, backticks | fixed in the rewritten paragraphs |
| Go deeper: narration, combined-report rows, tilt, PAR/PAF, MSM, observation factor | fixed; headings renamed "Sensitivity rows in the combined report", "When outcomes are missing", "The planted confounder on other fits" |
| which analysis answers "how strong" | fixed: the intro says the robustness value and the E-value answer it, and each section says how to read its number |

### refutation

| flag | disposition |
| --- | --- |
| confounder, leaking, wrong setting | fixed, plus what a pass does and does not show |
| two call forms in the intro | moved after the first call |
| setup with no hint; PointTreatment, learners, `cross_fit` | fixed |
| estimand | fixed: the row name in the summary |
| no output | fixed: default report shown and read, with what would worry you |
| log scale; over time; folds | fixed; over-time options moved to Go deeper "Placebo and noise options", folds defined |
| cost in time | fixed: under a second here, about 60 times one fit on a large fit |
| will my fit get a verdict | fixed: this fit gets none; the owner link says which do |
| level, arm, natural course; combined report defers | moved to Go deeper "Estimates with no no-effect value", glossed (finding 3) |
| coverage, bias SD, bands; time; did it pass; child seed, family | fixed: the 400-draw report is shown and read |
| `q_bounds`, TMLE, identity link example, why same value at every row | fixed: glossed; `link="identity"` example added under Go deeper; one sentence says the tests keep the covariate rows |
| which-fits table | moved to Go deeper, method names glossed |
| negative control: example, array form, floor | fixed: runnable example with output (an array, verified: a column name raises `DataError`); floor default 0.01 |
| future treatment under the control heading | moved to Go deeper "A later treatment as a control" |
| stability: why, what is large | fixed; heading renamed "Check stability on bootstrap samples" |
| measurement error half-section | split into "Check stability under measurement error", with a reading; detail under Go deeper |
| tells: repeated "no pass or fail" and the owner link | reduced on the main path (four mentions, five links where the unlinked-claim rule needs them) |
| tell: narration of the tables | removed |
| tell: stacked qualifiers at the identity link | fixed |
| tell: "X, not Y" in the placebo bullet | retained: the contrast is the point |

## Retained "X, not Y" instances

`CoverageStudy` takes an estimator, not a `CausalStudy` (the distinction readers trip on); "the
independent unit is the cluster, not the row"; "the cost belongs to the fit, not to the name of
the check"; "a log or logit MSM reports coefficient differences, not ratios"; refutation's "known
answers on data like yours, not that your estimate is causal" and "the code path, not the
confounding in your data". Each is the point of its sentence.
