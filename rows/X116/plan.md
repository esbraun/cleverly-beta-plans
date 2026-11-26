# X116 plan

Row: technical-reference method pages. The findings come from `reviews/tr-point.md`,
`reviews/tr-longitudinal.md` and `reviews/tr-other-methods.md`. Each one was re-checked against
cleverly-tmle main `773f0e0d` (2026-11-26). The reader is a statistician. This row changes docs
and tests only: no study and no change in `src/`. A finding that needs a code change goes to X124
(a message or docstring that misstates the code) or X123 (an option the API does not reach).

## Re-check against current main

| finding | state at `773f0e0d` |
| --- | --- |
| point S1 | Still stale. "The interval under a declared rule" (`point-treatment-tmle.md:723-735`) names only the logit and log scales. The code (`influence.py`, `_wald_interval` and `_asymmetric_interval`) also adds the residual to each side of a MOVER difference and a skew-widened t. `:798-799` says the binary rows "will be recomputed ... when the planned small-sample interval ships". That interval has shipped, and both audits have settled the study: `interval-audit-screen.csv` (logit) and `asymmetric-audit-screen.csv` ("settled by full refit of 3 groups: no verdict moves"). The same stale sentence is on `method-evidence/option-stopping-point.md:30-36` ("The ATE cells read a difference, whose interval is unchanged") and in its last accuracy bullet (`:215-218`). These are fixed in PR (a), because the fact is the same one (see X117 below). |
| point S2 | Still stale. `adaptive-tmle.md:517` reads "study S6 pending the declared run", which contradicts `:425-431`. |
| point M1 | Still open. `cv-tmle.md`, `collaborative-tmle.md` and `adaptive-tmle.md` never link `inference.md#small-sample-scale`. The point page links it only from the declared-rule paragraph. |
| point M2 | The docstring half is fixed: `tmle.py:1282-1295` now says `TMLE` refuses `"jackknife"` on every fit, which agrees with `inference.md#cluster-jackknife`. The estimator-options table still has no `cluster_variance=` row. |
| point M3 | Fixed. `CTMLE` now takes `selection_estimand`, and the page uses only that name. Dropped. |
| tr-scope S1 copy | Fixed. `point-treatment-tmle.md` no longer has the tuned-cap sentence (`:2747` says only that a fixed `cap=` is part of the policy). Dropped. |
| long ST1 | Still stale: `longitudinal-tmle.md:34`. |
| long ST2 | Mostly fixed. The three docstrings and `sequential-baselines.md:124` are correct, and SDR (`:2912`) and IPSI (`:3278`) state percentile and BCa. `parametric-gformula.md:214` still says it reports only `bootstrap sd`. The g-formula is a `_Baseline`: it gives the percentile interval under `experimental`, refuses BCa, and under a withheld interval (`adaptive_baseline_plugin`) prints the sd and percentile range as diagnostics (`estimator.py:10975-10982`). |
| long ST3 | Still stale: `sequential-baselines.md:131-132`, `structural-dynamic-effects.md:216` and `longitudinal-tmle.md:3256` (IPSI). `longitudinal_floor_family` returns `None` for every estimator but `"tmle"`, so these fits keep 20. |
| long ST4 | Still stale: `longitudinal-tmle.md:2665` ("fewer than 4 takes `few_cluster_plugin`"). Below `MINIMUM_T_REFERENCE_CLUSTERS` (3) the status is `no_cluster_variance_plugin`. `:2681` is already right. |
| long ST5 | Still stale: intro row `:21`. |
| long ST6 | Still stale: intro row `:18`, and the `regimens=` row at `:2162`. |
| long ST7 | Still stale: `:3783-3786`. The module docstring of `_simulated_confounding_longitudinal.py` covers held survival and competing-risk fits, censored or not. The clustered refusal stays (X66 (k)). |
| long ST8 | Still stale: `structural-dynamic-effects.md:286, 330, 462`. |
| long ST9 | Still stale: `longitudinal-tmle.md:3527-3537, 3593, 3650` and `parametric-gformula.md:383`. X106 is about to run close-row, which deletes `rows/X106/`, so these paths will lead nowhere even inside plans. |
| long MU1 | The Clusters table is fixed (`:2630` has a jackknife row). The Variations table still has no `cluster_variance=` row. |
| long MU2, MU3 | Still open. The SDR section does not link `sequentially-doubly-robust-estimation.md`. The repeated-outcome section does not link its study. The separable section does not link the tutorial. |
| long MU4, MU5 | Still open: the settings tables of the baselines and the g-formula, and no cluster paragraph on the g-formula page. |
| long MU6, MU7 | Still open. Each is confirmed by calling `planned_fits` and `assessment_capabilities` on each estimator before the text is written. MU7 includes `longitudinal-tmle.md:3774`, which lists `refute()` on `LTMLE`, `SDR` and `IPSI` only, against `validation-methods.md:1696, 3458`. |
| long MP1 | Folded into other MP3 (below), with a pointer from ST1. |
| other ST1 | Still stale, in a new way. `dose-response.md:353-355` says three of six paired rows are red, but the run was regenerated on Fix-9's density: 5 of 6 pass and one is red (`h=2, a=3.5`, unaccounted under the failure-accounting worst case, owner `X93-failure-worst-case`; `method-evidence/dose-response-npcausal.md:80-91`, `validation-grid.md:111`). `X93-upper-dose-calibration` owns nothing now (`roadmap.md:632`). |
| other ST2 | Still stale: RM19 (`supported-estimands.md:33`, `targeting.md:134`), X83 (`targeting.md:227`), RM40 (`theorem.md:578`, which should link `roadmap-delivered.md`), and RM13 and RM27 (`msm-projections.md:322, 334`). |
| other MU1 | Still open: `continuous-time-survival.md:432`. |
| other MU2 | Still open: no link from `msm-projections.md` to `dose-response.md`. |
| other MU3 | The scope page is done (X115 (d), "Known-score ATT and ATC"). The DR-TMLE "Refused by name" table still has no `conditional_form="known_score"` row, so this needs a link row, not a copy. |
| other MU4 | Still open: no assessment table on `msm-projections.md`. |
| other MP1 | Still open: no settings table, and no `MEASURED_DEFAULTS`, on `continuous-time-survival.md`. |
| other MP2 | Still open: `CoxHazard`, `StratifiedNelsonAalen`, `select_hazard` and the monotone-likelihood warning are not on any reader page. The scope's note that the jump-bound text is stale is resolved: #732 rewrote the section (`continuous-time-survival.md:53-104`). |
| other MP3 | Still open: `dr-tmle/index.md` and `supported-estimands.md` never mention survival. |
| other W1 | Waits on X6 part D (the bootstrap sentences at `continuous-time-survival.md:327` and the Evidence section). |

## PRs, in order

Each PR follows the same steps:

1. Check the plan against the code.
2. Edit.
3. Run `python -m tests.prose`: judge each finding, run `--update`, and record the `accepted:` reasons.
4. Run the link and doc tests and the `-W` sphinx build.
5. Run `python -m tests.docs_impact --worktree --body-file`.
6. Get an Opus 5.5 medium implementation review.
7. Merge on green.

1. **PR (a): point-treatment pages.**
   - S1: the declared-rule paragraph adds the margin on each estimate's inference scale. It lists the identity, logit, log, MOVER and skew-t scales and links `inference.md#small-sample-scale`. The "planned" sentence is replaced with the audit result on both the method page and the study page. Each states that the committed rows record the identity interval and that both audits recompute them with no verdict moving, and cites both screen files.
   - S2: the S6 table row.
   - M1: one sentence on each of the four pages naming the interval shape a reader sees, linking `inference.md#small-sample-scale`.
   - M2: a `cluster_variance=` row that links `inference.md#cluster-jackknife`.
2. **PR (b): longitudinal pages.**
   - False statements: ST1 to ST8, plus the ST2 remainder on the g-formula page.
   - The ST3 floor wording links `inference.md#few-clusters` and does not repeat the numbers beyond "the default longitudinal floor of 20; only `LTMLE` without repeated splits has lower measured floors". ST7 links `validation-methods.md` (its survival and competing-risk replay scope, `:1698-1772`) rather than restating the module docstring. The ST1 pointer names `dr-tmle/theorem.md#time-to-event-outcomes`. MU7 also corrects `longitudinal-tmle.md:3774`.
   - MU1: a Variations row.
   - MU2 and MU3: links.
   - MU4: the rows in the settings tables. Each keyword is read from the constructor, and each refusal from its raise site.
   - MU5: a g-formula Clusters paragraph.
   - MU6 and MU7: one sentence each, after calling `planned_fits` and `assessment_capabilities`.
   - If the diff passes about 400 lines, MU4 to MU7 move to a second PR.
3. **PR (b2): memory-calibration sources (ST9).**
   - Extend the existing copy directory `tests/diagnostics/x106_j2d_memory/`, which its `generate.py` already copies byte for byte and the page cites at `:3466`. Add every plans-only output the page cites, from plans git history: `fit.out` from both rev9 and the D recalibration (the README and the page say which run each citation reads), `packet10.out`, `band_check.out`, `band_check-outside.out`, `band-*.jsonl`, `fit11c-sum.out`, `bins.jsonl`, `dens.jsonl`, `coldterm.out`, `liblinear-readings.jsonl` and `witness11.jsonl`. Outputs only, no plans `.py` files.
   - `generate.py` computes the quoted ranges (1.35 to 3.50, 1.33 to 3.31, 1.32, and the band, parallel and gap ranges) from the copied records, and the test asserts the page text, as `test_the_reference_carries_the_generated_tables` does.
   - A claim backed only by a design review is restated from the copied output that shows it, or dropped.
   - `parametric-gformula.md:383`: drop only the "planning notes" clause, because PR #352 is public.
   - This copies data, not plans text.
4. **PR (d): dose, MSM and DR-TMLE.**
   - Other ST1: replace the copied counts with a link to the study page and its grid row, plus one sentence on the remaining red cell and its owner (`X93-failure-worst-case`).
   - Other ST2: say in words what each retired id measured, cite the evidence file or the pinned commit once, and link RM40 to `roadmap-delivered.md`.
   - MU2: the link from the MSM page to the dose page, stating which of the two has a band and which has a registered cross-fitted study.
   - MU3: a known-score row in the DR-TMLE refusal table, linking `scope-and-refusals.md#known-score-att-and-atc`.
   - MU4: an MSM "Assessing a projection" table, checked against `assessment_capabilities` and linking the owners. It copies no case list.
   - Other MP3 and long MP1: a "Time-to-event" row in `dr-tmle/index.md` Variations and a scope sentence at the top of `supported-estimands.md`. Both link `theorem.md#time-to-event-outcomes` and the X115 table at `scope-and-refusals.md#drift-corrected-survival-tmle`. The longitudinal page gets a pointer in ST1. No new page, because the theorem section and the scope table already hold the content.
5. **PR (c): continuous-time survival, without the bootstrap sentences.**
   - MU1: two sentences on `planned_refits()` and `sample_limit=`, linking `validation-methods.md#refutation-operations`.
   - MP1: a settings table with the columns setting, default, read on the study route, and changes the label. A test rebuilds the setting and default columns from `inspect.signature(ContinuousSurvivalTMLE.__init__)`, and the label column from `MEASURED_DEFAULTS` plus the other inputs `continuous_survival_support` reads (the default nuisances `hazard_library`, `censoring_library` and `treatment_learner`, and `cross_fit`, `causes` and `restricted_horizons`; `engine.py:617-619, 1771-1783`). It fails on any difference. The study-route column comes from `continuous_kwargs`.
   - MP2: a "Hazard learners" subsection covering `CoxHazard`, `StratifiedNelsonAalen` and `select_hazard`, the monotone-likelihood `ConvergenceWarning`, and whether that warning changes the label (checked in `survival/result.py`). It adds two refusal rows: a library with a member that is not a `CoxHazard`, and a library whose every member has a non-finite CV loss. Each row is read from its raise site.
   - W1 stays with X6 part D.

## Shared pages and other rows

- `scope-and-refusals.md` is only linked (X115 is closed).
- `method-evidence/option-stopping-point.md` belongs to X117 (evidence pages), which is unclaimed. PR (a) changes only the two stale sentences there, and X117 starts from them.
- `inference.md` is only linked.
- The plan was reviewed by Opus on 2026-11-26. Its one blocking finding (other ST1 had moved since Fix-9) and its should-fix findings are applied above.

## Out of scope

User-guide pages (X110 to X114), example notebooks (X118 to X122), and other MP4 (a
continuous-time survival notebook, which X120 or X122 owns).
