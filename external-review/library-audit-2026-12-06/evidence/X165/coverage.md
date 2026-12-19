# X165 coverage

Pinned cleverly-tmle commit `7f92b9e2` (main, 2026-12-07). Verdicts: pass, a finding id, pending
(with what it waits on), or n/a with the reason. Probes are in `probes/`; each runs in the cloud
venv (`cleverly[dev]` plus CatBoost, Python 3.13, cleverly 0.2.10 at the pin) as
`python <plans>/external-review/library-audit-2026-12-06/evidence/X165/probes/pNN_*.py` from the cleverly-tmle clone. Asymptotic checks use
k = 3 SE unless stated; the smoke alarm rule is the plan's (coverage below 0.90, or |bias| above
4 MCSE and above 0.1 SD). The four families: SNMM (`StructuralNestedMean`, `snmm`), BP
(`BlipProjection`, `blip_projection`), LR (`LTMLE(regimens=LearnedRegimen())`), SEP (`Separable`).

## C1 promise inventory

| item | verdict |
| --- | --- |
| inventory written | pass: [promises.md](promises.md), P1 to P34 |
| tutorial `two-decision-rules` | pass: it has no slow-tier refit cell; its 9 documentation-runtime tests pass (`-k two-decision`, 5 s) |
| tutorial `separable-effects` (slow tier) | pass: `pytest tests/unit/test_documentation_runtime.py -k separable -m slow`, 1 passed in 116 s |
| prose of `two-decision-rules` against its outputs | pass: every number in the prose (58.9%, 54.7 to 62.9, 0.5537, 0.5579, 0.4600, 1,104 and 555 followers, max weight 6.09, fold disagreement 0.053 and 0.079, gains from 0.011, rule cut-offs) matches the stored outputs |
| prose of `separable-effects` against its outputs | pass: the at-a-glance and results prose (-18.6, -13.6, -5.0, +23.4, +1.0, +22.5 per 100 with their intervals; 0.1935 vs 0.3792; E-value 3.33 and 2.88) matches the stored outputs; the potassium part's `experimental` label is explained in the text |
| user-guide examples of SNMM, BP, LR, SEP | pass: each runs (p01, p04, p06 on the doc's seed 11 reproduces every printed number, p07) |

## C2 correctness

| item | verdict |
| --- | --- |
| SNMM exact identity: saturated `GLM` at population weights equals the truth of every blip, level and contrast | pass (p02): laws S2, S3, H, K, C, max error 1.4e-15 |
| SNMM known-truth smoke, cross-fitted `GLM` (5 folds), n = 2,000, 200 reps | pass (p02): laws S2 and H, every |bias| at most 2.0 MCSE, SE/SD 0.91 to 1.02, coverage 0.920 to 0.960; no alarm |
| BP known-truth smoke, cross-fitted saturated learners (study `run_fit`), n = 2,000, 200 reps | pass (p05): laws P and K (three-level node 2), every |bias| at most 1.7 MCSE, coverage 0.915 to 0.965; no alarm |
| LR smoke against the data-dependent truth of the fold rules (study law and declared learners, own seeds), n = 2,000, 200 reps | pass (p06c): bias -0.0005 (-0.4 MCSE), mean SE 0.0205 vs SD 0.0194, coverage 0.950; no alarm |
| SEP reduction: equal levels equal the static arm | pass (p07): exact (relapse -0.034553, death -0.124063 in both) |
| SEP order: the other `first=` gives a different functional | pass (p07): -0.0557 vs -0.0470 |
| exact identities with X145 oracle learners; TMLE against one-step ladder | n/a for SNMM (a g-estimator, not a TMLE: no one-step counterpart) ; BP, LR, SEP: covered by the registered studies' exact-law tests (`test_blip_projection_exact.py`, `test_longitudinal_learned_regimen*.py`, `test_separable_effects_law.py`), which the audit read and did not rerun; the X145 one-step ladder has no route for these families (its routes are point TMLE) |
| invariances: row order, column order, non-default index, float32, nullable `Int64`, string and boolean treatment labels, dotted and spaced names, polars, Arrow-backed pandas, `pyarrow.Table` | pass (p01, p03, p04, p06, p06b, p07): exact to 1e-14 (float32 1e-8); string and boolean labels name the levels in the estimand |
| symmetry: reference swap inverts the contrast | pass (p01, SNMM exact) |
| path agreement: one-call form vs class, repeat with fixed seed, `save()`/`load()`, `n_jobs=1` vs 4 | pass (p01, p04, p06, p07): all exact (0.0) |
| `keep_learners=True` changes no number | pass (p08, SNMM: 0.0); BP takes no `keep_learners` (C7) |
| `max_memory_bytes` chunked path | n/a: SNMM and BP take no `max_memory_bytes` (TypeError naming the docs); LR and SEP run on the LTMLE engine, whose guard X163 audits |
| T8 one-node agreement with the point estimate | pass (p08): one-node SNMM blip 0.2373 (SE 0.0243) vs point TMLE ATE 0.2397 (SE 0.0245), 0.1 SE |
| T6 rule learned on folds separate from evaluation | pass (p08 fold record shape (folds, rows, K); the unit tests' fold-locality checks, and the registered study's fold-locality control at bias 0.090) |
| T6 always-fire and never-fire rules give the static answer | pass (p08): rules firing on 99% give 0.8030 vs always-treat 0.8020; with the outcome flipped, rules firing on 0 to 6% give 0.5675 vs never 0.5694 |
| nonzero witness for terms that vanish at the truth | pass by reading: the registered law tests carry mutation controls for each family (TR-S W tests, TR-B M1 to M8c, TR-L learned-rule mutations, SEP shared-coefficient mutation); the audit's own witness is p03d (an unidentified node-2 coefficient), which exposed **X165-F1** |

## C3 input edge cases

| item | verdict |
| --- | --- |
| n below the fold count | pass: `DataError` "need at least 10 observations" (SNMM, BP) |
| a level absent from a fold / 1% treated | SNMM: `GLM` separation `DataError` names the cause (p03, p03b); SEP: fits with `constant_node_plugin` and a `DataWarning` (p07b); LR: branch refusal names the empty branch (TR-L, unit-tested) |
| positivity violation (node 2 deterministic given node 1) | SNMM: **X165-F1** (binary and three-level nodes, p03d, p08, r01, r02); BP: refused before learners by the regimen-support check (p04b); LR: refused naming the empty branch, remedy text **X165-F9** (r03); weak positivity SNMM: smoke alarm, see findings-review-1.md (r04) |
| constant, duplicated, categorical covariate as a blip feature | **X165-F7** |
| constant, duplicated, categorical covariates as adjustment columns | pass (p03: categorical baseline fits) |
| NaN, inf, `pd.NA` in covariates or treatment | pass: `DataError` naming the column (p03, p04) |
| string, boolean treatment labels; nullable dtypes | pass (p01, p03, p06, p07) |
| constant outcome | SNMM fits (all blips 0); BP refuses with the documented constant-followers refusal (p04) |
| zero, negative and extreme weights | pass: negative refused (p03); zero weights on 10% of rows fit (p08); one weight at 1e6 refused naming an effective size of 1.00 (p08) |
| a 1,000-level categorical | pass (p08): `DataError` naming the column and its 759 levels with the encoding advice |
| one giant cluster; few clusters | SNMM pass (single cluster refused, 10 clusters `few_cluster_plugin`); BP **X165-F2** (fewer than 40 clusters crash at the default band; 60 clusters fit) |
| p > n features | SNMM and BP: `GLM` singular `DataError` naming separation (p03, p08) |
| ties at one time, no events in an arm (SEP) | pass (p07, p07b): no follower refused with a named regimen; no relapse in arm 1 gives `constant_node_plugin` with a warning |
| a dataset generator outside its documented range | **X165-F8** (`make_point_survival(causes=3)` raw `KeyError`); fixed with X183 in cleverly-tmle #1116 |
| user frame not mutated | pass (p03, p04, p07) |

## C4 errors and refusals

| item | verdict |
| --- | --- |
| SNMM refusal table (16 rows) | pass for 15 (p03, p03b, p03c: each raises `CapabilityError` with the documented code before any learner; `markov_order` is a data declaration, refused as unit-tested in W7); **X165-F1** for the `min_eigenvalue` row |
| SNMM classifier-as-regressor refusal | pass for sklearn classifiers; **X165-F3** for `GLM(family="binomial")` |
| BP refusal table (SR "Blip projections") | pass (p04): link, `msm=`, `regimens=`, node treatment and later covariate features, weights declarations, `horizons=` on end of study, unknown reference level, held treatment, continuous node, constant followers |
| LR refusal table (TR-L) | pass (p06, p06b): one node, another regimen beside it, `n_folds=1`, `repeats`, `n_bootstrap`, non-constant weights, `id=`, one-step, selecting pseudo learners (SuperLearner, `*CV`, a pipeline holding `RidgeCV`, `GridSearchCV`, the default library), SDR, non-binary node, refit, truncation curve, refute, `rule_kind="estimated"`; a plain pipeline without CV fits |
| SEP refusal table (SR "Separable effects") | pass (p07): every row checked fires with the documented type and code |
| `planned_fits` raises the same refusal | n/a for SNMM, BP, LR: no public preview (a study cannot declare these fits; the scale route calls the private `_planned_fits`, which counts exactly); LR's preview refuses with a named alternative; SEP through `CausalStudy.planned_fits` counts exactly (scale pilot: 600 of 600) |
| X145 composition fuzzer output for this surface | pending: X145's fuzzer enumerates point compositions; none of these four direct-only families is in its grid |
| promised warnings fire once and only when due | pass (p07b: one `DataWarning` per fit for boundary nodes); SNMM promises no positivity warning (diagnostic only), see F1 |

## C5 support-label honesty

| item | verdict |
| --- | --- |
| SNMM: `supported` only on `G42` keys | pass (p01 binary doc example experimental; p03d Gaussian two-node cross-fitted supported); the label is honest by key, but see **X165-F1** for a `supported` fit of an unidentified coefficient |
| BP: `G66.*` keys | pass (p04 doc example experimental; p05 law P cross-fitted with known weights) |
| LR: `G47` two nodes, `G66` three nodes, four or more experimental | pass in code (p06: two-node censored supported, uncensored experimental); docs **X165-F5** |
| SEP: `G49` (second cause first, held three-level) | pass (p07: two-level doc example experimental, nearest row G49) |
| support row ids unambiguous | **X165-F6** |
| summary text agrees with the label | pass (notes [1] name experimental, `[experimental]` after bands); **X165-F4** (band note) |
| X145 automated support cross-check | pending: read X182's cross-check output when it lands for G42, G47, G49, G66 |
| CatBoost (no family marker) reads adaptive (B2) | pass by key: none of G42, G47, G49, G66 names a learner, so a CatBoost fit inside a row's key reads `supported` (the rows' limits say the interval rests on the rate condition); in-sample SNMM with an adaptive learner takes `adaptive_baseline_plugin` (p03) |

## C6 scale

Done at L0 (X145 harness, 4 cloud cores, 16 GB; routes in `probes/x165_routes.py`, commands in
`scale/run_r0.sh`, tables in `scale/*-L0-table.md`; "LOADED" cells ran beside other ladders).
R1 learner time is estimated from one timed L1 CatBoost fit (90k x 102, 4 threads, 5.3 s) times
the counted fits; no R1 cell ran.

| route | R0 overhead | R1 learner time (est.) | overhead verdict | R0 peak (above data, designs) | top of n ladder | 1M x 100 (linear from the top rungs) | memory verdict |
| --- | ---: | ---: | --- | --- | --- | --- | --- |
| SNMM | 26.6 s | about 1,050 s (200 fits) | pass | 1.75 GB (2.9) | 300k: 4.72 GB, 2.9 designs | about 15 GB | major (1M line): [X165-F11](../../findings/X165-F11.md) |
| BlipProjection | 176 s | about 2,400 s (450 fits) | pass (< 0.5 x R1) | 4.19 GB (7.2 to 9.8) | 300k: harness guard at 9.6 GB, no library guard | about 38 GB | major (3 GB at R0, 8 designs, 1M line): X165-F11 |
| learned regimen LTMLE | 49.9 s | about 640 s (120 fits) | pass | 1.92 GB (3.0) | R0 only | about 19 GB if proportional | major (1M line, proportional estimate): X165-F11 |
| hazard-separable survival | 161 s | about 3,200 s (600 fits) | pass | 2.83 GB (42.9 wide-data designs; the pooled stack is the larger design) | R0 only | about 28 GB if proportional | to X137 under its pooled amendment (M_train not measured here) |

Exponents of library overhead: SNMM n 0.97 (100k to 300k), p 0.78 (20 to 300); blip n 1.05 (30k
to 100k), p 0.80 (20 to 100). All under the 1.3 and 1.5 lines. Estimated R1 wall time: blip about
43 min and separable about 56 min, so both defaults are usable (under 1 h on 4 cores) by the
estimate, separable at the edge. SNMM, BlipProjection and learned regimens have no public
`planned_fits`; SNMM and BlipProjection take no `max_memory_bytes` and have no memory guard
(evidence to X141). Evidence notes: [X137](../../../../rows/X137/audit-evidence-X165.md),
[X141](../../../../external-review/library-audit-2026-12-06/evidence/X141/audit-evidence-X165.md).

## C7 API consistency

| item | verdict |
| --- | --- |
| `random_state`, `n_folds`, learners, `n_jobs` names and defaults across SNMM, BP, LTMLE | pass: same names; SNMM and BP default `n_folds=10` like LTMLE |
| `keep_learners` | SNMM has it; BP does not (it takes `**refused`): minor inconsistency, folded into the minors PR as a docs note rather than a finding (BP's node fits are `LongitudinalResult`s whose learners `node_fit(t)` exposes) |
| result surface: `summary`, `to_frame`, `blip`, `contrast`, `save`, `diagnostics`, `sensitivity` | pass (p01, p04, p06, p07) |
| `to_frame()` columns stable | note: `support_reason` appears only when a row is experimental (p03d, a fully supported SNMM frame has no column); shared result code, left to X148 |
| no global state changed | pass by reading: no `np.random.seed`, warning filters or rcParams set in the four modules (grep) |
