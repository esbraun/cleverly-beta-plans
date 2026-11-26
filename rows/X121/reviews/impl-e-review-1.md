# X121 part (e) implementation review 1

Reviewed: cleverly-tmle branch `claude/project-thread-t386m6` against `origin/main` `e671bb7c`
(commits `f27e2b3b` "wip", `c3177eb2`, `ef485e70`, `b038aa07`). Plan: `plan-e.md` rev 2 (its
last section wins), with `plan-e-review-1.md` and `-2.md`. Nothing in cleverly-tmle was edited.

Probes (scratch, `/tmp/claude-0/x121e/impl-review/`): the over-time lesson's fit with
`.support` printed; the arm fits' `.support` and the omitted-variable benchmarks of both arm
contrasts; a two-arm point MSM with estimated models (`make_multi_arm(n=3000, seed=61)` restricted
to `low` and `high`) to read which row labels it.

Tests run: `pytest tests/unit/test_documentation_runtime.py -k "msm-projections or derived_refit or
refit_rule" -m "slow or not slow"` (12 passed, including the slow refit test and the semantic
callback); `tests/unit/test_documentation_links.py -k "msm or example-notebooks"` (130 passed);
`python -m tests.prose` (no finding on the notebook or `example-notebooks.md`);
`scripts/render_for_reader_review.py --budget 2000` (PASS, **1,976** main-path words, under the
1,990 target); `ruff check` and `ruff format --check` over the tree (clean; `reviews/` is excluded
by `pyproject.toml`). `nox -s docs` and `tests.docs_impact` not run here.

## Checks with no finding

| check | evidence |
| --- | --- |
| Main-path budget | 1,976 of 2,000; the gated reader measures pass |
| A `protocol-reading` | six fields named match the six `replace` fields (outcome, `time_zero`, strategies, versions, intercurrent events, rationale) |
| B model checks | printed AUCs 0.620 / 0.782 / 0.778, calibration 1.041 / 1.001 / 0.998, R2 0.669, concentration 1033 of 3000 (0.344), largest weight 268.5 all match the reading. The AUC reading (what it measures, 0.5 is chance), calibration reading (in sample, so near 1 shows nothing) and concentration reading (weight is contact count over chance, unevenness, not a sample size) follow review 1 M2, M3, m8. Callback asserts `equation == "h_msm1"` and `total_ratio` 0.344. Two figures drawn and referenced |
| C arm-contrast bounds | rv 0.204 / 0.420 against slope 0.394, `rv` only for the contrasts (M5); "in this sample", benchmarks kept to the slope (m7). Callback: ordering, pinned 0.204, and the rv +/- 0.01 crossing witness on `omitted_confounding(...).lower`, which can fail. Not a refit cell (`test_the_derived_refit_cells_are_the_reviewed_ones` passes) |
| D and N1 | fragile first step in `title` and `interpret`; "The main analysis shows one simulated sample" once |
| E trims and n3 | coverage clause kept in `trend-reading` ("about 95%"), bands sentence moved to `method-evidence`, definitions moved to the dropdown |
| MP-S4, m5 | the band sentence names the t-reference study's configuration and keeps "no study checks the bands of a three-level trend" |
| MP-U4 | `arm_pair=` sentence in the sensitivity dropdown and in the MSM row of `example-notebooks.md` |
| Plug-in study (n2 a) | `ey[...]` and `ate[...]` carry `supported` from row `T36.three_arm` (probe), and the page states the row's limit (bound's limits, not the estimates' intervals) |
| ovb-limit sentence | `ovb-limit-coverage.md` O4 is `MSM.linear(modifiers=("W2",))` with binary `A` and `Y` |
| G and m6 | `generated_r400.log` has the provenance header, 24 s, three `L2` passes, `simulated_outcome` bias 0.006; the callback pins each from the log |
| Sweep rerun (MP-S6) | header `cleverly 0.2.8, commit e671bb7c5d91 (clean)`; 3,782/4,000 = 0.9455; callback asserts header and count; `shortfall.log` true-g share 0.0112 unchanged |
| I truth and witness (M6) | callback derives risk 1 and product 0 by least squares on 400,000 draws of `multi_arm_dgp().outcome_mean`; fit-level witness adds `0.1 * contacts * discharge_risk`, asserts the product interval covers 0.1 and excludes 0 (passes); `covers` on the page's fit |
| J truth and witness (m1, M4) | Newton line zeroes `X'(m - expit(Xb))` to 1e-10 and differs from probability-scale least squares; OR 1.180; `changed_fields` asserted; no ATE fit in J (n2 b decided as prose only) |
| L truth (EC-45) | true line equals least squares through `trend_truth`'s plan means; `Runtime(random_state=0, n_jobs=1)` and explicit learners (m3); both coefficients `supported` |
| Names (m2, n5) | no new cell rebinds a key the callback reads |
| `example-notebooks.md` | both rows as planned |
| Reader rules | paragraphs at most six sentences; no refusal shown as code; one-draw sentence once |

## Findings

| id | severity | finding | evidence | fix |
| --- | --- | --- | --- | --- |
| M1 | major | `method-evidence` gives the wrong reason for the `experimental` labels and contradicts itself. It says: "No study checks a trend over more than two treatment levels or a trend fitted with estimated models, which is why the trend, and the lessons below ... print `experimental`." (a) Estimated models are not the reason. Row `T18` (`point-msm`) has the default binary treatment and no known-nuisance qualifier, so a two-arm point MSM fitted with `LinearRegression` and `LogisticRegression` prints `supported`. (b) The very next sentence says the longitudinal studies check a trend over plans and the lesson prints `supported`. Those studies check four plans, so "more than two treatment levels" is false as stated without "point-treatment". The rev-2 rewrite added the lesson clause and the longitudinal sentence, which turned an old loose sentence into a wrong one | `_support_rows.py` `T18` (`point_row(..., outcome=CONTINUOUS)`, default `treatment=("binary",)`, `point_row` at `:129`); probe: two-arm MSM, estimated models, `Support(label='supported', reason='Row T18 covers this configuration.')`; `ordinary-longitudinal-msm-projection.md` ("four censored two-time-point treatment plans") | Say what the labels key on: no study checks a point-treatment trend over more than two treatment levels (the trend and the effect-modifier lesson) or a logit-link point trend with a yes-or-no outcome (confirm the logit fit's `support.reason` first). If you keep the point study's design, say it as the study's design ("with the true models supplied"), not as the reason for the label |
| M2 | major | The over-time lesson's evidence names the wrong studies. `over-time-reading` says "Both coefficients print `supported`, because the two longitudinal studies cover this fit", and `method-evidence` says the lesson "is checked by the in-sample and cross-fitted longitudinal projection studies". The fit is cross-fitted (10 folds). Only row `G20` (`cross-fitted-longitudinal-msm`) labels it. The in-sample study (`G19`) does not cover a cross-fitted fit | probe: both coefficients `Support(label='supported', reason='Row G20 covers this configuration.', evidence=('cross-fitted-longitudinal-msm',), row='G20')` | Name the cross-fitted study as the one behind the label in both cells. The in-sample study may stay as related evidence if worded as such. Add a callback assertion such as `plans_result[name].support.row == "G20"` or the evidence tuple, so a relabel fails the gate |
| m1 | minor | `modifier-reading` gives the wrong reason for the slope's agreement: "here it matches the trend without risk, because the true product term is 0". In the population projection the columns `1, c` are orthogonal to `r, c*r` because discharge risk has mean 0 and the projection averages over all patients for each schedule. So the contact coefficient equals the two-term slope whatever the true product term is. The code comment in `modifier` states the right reason ("independent with mean 0"). The same cell says "the schedules help patients of every risk alike", but `data-reading` says the score has no good or bad direction | algebra: with `E[r] = 0`, `E[x x']` is block-diagonal over `{1, c}` and `{r, c r}`; the slope at `r = 0` is `b1` and the marginal slope is `b1 + b3 E[r] = b1` | Replace the reason with "because discharge risk is standardized to mean 0", and "help ... alike" with "the schedules change the score by the same amount at every risk". Optionally assert in the witness refit that the contact coefficient still covers 0.2657 with the injected product term, which witnesses the corrected sentence |
| m2 | minor | `title` and `interpret` compare the contrasts' robustness value with the slope's benchmarks, which `sensitivity-arms-reading` says "do not carry over". "A missing factor as strong as discharge risk or age could erase the trend, and a weaker one the gain from the second contact" uses "weaker" against discharge risk and age. The claim is true, but the page does not show it: the benchmarks on `ate[medium vs low]` are discharge risk cf_y 1.000, cf_d 0.745, and age 0.347, 0.533, both above 0.204 on both sides | probe: `arm_contrasts.sensitivity.benchmark(covariates=("W1",), estimand="ate[medium vs low]")` and `("W2",)` | Either print the two contrast benchmarks in `sensitivity-arms` and drop "do not carry over" for a sentence that reads them, or reword both summaries to "and one at 0.204 on both sides could erase the gain from the second contact" with no comparison to the named characteristics |
| m3 | minor | "robustness value" appears first in the At a glance (`title`), as a bare number in parentheses, with no plain definition. The render report lists `title` as its first use. The data-scientist rules ask for a plain definition at first use and no reliance on library vocabulary | `msm-projections.report.md` "First use of each library word"; CLAUDE.md "Documentation writing" | Drop the parenthesis from the title (the numbers are read in the sensitivity section), or define it in a clause ("the strength, on both sides, at which a missing confounder erases the result") |
| m4 | minor | `binary_protocol` keeps fields that do not match the yes-or-no outcome. `assumption_rationale[1]` (reused by `*protocol.assumption_rationale[1:]`) still says "a patient's recorded score is the score they would have had under the cadence they got". The new death entry says "so both fits answer the same question", but the two fits have different outcomes; only the handling of death is shared. The protocol rule asks each field to be checked against the generator. Review 1 M4 named the rationale wording | notebook `logit` cell; `example-notebooks.md` "The protocol step" | Rewrite rationale entry 1 for "outcome" (the changed-field set stays the same), and say "so death is handled as in the score analysis" |
| m5 | minor | Plan item H's reading sentence on the forest figure is neither implemented nor declined. `saturated-reading` does not mention the figure | plan section 2 H ("The reading adds one sentence on the figure") | Add the sentence, or record the decline in the PR body |
| n1 | nit | `method-evidence` opens its second paragraph "Three parts of the page have no study" and lists the generated-outcome checks as the third. Their `L1` level comes from the 20 refits, not from a missing study, and the 400-refit probe reaches `L2` and passes on this fit | `generated_r400.log`; `generated-reading` | Move the 20-refit sentence out of the "no study" list, or open with "Three parts of the page carry no pass or fail" |
| n2 | nit | `method-evidence` says the schedule averages and differences "print `supported`", but the page never prints their support column (`arm_table` drops it, `arm_contrasts` is printed only through rv and intervals) | `estimate-arms`, `sensitivity-arms` cells | "carry the label `supported`", or keep `support` in `arm_table` |
| n3 | nit | `logit-reading`: "run it on the differences of the same fit, `ATE(reference="low")`". The ATE is a separate fit on the same data | `logit-reading` | "on the differences from `low` fitted to the same data" |
| n4 | nit | The derived `binary_protocol` is printed as its changed field names only. The record table asks for `summary_lines()` or the fingerprint with the changed fields | `example-notebooks.md` record table, row "a record that a later step declares" | Also print `odds_result.provenance.protocol_fingerprint` |
| n5 | nit | Commit `f27e2b3b` has the subject "wip" and carries the probe reruns and most of the notebook edit | `docs/development/pull-requests.md` "Write the commit message" | Reword or squash before the PR |

## Summary

The implementation covers every plan item except H's figure sentence (m5). The scientific core is
right: the truths, the numbers each reading quotes, the probes and their provenance, and the
callback witnesses, each of which can fail. The budget is met at 1,976 words. Two evidence
statements are wrong. The reason given for the `experimental` labels is not what the registry
keys on, and it conflicts with the next sentence (M1). The over-time lesson names an in-sample
study that does not label its cross-fitted fit (M2). One lesson gives a wrong reason (m1). The
summaries rely on contrast benchmarks that the page does not show (m2). Each fix is a text change
plus at most one callback assertion and a re-execution.

Verdict: fix
