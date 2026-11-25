# X110 parts (b), (c), (d) plan, rev 1: split the results guide, write the refutation page, add "check your own configuration"

Base: cleverly-tmle branch `claude/project-thread-p970c8` at `af1f7356` (part (a) is in). The branch
has since gained `8fb4499d` ("Fix review findings on the confidence-interval section"), which edits
the CI section, the contrast paragraph and `tests/prose-report.md`; it shifts every line after the
CI section by +7 to +9. Line ranges below are at `af1f7356` (`git show af1f7356:<path>`). When you
implement, locate each block by its heading and first words, and move the text as it stands at the
branch head, not as it stood at `af1f7356`.

One PR, docs only, plus three entries in `PRELUDES`, one test docstring and the prose ledger. No
code change, no study. Code facts that turn out wrong in the code go to X124 or X123 (section 9).

Scratch scripts used for this plan: `/tmp/claude-0/plan-bcd/` (`fences.py` maps each fence's free
names, `wc.py` counts prose words per line range, `caps.py`, `gen.py`, `cov.py`, `cov3.py` are the
runs quoted below). Each ran with `.venv/bin/python` in under a minute.

## 0. Findings re-checked at `af1f7356`

| id | still true | evidence now |
| --- | --- | --- |
| UG-05 | yes. `results-assessment.md:606-610` lists `refute()`, `benchmark()` as refits and `truncation_curve()`, `missingness()`, `tipping_gamma()` as retargets; `marginal_bounds` is missing | `src/cleverly/assessment.py:5681-5702` (`_marginal_row`: `execution="refit"`, `cost="moderate"`; comment "fits quantile and tail regressions on the fit's folds; the estimator is not refitted"). `_cost_refusal` `assessment.py:3459-3464`: `summarize` always runs, `retarget` runs with `include_retargets=True` or when the row's cost is `cheap`, `refit` needs `include_refits=True`. The E-value row is `refit` when it needs one more outcome regression (`assessment.py:6501-6504`). Run (`caps.py`, Gaussian ATE): `assess()` prints "worst-case bounds: not run by default because it refits the models" and next step "call result.sensitivity.marginal_bounds() directly, or pass include_refits=True" |
| UG-06 | yes, `:760-761` "Generated outcomes apply only to identified additive contrasts for binary point treatments." | refusal table `validation-methods.md:4033-4057`, targets table `:3282-3299`, held-history rules `:3608-3683`, continuous-time survival refused `:3527-3530` (X105), structural nested mean refused (`:3796-3797`). Runs (`gen.py`): Bernoulli process on a binary fit and bounded process on a `q_bounds` fit both run |
| UG-07 | yes, `:1382-1394` ("Two stops", "A third", "Twelve", "all fifteen", "lists the twelve stops") | `_FIT_WIDE_RULES` now has **19** entries (`src/cleverly/sensitivity/_simulated_confounding_request.py:547-567`; `learned_rule_comparators` was added). The owner page states no count since cleverly-tmle #756 (`validation-methods.md:2215-2232` prose plus the 13-row table `:2234-2248`; 6 + 13 = 19) |
| UG-14 | yes, `:680-714` shows only `GaussianAdjustmentOutcome` | processes `src/cleverly/validation/outcome_processes.py:231,327,527,641,800,868`; `refute()` docstring `refute.py:5737-5751`; family-match and `q_bounds` refusals `refute.py:2548,2831,2852-2866`. Runs: default `dummy_outcome` on a binary fit raises "declare the process of the fit's family (Gaussian or bounded for a continuous outcome, Bernoulli for a binary one)"; Gaussian on a `q_bounds` fit and bounded without `q_bounds` both refuse |
| UG-15 | yes for the reader page. `_KNOWN_TESTS` has ten names (`refute.py:849-860`); the page explains six; `plasmode` and `bootstrap_stability` appear only in the checkpoint list (`:776-777`); `negative_control_outcome` and `future_treatment` never appear; none of `subset_fraction`, `placebo_mode`, `seed_spread`, `noise_nodes`, `negative_control_*`, `future_treatment_*`, `outcome_bands`, `measurement_error_rule`, `sampling` appears (grep). The owner half is fixed: `validation-methods.md:3008-3029` now says "the operations in the table below" over a ten-row table with `future_treatment` | `refute()` signature `refute.py:5629-5658`, parameters `:5668-5793` |
| UG-16 | yes, no section | `CoverageStudy` `src/cleverly/validation/simulation.py:679-735`; `EstimandSummary` `:298-326`, `bias` `:344`, `root_n_bias` `:348`, `se_ratio` `:368`, `coverage` `:389`; `StudyResult.verdict` `:601-613`; `summarize_replications` `:454-498`. Run (`cov3.py`): an 8-line custom simulator plus `TMLE` with linear learners, n=300, 50 draws, runs in about a second |
| UG-21 | yes. 1,526 lines; contract text at `:401-541` (model-report and load tables), `:437-447`, `:454-455`, `:472-473` (named tests), `:542-604` (status and deferral tables), `:1069-1441` (simulated-confounding replay contracts) | `python -m tests.prose`'s `unlinked-claim` does not see these (3 findings on the page today) |
| UG-22 | not this PR | X111 (c) adds the tutorial links after this split lands. Keep the one existing tutorial link (`plots.ipynb`) |

## 1. The page list

Four pages under `docs/user-guide/`. Each data-scientist page puts its main path first and its
reference material after an `## Go deeper` heading, because the reader-review script gates the
main path at 2,000 words (`scripts/render_for_reader_review.py:29,135,413-422`; today the page
measures 11,293). Measured prose words per old section are in section 2 so you can check the
budget as you go.

| file | title | holds | prelude |
| --- | --- | --- | --- |
| `results-assessment.md` (kept name) | Read and save results | summary, intervals (part a), support label, check your own configuration (part d), save and load; Go deeper: where the label appears, result structure, contrasts, persistence and replay, cache memory | `_RESULT` (unchanged) |
| `assessment.md` (new) | Check a fitted result | the assessment battery, what needs a flag, rows that did not run, diagnostics, covariate balance, calibration slope; Go deeper: model report, weight load, repeated draws, weight-cap curve, score tolerance | `_RESULT` |
| `sensitivity.md` (new) | Sensitivity analysis | the four analyses, the omitted-variable bound and benchmark, E-value, marginal bounds, planted confounder; Go deeper: missing-outcome tilt, a continuous dose, other fits | `_RESULT` |
| `refutation.md` (new) | Try to break the result | the ten tests and their arguments (part c) | `""` (self-contained) |

Why keep `results-assessment.md` as page 1: 16 notebooks link `results-assessment.md#reading-a-summary`
and seven pages link its support-label, CI, clusters and persistence anchors; all of those stay
valid, so only the `#sensitivity-analysis`, `#run-the-assessment-battery` and bare-file links move
(section 4). `survival.md:153` already calls the page "Read and save results". The filename then
differs from the title; see open question 1.

## 2. Where each section goes

Fate codes: **V** verbatim move (text as at branch head), **R** rewrite, **DL** delete and link the
owner, **N** new. "words" = prose words outside fences at `af1f7356` (`wc.py`).

### Page 1, `results-assessment.md`, "Read and save results"

| old lines | content | words | fate | notes |
| --- | --- | --- | --- | --- |
| 1 | title | | R | `# Read and save results`, then two sentences: what this page covers, and that [Check a fitted result](assessment.md), [Sensitivity analysis](sensitivity.md) and [Try to break the result](refutation.md) cover the checks |
| 3-66 | Reading a summary | 446 (3-75) | V | |
| 67-68 | "The rest of this page uses the same layout..." | | R | "The check, sensitivity and refutation reports use the same layout", with the three file links |
| 70-74 | plotting paragraph | | V | |
| 76-182 | Confidence intervals, the bootstrap and bands, with Change the level, Clusters, Bands | 974 | V | part (a). One edit: the sentence "the later examples on this page do, because each reads one estimate" (`:160-161`, `:166-167` at `8fb4499d`) becomes "the examples in [sensitivity analysis](sensitivity.md) do, because each reads one estimate". Keep the headings: `#confidence-intervals-the-bootstrap-and-bands` and `#clusters` have inbound links |
| 248-265 | Read the support label: meaning, two-row table, derived kinds | 434 (248-286) | V, one R | turn the two-row label table (`:253-256`) into two sentences (R8: a two-row table is a paragraph) |
| 277-285 | evidence slugs; few clusters; withheld interval | | V | `:280-285` already links the inference status table |
| new | `## Check your own configuration` | ~250 | N | part (d), section 6 |
| 1448-1458, 1517-1526 | `## Save and load a result`: the save/load fence, the trust warning, the version warning | ~150 | R | main-path landmark; the sentences of `:1517-1526` move verbatim |
| | `## Go deeper` | | N | |
| 267-275 | surface table of where the label appears | | V | as `### Where the label appears` |
| 287-298, 321-326 | Result structure | 259 (287-327) | V | as `### Result structure` |
| 300-306 | the list of collaborative strategies that refuse `std_error`, `ci`, `pvalue` | | DL | this is the exact drift case the writing guide names. Keep one sentence ("a collaborative fit with the default `"greedy"` strategy refuses `std_error`, `ci` and `pvalue` with `CapabilityError`") and link the [inference status](../technical-reference/inference.md#inference-status) table and the parametric per-arm interval section of `collaborative-tmle.md` for the strategies that report one |
| 308-319 | DR-TMLE guard case, `inference_status`, `supplies_inference`, `plugin_std_error` | | R | drop the case list (it is an interval fact; link the same table); keep the two properties and the plug-in reading |
| 328-370 | Contrasts and simultaneous inference | 232 | V | as `### Contrasts`; its anchor has no inbound link |
| 1460-1488 | effect-curve save, replayability, the modified-estimator table, cache provenance | 385 (1448-1489) | V | as `### Persistence and replayability` (h3 keeps `#persistence-and-replayability`, linked from `workflow.md:315`, `longitudinal.md:1094`, `scope-and-refusals.md:858`; `myst_heading_anchors = 3`, `docs/conf.py:61`) |
| 1490-1515 | Limit the memory of saved answers | 422 (1490-1526) | V | as `### Limit the memory of saved answers`, so its anchor still resolves |

Main path estimate: 446 + 974 + ~300 + ~250 + ~150 = about 2,100. To reach 2,000, trim the support
label section (the derived-kinds sentences `:261-265` can move to "Where the label appears") or
move the plotting paragraph under Go deeper. Do not cut the CI section, which part (a) reviewed.

### Page 2, `assessment.md`, "Check a fitted result"

| old lines | content | words | fate | notes |
| --- | --- | --- | --- | --- |
| new | title and two-sentence lead | | N | what the battery is, in plain words; the diagnostics are the checks of the models and the weights |
| 184-216 | `## Run the assessment battery`: fence, the three tables, the ledger fence | 312 (184-247) | V | keep the heading: `quickstart.md:224` links it |
| 218-233 | default call; text fence of the opt-in call | | V | |
| 606-614, 1443-1446 | `### What runs by default and what needs a flag` | 98 + ~60 | R | UG-05, section 5.1 |
| 644-655 | `run_all` with both flags; `arguments`; a refusal names the first thing wrong | 107 | V | |
| 235-246 | the shared seed; `score_equations`, `support`, `nuisance_models` argument ownership | | V | |
| 542-557, 570-573, 586-604 | `### Rows that did not run` | 655 (542-605) | R | to ~200 words: `deferred` keeps the request so you can replay it; a row that answers for one parameter defers on a fit with several, pass `estimand` through `arguments`; `refute()` defers even with one eligible parameter; `unavailable` and `not_applicable` go to `omissions`; structural errors still raise. Keep the sentence "An estimand you name that the fit never reported is such a refusal." whole (ledger row `e5e01d105588`) |
| 558-568, 579-584 | the default-estimand table and the four-row deferral table | | DL | link [the status contract](../technical-reference/validation-methods.md#the-status-contract) and name its subsection "The ambiguous default estimand" in words (an h4 has no anchor) |
| 372-399 | `## Diagnostics`: the fence; truncation curve, `influence()`, corrections | 133 | V | |
| 808-875 | `### Check covariate balance` | 334 | V | |
| 877-906 | `### Read a calibration-slope finding` | 248 | V | the six-row question table stays (readers compare questions) |
| | `## Go deeper` | | N | |
| 401-416, 423-435 | `### The model report` | ~600 of 927 | V | |
| 417-422 | the list of `LONGITUDINAL_*` reason codes | | DL | first sentence stays; link [nuisance model quality](../technical-reference/validation-methods.md#nuisance-model-quality), which has the reason table (`validation-methods.md:470-480`) |
| 437-447 | the two-claims table on a collaborative fit, and the two test names | | DL | keep `:431-435` (the role drops two claims and keeps the rest); link nuisance model quality (owner `:500-510`) |
| 449-473 | `### Repeated cross-fitting` | | R | drop the test names at `:454-455` and `:472-473`; keep the readings |
| 475-541 | `### Weight load per score equation` | 364 (498-541) + ~230 | R/DL | keep the `group_score_load` fence (`:503-509`) and the reading `:511-514` (a concentration diagnostic, not an effective sample size, not an influence contribution). Delete the product-row detail `:475-497` and the policy, longitudinal, repeated-draw and omission paragraphs `:516-540`; link [positivity and overlap](../technical-reference/validation-methods.md#positivity-and-overlap) (owner `:74-123`) |
| 616-642 | `### The weight-cap curve` | 277 | V | `:624-632` already links the longitudinal page and the owner. Keep the sentence "The curve refuses any other name, and it refuses an empty selection." whole (ledger row `4586d45d82ae`) |
| 658 | `battery.report(name, surface="diagnostics")` | | V | |
| 802-806 | `### Score equation tolerance` | 103 | V | |

Main path estimate: about 1,500.

### Page 3, `sensitivity.md`, "Sensitivity analysis"

| old lines | content | words | fate | notes |
| --- | --- | --- | --- | --- |
| 908-933 | intro, the four analyses, `run_all` fence | 383 | V | becomes the page lead; title `# Sensitivity analysis` keeps the old link text valid |
| 935-969 | `## How strong would a missing confounder have to be?`: the omitted-variable bound, plug-in fence, Settings | 311 (935-1001) | V | |
| 971-974 | the $\nu^2$ bias paragraph | | R | into a `:::{dropdown} Details` block (formula and condition only) |
| 976-982 | the three refusal keys | | R | one sentence ("the bound withholds its limits when a weight cap binds or the bias correction is unstable") plus the existing learner-rule link |
| 984-1000 | benchmark | | V | |
| 660-675 | `## E-value`: the `TimeToEvent` call, descriptive limits, the plot | 185 (657-679) | V | move from the diagnostics section |
| 1002-1020 | `## Marginal sensitivity bounds` | 134 | V + R | add one sentence (UG-05): the bounds fit extra regressions on the fit's folds, so a combined report runs them only with `include_refits=True` (`assessment.py:5695-5698`) |
| 1053-1067 | `## Plant a confounder and refit`: grid fence | 509 (1053-1121) | R | change `ate_result` to `plugin_fit` (section 7); keep `benchmark_covariates=("W1", "W2")` |
| 1344-1352, 1358-1376 | reading rules: induced association on a binary fit; zero-strength columns; not a bound | 343 | V | `:1354-1356` (weighted calibration) moves to Go deeper |
| 1378-1380 | inspect the capability row first | 168 (1378-1395) | V | |
| 1382-1394 | the stop counts | | DL | UG-07. Replace with: "The row names the first boundary your fit meets, in the same words a direct call raises; [the stress surface](../technical-reference/validation-methods.md#simulated-common-cause-stress-surface) lists every boundary in order." Keep the `provider` example sentence and reason string (`:1389-1392`) if the budget allows; it is true (`validation-methods.md:2250-2254`) |
| | `## Go deeper` | | N | |
| 657, 677-678 | `tipping_gamma` can return `None`; the omitted-confounding row wording | | V | |
| 1022-1051 | `### Missing outcomes: tilt and tipping point` | 337 | V, one R | turn the two-row table `:1040-1043` into two sentences (R8) |
| 1090-1093 | pass the original seed, or none | | V | the one replay rule a reader acts on |
| 1288-1338 | `### A continuous dose` | ~200 | V | the fence at `:1291` gains `from cleverly import CausalStudy, PointTreatment`, `from cleverly.sensitivity import ConfounderStrengthGrid` and the sklearn import, because the fences it leaned on are gone |
| 1099-1120, 1169-1198, 1230-1248, 1396-1441 | `### Other fits` | ~800 | R | one table, about 12 rows, columns "fit / what to pass / how to read a cell": two-mean `CounterfactualMean` (`estimand=`), regimes, MSM and incremental targets, ATT and ATC (population changes; read `target_population_fraction`), risk and odds ratios (`movement_scale="log_ratio"`), PAR and PAF, baseline strata (full alias), multi-arm (`arm_pair=`), clustered (`latent_level=`, `latent_rho=`), missing outcome or treatment (`observation_reads=` to move the treatment), controlled direct effect (`ConfounderStrengthGrid(intermediate=...)`), a `q_bounds` fit (`bounded_outcome_law=`), longitudinal panels (`LTMLE`, `SDR`, the baselines, `ParametricGFormula`; keep this row, `longitudinal.md:1065` says the page shows it). One paragraph above the table links the owner for the laws |
| 1069-1089, 1095-1097 | weights, repeats, folds, the latent construction | | DL | owner `validation-methods.md:1590-1631` |
| 1122-1167, 1199-1228, 1250-1286 | the policy, PAR and strata examples | | DL | three fences go; see open question 4 |
| 1340-1342, 1354-1356, 1405-1417 | continuous law formula, weighted calibration, estimated weights, categorical benchmark, collaborative weights, R comparators | | DL | owner point-laws table `:1632-1641` and weights paragraphs `:2190-2213` |

Main path estimate: about 1,500.

### Page 4, `refutation.md`, "Try to break the result"

All of `:680-800` moves here, rewritten into the structure of section 5.2. Verbatim pieces: the
generated-outcome fence `:684-709` and its reading `:711-714`; the measurement-error fence
`:720-733` and `:735-741`; the report reading `:748-754`; `planned_refits` `:763-770`; checkpoints
`:772-782`; the sample `:784-800`. Rewritten: `:680-682` (Gaussian only), `:743-746` (placebo
refusal on `NaturalCourseMean`, generalized), `:756-761` (budgets; drop the UG-06 sentence).

## 3. Python fences

Each document runs its prelude and then its fences in order in one namespace
(`tests/unit/test_documentation_runtime.py:740-770`). The shrink only rewrites `n=` of a
`make_*` call and `density_bins=` (`:35-39`). Free names per fence at `af1f7356` (`fences.py`):

| old line | needs | goes to | change |
| --- | --- | --- | --- |
| 52 summary-as-data | `result` | page 1 | none |
| 104 bootstrap | `study` | page 1 | none |
| 291 result structure | `result` | page 1 | none |
| 333 contrast | `names`, `result` | page 1 | keep after 291 |
| 349 ratio | `result` | page 1 | none |
| 1450 save/load | `result` | page 1 | none |
| new (d) | nothing | page 1 | self-contained, section 6 |
| 188 battery | `result` | page 2 | none |
| 205 ledger | `battery` | page 2 | keep after 188 |
| 374 diagnostics | `result` | page 2 | none; it rebinds `support` to the diagnostics report |
| 503 group load | `support` from 374 | page 2 | must stay after 374, not after 188 (188 also binds `support`, to a battery report) |
| 646 run_all | `result` | page 2 | none |
| 818 balance | `result` | page 2 | none |
| 835 balance over time | nothing | page 2 | rebinds `study` and `frame`; harmless after the others |
| 925 sensitivity run_all | `result` | page 3 | none |
| 940 plug-in bound | nothing | page 3 | defines `plugin_fit` |
| 988 benchmark, 1005 marginal | `plugin_fit` | page 3 | none |
| 1053 grid | `ate_result` | page 3 | use `plugin_fit` (`make_linear_ate(1000, seed=1)`, W1 to W4, in-sample, seeded); no prose quotes its numbers |
| 1291 continuous dose | `CausalStudy`, `PointTreatment`, `LinearRegression`, `LogisticRegression`, `ConfounderStrengthGrid` | page 3 | add the imports |
| 1124, 1201, 1252 | nothing | deleted | open question 4 |
| 684 generated outcome | nothing | page 4 | split: the fit becomes the page's first fence, the `refute(tests=("simulated_outcome",), ...)` call its own fence |
| 720 measurement error | `ate_result` | page 4 | none |
| new default tests, new `planned_refits` | `ate_result` | page 4 | section 5.2 |

`PRELUDES` (`tests/unit/test_documentation_runtime.py:296-320`): keep
`"docs/user-guide/results-assessment.md": _RESULT`; add `"docs/user-guide/assessment.md": _RESULT`,
`"docs/user-guide/sensitivity.md": _RESULT` and `"docs/user-guide/refutation.md": ""`, in the
dict's alphabetical place. `test_every_documented_example_is_registered` (`:380-392`) fails
without them; `test_the_registry_names_real_documents` (`:425-436`) fails if an entry names a
missing file. Every fence uses the house fence `python` (`:395`).

## 4. Inbound links, toctree, source map, tests, ledger

### Links to update

From the full grep of `results-assessment` over `docs/`, `README.md`, `src/`, `tests/`, `scripts/`
(no hit in `README.md`, `src/` or `scripts/`):

| file:line (af1f7356) | now | change |
| --- | --- | --- |
| `docs/workflow.md:256` | `#sensitivity-analysis` | `user-guide/sensitivity.md` |
| `docs/workflow.md:284` | `#read-the-support-label` | none |
| `docs/workflow.md:315` | `#persistence-and-replayability` | none (h3 kept) |
| `docs/getting-started/quickstart.md:200` | `#read-the-support-label` | none |
| `docs/getting-started/quickstart.md:224` | `#run-the-assessment-battery` | `../user-guide/assessment.md#run-the-assessment-battery` |
| `docs/getting-started/quickstart.md:258` | `#sensitivity-analysis` | `../user-guide/sensitivity.md` |
| `docs/getting-started/index.md:34` | file, text "results, inference, and assessment" | text "read and save results" |
| `docs/user-guide/reading-output.md:4` | file, text "Results, inference, and assessment" | "[Read and save results](results-assessment.md) covers the estimate summary in more depth, and [Check a fitted result](assessment.md) its checks" |
| `docs/user-guide/reading-output.md:134,140` | support label, CI anchors | none |
| `docs/user-guide/survival.md:153` | file | none |
| `docs/user-guide/longitudinal.md:1065` | `#sensitivity-analysis` | `sensitivity.md`; the longitudinal row of "Other fits" keeps "as ... shows" true |
| `docs/user-guide/longitudinal.md:1094` | `#persistence-and-replayability` | none |
| `docs/user-guide/data-design.md:52` | `#clusters` | none |
| `docs/user-guide/capabilities.md:113` | file, "results and assessment" | link `results-assessment.md`, `assessment.md` and `sensitivity.md` in the third column (`test_documentation_capability_map.py` reads this page; run it) |
| `docs/api/sensitivity-validation.md:11` | file, "Results and assessment shows the common calls" | "[Sensitivity analysis](../user-guide/sensitivity.md) and [Try to break the result](../user-guide/refutation.md) show the common calls" |
| `docs/technical-reference/scope-and-refusals.md:858` | `#persistence-and-replayability` | none (X115's page; no edit needed) |
| `docs/examples/collaborative-tmle.ipynb:938`, `msm-projections.ipynb:905`, `point-treatment-tmle.ipynb:892`, `twins-causal-inference.ipynb:1206` | `#sensitivity-analysis` | `../user-guide/sensitivity.md`, markdown cell only |
| `docs/examples/twins-causal-inference.ipynb:1754` | file, "Results assessment describes each check of this page" | "[Check a fitted result](../user-guide/assessment.md) and [Try to break the result](../user-guide/refutation.md) describe each check of this page" |
| `docs/examples/plots.ipynb:1358` | file, "results, inference, and assessment" | link text "read and save results" |
| 16 notebooks, `#reading-a-summary` | | none |
| `tests/unit/test_assessment_contract.py:2250` | docstring names `docs/user-guide/results-assessment.md` | `docs/user-guide/refutation.md` |

`reviews/notebook-review/probes/*` (tracked) hold old snapshots with old anchors; they are review
records, not docs. Leave them.

Notebook markdown cells are outside the execution stamp (`test_documentation_runtime.py:48-54`),
so the stamps stay valid. X111 (c) will edit the same notebooks for UG-22; land this PR first or
rebase X111 on it.

### Toctree and indexes

- `docs/user-guide/index.md` toctree (`:20-34`): after `results-assessment`, add `assessment`,
  `sensitivity`, `refutation`. `nox -s docs` runs with `-W`, so a page missing from a toctree fails.
- `docs/README.md` (source map): no change. It names no user-guide page.
- `docs/api/results-assessment.md` and `docs/api/index.md`: no change. The API page shares the stem
  but is the docname `api/results-assessment`; nothing in Sphinx, the link test or
  `render_for_reader_review.py` (`BUDGETS` keyed by stem; only the guide page is rendered)
  collides. The API page links no guide page today; adding one is out of scope.
- `docs/roadmap.md`: if part (a) has merged, remove X110 (index row `:92`, section `:719-732`),
  fix X111's dependency cell (`:93`, "X110 for the tutorial links") and add a row to
  `docs/roadmap-delivered.md`, as the definition of done asks. If (a) has not merged, leave it.

### Tests that pin paths or anchors

- `tests/unit/test_documentation_runtime.py` `PRELUDES` (section 3).
- `tests/unit/test_documentation_links.py` resolves every relative link and every fragment
  against the target's headings (writing guide, R14). Every h2/h3 kept above keeps its anchor.
- `tests/unit/test_assessment_contract.py:2250` docstring (prose only).
- `tests/unit/test_documentation_capability_map.py` reads `capabilities.md`.
- No test pins the user-guide page list or a page's word count (`tests/prose.py:210` keys the
  reader area by the `docs/user-guide/` prefix).

### Prose ledger

At the branch head `tests/prose-report.md` has four rows for `results-assessment.md`. The id
hashes the file path with the sentence (`tests/prose.py:268-283`), so a moved sentence gets a new
id and `--update` drops its reason. Copy each reason by hand:

| id | sentence | after the split |
| --- | --- | --- |
| `4586d45d82ae` | "The curve refuses any other name, and it refuses an empty..." | `assessment.md`, new id, same reason |
| `e5e01d105588` | "An estimand you name that the fit never reported is such..." | `assessment.md`, new id, same reason if the sentence survives the rewrite |
| `d7f35b43edee` | "The slot runs every check that runs before a learner, so..." | stays on page 1, same id |
| `d696963a974b` (from `8fb4499d`) | "A fit of a treatment given once reports the percentile in..." | stays on page 1, same id |

New text will draw new `unlinked-claim` rows wherever a paragraph says a fit refuses or labels
"every/any/only" without a technical-reference link. Put the owner link in each such paragraph
(the refutation page's scope table and test reference especially).

## 5. New content for part (c), and the UG-05 rewrite

Every sentence below names the code or owner text it rests on. Write it in the reader's words
(library-words table: "try to break the result", "shuffle the treatment", "a column of pure
noise", "replace the outcome with one where we know the answer").

### 5.1 `assessment.md`, "What runs by default and what needs a flag" (UG-05)

1. The default `assess()` runs the summaries and any cheap re-estimate, such as the E-value, and
   refits nothing (`assessment.py:3459-3464`; `caps.py` run).
2. Each check declares its cost: `result.diagnostics.capability(name).execution` reads
   `"summarize"`, `"retarget"` (re-runs the correction step on the stored models) or `"refit"`
   (fits new models) (`AssessmentCapability` fields; `assessment.py:3459-3464`).
3. `include_retargets=True` runs the retarget rows, and `include_refits=True` runs the refit rows:
   `refute()`, `benchmark()`, `simulated_confounding()` (which also needs a grid), and
   `marginal_bounds()`, which fits extra regressions on the fit's folds without refitting the
   estimator (`assessment.py:583,6289,6304,5695-5698`).
4. The class belongs to the fit, not the name: a guarded DR-TMLE or longitudinal truncation curve
   is a refit (old `:612-614`; `assessment.py:637,848`), and an E-value that needs one more
   outcome regression is a refit (`assessment.py:6501-6504`). So read the row, not the list.
5. A row skipped for cost names the flag; a row that also needs a choice names the choice
   (old `:653-655`, `:1443-1446`; `_cost_refusal` message `assessment.py:3466-3473`).

### 5.2 `refutation.md`, "Try to break the result"

Lead (main path). A refutation test changes the problem so that the right answer is known, refits
the whole analysis, and checks the estimate against that answer. It can expose a bug, a leak or a
wrong setting; it cannot show that no confounder is missing, which is what
[sensitivity analysis](sensitivity.md) asks. (`refute.py:1-7`; `validation-methods.md:3005-3006`.)
Name the two entry points once: `result.diagnostics.refute(...)` and
`cleverly.validation.refute(result, ...)` (`refute.py:5629`).

`## Run the default checks`

- Fence 1 (from old `:684-702`): build `ate_result` with `make_linear_ate(n=200, seed=21)`, linear
  learners, `cross_fit=False`, `random_state=21`.
- Fence 2 (new): `report = ate_result.diagnostics.refute(random_state=21)` and
  `print(report.summary())`. About 60 refits with linear learners; fast.
- The defaults are `placebo`, `random_common_cause` and `subset` (`DEFAULT_TESTS`, `refute.py:194`),
  20 refits each (`refute.py:207,211`; docstring `:5687-5692`), so a call costs about 60 fits
  (`validation-methods.md:3363-3364`). The estimand defaults to `"ate"` (`refute.py:5632`).
- `placebo` shuffles the treatment, so the refits should average zero; a t statistic reads that
  (`refute.py:18-24`). It checks the code path, not your data's confounding (`:23-24`).
- `random_common_cause` adds a column of pure noise; the estimate should barely move
  (`refute.py:26-29`). `seed_spread=True` adds as many refits at fresh seeds to show how much the
  folds alone move it (`:5709-5712`).
- `subset` refits on random 70% samples (`subset_fraction=0.7`, `:5635`, `:5693`); their spread
  should match what the standard error predicts for that size (`refute.py:31-35`).
- `placebo_mode="draw"` draws the placebo from the treatment's marginal instead of shuffling; a fit
  over time uses `"markov"` (`:5695-5708`). `noise_nodes=True` adds noise at every time point of a
  fit over time and is refused on a point fit (`:5713-5716`).
- The seed: an unseeded call uses the fit's seed, records it, and repeats the report when passed
  back (`:5775-5781`).

`## Read the report`

- Old `:748-754` verbatim (one row per test, `passed`/`failed` only where a simulation study or an
  exact reference backs it, `None` otherwise; `bool(report)` raises `TypeError`, `refute.py:730-750`).
  Link [refutation operations](../technical-reference/validation-methods.md#refutation-operations)
  and name its "Verdicts and evidence" subsection in words for which fits get a verdict. Do not copy
  the rung table.
- Refused tests (old `:743-746`, generalized): the placebo and the negative control need a known
  no-effect value, 0 for a difference and 1 for a ratio; an outcome level such as
  `NaturalCourseMean` has none, so the call refuses those two before any refit and the others
  still run (`refute()` docstring `:5672-5676`; owner request table `validation-methods.md:3884-3897`,
  rule 3). In a combined report the row then defers on `tests` (`validation-methods.md:3911-3916`).

`## Check against a known answer`

- `dummy_outcome` replaces the outcome with noise unrelated to treatment and covariates, so the
  true effect is zero; `simulated_outcome` draws an outcome with an effect you set; `plasmode`
  also redraws the treatment from a model fitted to your data, so the test runs on a law built to
  resemble your rows (`refute.py:40-71`; `validation-methods.md:3016-3029`).
- Each reads three numbers against the true value: bias, the ratio of the reported standard error
  to the spread of the refits, and interval coverage. A reading passes when its 95% interval lies
  inside its band: bias within 0.20 standard deviations of the draws, a ratio in [0.85, 1.15],
  coverage in [0.88, 0.99] (`EquivalenceBands` defaults; `validation-methods.md:3839-3845`).
  `outcome_bands=` takes only an `EquivalenceBands` (owner rule 5, `:3890`).
- 400 draws by default (`DEFAULT_OUTCOME_REPLICATES`, `refute.py:199`); fewer prints the numbers
  with no pass or fail, and fewer than 10 is refused (`refute.py:1916`; `gen.py` run).
- Fence 3: old `:703-708` (`simulated_outcome=GaussianAdjustmentOutcome(effect=0.5)`), then old
  `:711-714` reading verbatim.

`### Which outcome to declare` (UG-14), a table the reader reads across:

| your outcome | `simulated_outcome` and `plasmode` | `dummy_outcome` |
| --- | --- | --- |
| continuous, `q_bounds=None` | `GaussianAdjustmentOutcome` (the default) | `GaussianIndependentOutcome` (the default) |
| continuous with `q_bounds` | `BoundedAdjustmentOutcome` | `BoundedAdjustmentOutcome(effect=0, adjustment_scale=0)` |
| yes/no | `BernoulliAdjustmentOutcome` | `BernoulliAdjustmentOutcome(effect=0, adjustment_scale=0)` |
| an event over time | `LogisticHazardOutcome` | the same with `effect=0, adjustment_scale=0` |
| competing events | `MultinomialHazardOutcome` | the same with every effect 0 and `adjustment_scale=0` |

Sources: `refute()` docstring `:5737-5751`; classes `outcome_processes.py:231,327,527,641,800,868`;
owner `:3265-3275`, `:3664-3670`. Below the table, the `q_bounds` rule in one sentence: a fit
that declares `q_bounds` takes only the bounded process, which draws inside those bounds with its
mean strictly inside them, and a fit without them refuses the bounded process
(`outcome_processes.py:641-649`; `refute.py:2852-2866`; owner `:3276` and the `q_bounds` row
of `:4033-4057`). One more: the default Gaussian declaration is refused on a yes/no outcome, so
declare the Bernoulli process there (`refute.py:2548`; `gen.py` run). Link the refusal table in
the same paragraph.

`### Which fits take a generated outcome` (UG-06), a short table, then "the refusal table in
[refutation operations](../technical-reference/validation-methods.md#refutation-operations) gives
every case":

| fit | what runs | what prints |
| --- | --- | --- |
| one treatment (TMLE, collaborative TMLE, DR-TMLE, adaptive IPTW) | all three tests on arm contrasts and levels, ratios, the natural course, regimes, policies and MSM coefficients; an incremental target through the plasmode only | pass or fail where a registered study covers the fit; bias only on a fit that reports no interval |
| a continuous dose | `simulated_outcome` on a policy target, with the scalar `effect`; no plasmode | as above |
| over time, end-of-study or repeated outcome | `dummy_outcome`, `simulated_outcome` with the Gaussian process, no `q_bounds`, and an in-sample (one-fold) fit; the plasmode on an end-of-study panel | numbers only |
| over time, survival or competing events | both tests with the hazard declarations | numbers only |
| structural nested mean; continuous-time survival | refused | |

Sources: owner targets `:3282-3299`, refusal rows `:4033-4057` (continuous treatment, `ipsi`,
axes), longitudinal `:3608-3683` (Gaussian only, `n_folds=1`, descriptive `:3672-3683`), plasmode
`:3538`, AIPTW bias only `:3381-3385`, verdict rows `:3826-3838`, continuous-time `:3527-3530`,
structural `:3796-3797`. Check each row against the owner once more when you write it.

`## Test the design with a control`

- `negative_control_outcome=`: an outcome the treatment cannot affect but that shares the
  confounding of the real outcome. A nonzero estimate flags leftover bias or a bad control, and the
  test cannot say which; a zero estimate does not prove nothing is missing (`refute.py:37-41`;
  owner `:4103-4107`). The array is required, so it is not a default test (`refute.py:192-193`;
  missing array raises `ValueError`, `:5802-5805`). A survival fit refuses it (`:5717-5720`).
- `negative_control_kind="pre_treatment"` declares a control measured before treatment; the call
  then refuses a control equal to an adjustment column or one the covariates almost fully predict,
  below `negative_control_floor=0.01` of its variance (`:5721-5728`; owner `:3706-3717`).
- `future_treatment` (fits over time only; a point fit refuses it, `refute.py:1374`, `gen.py` run):
  pass `future_treatment_control=`, one value per unit measured before the treatment at node
  `future_treatment_node + 1` and outside the history the fit adjusts for; the default node is 1.
  The code cannot check when the control was measured (`:5729-5736`; owner `:3719-3727`).
- Which of these print a verdict: link, do not list (owner `:3826-3838`).

`## How stable is the estimate`

- `bootstrap_stability`: refits on bootstrap samples whose units keep their folds and seeds, and
  reports the spread and the shift of the mean; no pass or fail (`refute.py:72-75`). 100 draws by
  default (`refute.py:202,6192-6193`), at least 2 (`refute.py:3929-3932`; owner rule 10 `:3895`); a fit given `split_plan=` refuses it
  (`:5676-5677`).
- `bootstrap_measurement_error`: fence old `:720-733` and old `:735-741` verbatim. Add:
  `measurement_error_rule=EmpiricalInclusionRule()` reads the tail probability and needs at least
  40 draws (`EmpiricalInclusionRule` signature; owner rule 11 `:3896`); 100 draws by default.

`## Count the refits first`

- Old `:763-770` verbatim, plus fence 4:
  `plan = ate_result.diagnostics.planned_refits(tests=("placebo", "subset", "random_common_cause"))`
  and `print(plan.summary())` (`_planned_refits.py:339`, facade `assessment.py:4141`; `gen.py`
  prints the table).

`## Go deeper`

- `### Save the draws as they finish`: old `:772-782` verbatim (`_refute_checkpoint.py:82`).
- `### Refute a sample of a large fit`: old `:784-800` verbatim, plus `sampling="units"` or
  `"clusters"` must match the fit's unit, else refused before any refit (`:5771-5774`; owner
  `:3240-3243`).
- `### Every test and argument`: two reference tables, linking the API page
  (`../api/sensitivity-validation.md`) for defaults in the same paragraph, because argument
  defaults belong to the signature (writing guide, "Facts a reader page borrows"). Table A, the ten
  tests of `_KNOWN_TESTS` (`refute.py:849-860`): test / what it does in plain words / what you must
  pass / default draws. Table B, the arguments of `refute.py:5629-5658` not covered above, one row
  each. Leave out a "verdict" column; link the owner instead.

Main path estimate: about 1,700.

## 6. New content for part (d), page 1, `## Check your own configuration`

1. When: the label reads `experimental` because no study covers your setup, or your learners,
   sample size or outcome type differ from the studied ones, and you want to know how the interval
   behaves. A coverage study draws many data sets from a process whose true effect you know, runs
   your analysis on each, and counts how often the interval holds the truth (`CoverageStudy`,
   `simulation.py:679-735`; owner [coverage studies](../technical-reference/validation-methods.md#coverage-studies),
   `:4108-4114`: one fit says nothing about repeated sampling).
2. Fence (new, self-contained, about one second; checked with `cov3.py`): a function
   `my_law(n, seed)` that returns a frame with `Y`, `A`, `W1`, `W2` and `{"ate": 1.0}`; then
   `CoverageStudy(dgp=my_law, estimator=lambda: TMLE(outcome_learner=LinearRegression(),
   treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False), n=300, n_replicates=50,
   estimands=("ate",), seed=1).run()` and `print(study.summary())`. Imports:
   `numpy`, `pandas`, `scipy.special.expit`, the two sklearn learners,
   `cleverly.estimators.TMLE`, `cleverly.validation.CoverageStudy`. Name the result `coverage`, not
   `study`, so it does not shadow the prelude's `study` for any later fence.
3. The three numbers: coverage, the share of intervals that contain the truth (`simulation.py:389`);
   bias, and root-n bias in `summary(detail="full")` (`:344,348`; `StudyResult.summary` `:581-599`);
   the SE ratio, the average reported standard error over the actual spread of the estimates, where
   1 means the reported uncertainty is honest (`:368`; owner `:4116-4120`). The reading line flags
   coverage below nominal by more than three Monte Carlo standard errors, or bias beyond three
   (`verdict`, `:601-613`). A failed draw is kept, not dropped (owner `:4122-4125`).
4. Limits: the numbers hold for the simulated process only, so make it resemble your data (rows,
   covariates, treated share, outcome type). Each draw is one full fit; `n_jobs=` runs them in
   parallel and `checkpoint=` resumes a stopped study (`simulation.py:704,721`).
5. The label: your study does not change the support label. Labels come from fixed rows in the
   package, each backed by a registered study (`_support_rows.py:1-12`), and the study only reports
   the label its replicates carried (`EstimandSummary.support`, `simulation.py:325,476-480`).
   Report your numbers beside the label as your own check, and link the
   [validation grid](../technical-reference/method-evidence/validation-grid.md) in the same
   paragraph (borrowed label fact).
6. One sentence: without writing a simulator, the `plasmode` test on [Try to break the
   result](refutation.md) reads the same three numbers on a process built from your rows.
7. One sentence on the route: `CoverageStudy` takes an estimator factory from
   `cleverly.estimators` and column names through `fit_kwargs` (`TMLE.fit` signature), not a
   `CausalStudy`; set the same learners and fold settings you fitted. (X123 item 1.)

## 7. Reader review (writing guide, "The reader review")

Required for all four pages: page 1 is restructured and the other three are new. Store the review
record under `rows/X110/review-bcd/`, outside the docs tree.

1. Mechanical report per page:
   `python scripts/render_for_reader_review.py docs/user-guide/<stem>.md --output /tmp/claude-0/plan-bcd/render`.
   Gated: no repeated bold opener, no step numbers, main path at most 2,000 words. If a page cannot
   reach 2,000 without moving main-path explanation into a dropdown, stop and ask (open question 3).
2. Answer key per page: Q7, the quiz answers, and the claim ledger. The ledger covers every
   scientific claim of the old page by line and sentence, with its fate (kept, simplified, moved to
   Details, moved to a named linked page, dropped with a reason). Section 2's fate tables are the
   skeleton; each DL row must name the owner paragraph that holds the claim, and a claim the owner
   lacks is kept on the reader page or routed to X115, never dropped. The accuracy reviewer
   approves the key and Q7 before round 1. Suggested Q7s: page 1 "When should you run a coverage
   study, and does it change the label?"; page 2 "Why does `assess()` not run the refutation tests
   by default, and how do you run them?"; page 3 "What does a cell of the planted-confounder
   surface not tell you?"; page 4 "Which outcome do you declare for a generated-outcome test on a
   yes/no outcome?".
3. Persona review: a fresh reviewer per round with only the reader view, the data-scientist card,
   the tells table and the prompt. At most three rounds per page, then report open flags.
4. Accuracy review with full repository access, using the guide's prompt and the claim ledger.
5. Pass criteria as in the guide; retained tells get a one-line reason in the PR body.

## 8. Checks to run

1. `pytest -q tests/unit/test_documentation_runtime.py -k "user-guide"` (the four pages and their
   neighbours), then `-k "collaborative-tmle or msm-projections or point-treatment-tmle or plots"`
   for the edited notebooks, and `pytest -q tests/unit/test_documentation_runtime.py -k <stem> -m slow`
   for each edited tutorial notebook (CLAUDE.md: after a notebook change).
2. `pytest -q tests/unit/test_documentation_links.py tests/unit/test_documentation_examples.py tests/unit/test_documentation_prose.py tests/unit/test_documentation_capability_map.py tests/unit/test_documentation_api.py`.
3. `pytest -q tests/unit/test_assessment_contract.py -k natural_course` (docstring only).
4. The fast suite: `pytest -q -n auto --dist loadgroup`.
5. `ruff format .` over the whole tree (it formats the Markdown fences), then `ruff check .`.
6. `python -m tests.prose`; judge each finding; `python -m tests.prose --update`; copy the four
   reasons of section 4 and write `accepted: <reason>` for each new retained row.
7. `nox -s docs` (`-W`).

## 9. Findings that need code or owner-page changes

Route these; none goes into this PR.

| to | item | evidence |
| --- | --- | --- |
| X124 | `refute()` and `refute_refusal()` annotate `dummy_outcome` and `simulated_outcome` as Gaussian or hazard types only, but the code runs `BernoulliAdjustmentOutcome` and `BoundedAdjustmentOutcome` (the API page renders the annotation) | `refute.py:1972-1977`, `:5644-5649`; `gen.py` runs |
| X124 | `refute_refusal` parameter types say "GaussianIndependentOutcome, LogisticHazardOutcome or None" and omit the multinomial, Bernoulli and bounded processes | `refute.py:2014-2017` |
| X124 | `refute()`'s `n_replicates` docstring gives the defaults for five tests and omits `bootstrap_stability` (100) | `refute.py:5687-5692`; `:6192-6193`, `:202` |
| X124 | the `refute.py` module docstring lists nine tests (no `future_treatment`) and describes `dummy_outcome` and `simulated_outcome` as Gaussian only | `refute.py:16-75` |
| X124, check | `CoverageStudy`'s `estimator` annotation is `Callable[[], TMLE \| LTMLE]`; whether `CTMLE`, `DRTMLE` and `AdaptiveIPTW` factories run was not settled here (the probe was slow and left unfinished) | `simulation.py:760` |
| X123 | `CoverageStudy` reaches only the engine route (an estimator factory plus `fit_kwargs`), so a reader cannot check "the analysis I fitted" from a `CausalStudy` method or result without re-expressing it. A `deepcopy(result.estimator)` factory works on a point fit (`cov.py`), but no page promises it | `simulation.py:679-735`; `TMLEResult.estimator` `estimators/base.py:516,602` |
| X115 | the owner's order sentence for the simulated-confounding stops omits `learned_rule_comparators`, which sits between `optimal_rule` and `learned_rule_level` in the code, so "the rest follow the learned-rule stops" is inexact; and no test pins that the table names every rule (UG-07's second half) | `validation-methods.md:2220-2232`; `_simulated_confounding_request.py:547-567` |
| X115 | already fixed at `af1f7356`, no action: the refuter table now has ten rows (UG-15 owner half, X115 S2) and the stop counts are gone (UG-07 owner half, X115 S3) | `validation-methods.md:3008-3029`, `:2215-2232` |

## 10. Open questions, with recommendations

1. **Keep `results-assessment.md` as the file for "Read and save results"?** Recommend yes: 16
   notebook anchors and seven page anchors stay valid. Renaming to `results.md` costs about 40
   link edits and notebook churn for a filename nobody reads.
2. **Name of page 2.** Recommend `assessment.md`, "Check a fitted result", keeping the h2 "Run the
   assessment battery" for the quickstart link.
3. **Word budget.** Recommend fitting each main path under 2,000 with `## Go deeper`. If page 1
   stays over after the trims in section 2, add a `BUDGETS` entry with a reason comment in
   `scripts/render_for_reader_review.py`, as `settings` has, and say so in the PR body; do not
   push main-path text into dropdowns.
4. **Planted-confounder examples.** Recommend keeping the binary example (on `plugin_fit`) and the
   continuous-dose example, and deleting the policy, PAR and strata examples behind the "Other
   fits" table and the owner link. The tests of record for those surfaces live in
   `tests/unit/test_simulated_confounding*.py`, not in these fences.
5. **The fixed quiz on a guide page.** Q1 to Q6 were written for a tutorial. Recommend keeping them
   and writing the key in task terms (Q1 "what question does the page help you answer"), and
   asking the maintainer only if a persona cannot answer Q2 for a page with no single result.
6. **Where part (d) sits.** Recommend page 1 under the support label, as UG-16 asks, with a
   one-line pointer from the refutation page's plasmode paragraph.
7. **Roadmap.** Recommend removing X110 in this PR only if part (a) has merged by then.
