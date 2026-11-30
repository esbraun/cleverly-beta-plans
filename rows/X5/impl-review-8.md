# X5 implementation review 8: registration and docs (cleverly-tmle 6f159e40e)

Scope: `git diff cc1833117^..6f159e40e` on `claude/project-thread-6opwy9`, three commits:
cc1833117 (the study artefacts), 0cacc5849 (registration and docs) and 6f159e40e (the reference
page and the remaining doc edits). Checked against plan rev 8.9 (1 scope, 3.4, 5.3, 6, 7 and 8 PR 1),
the 2026-11-30 learner-policy row of `guide/decisions.md`, the repo's `CLAUDE.md`,
`docs/development/{pull-requests,method-benchmarking,testing-strategy}.md`,
`.claude/rules/{documentation,docstrings}.md`, and the draft PR body. Every number below was read
from `tests/canonical/mediation_static/*.csv` and `property-replicates.parquet` at 6f159e40e.

**Verdict: fix, then open the PR.** No blocker. Two majors, both in the docs: the author order of
Hejazi et al. (2023) is wrong on five pages, and the evidence page says no cell sees the g + b
failure on law S when the committed `S_g2+b1` reading resolves it. One more major: the user guide
leaves out the one robustness finding a user most needs, that a wrong `h` breaks the indirect
effect's interval. Registration, the shared test-code edits and the support claim are sound. The
subset of `test_method_evidence.py` that exercises the shared edits passes for every registered
study (see "CI risk"). I predict no CI failure from the shared code.

## What I checked

| item | result | evidence |
| --- | --- | --- |
| Artefacts vs PR body | match | 12/12 primary rows; 277 property rows = 231 gated (81 calibration, 119 robustness, 9 root-n/efficiency, 6 rate, 8 necessity, 4 power, 2 type-I, 2 witness) + 46 readings (37 robustness, 9 n = 8000). Every gated row passes; 0 failed replicates. S `iie` 0.968 / 0.940, `iie_rr` 0.968 / 0.943, θ(1,0) 0.979 / 0.942; at n = 8000 S `iie` 0.999 / 0.954. All 27 gated calibration rows read `calibrated`. Witness: shipped 0.939, pooled 0.900. |
| `MEDIATION_MEASURED` (`src/cleverly/estimators/mediation.py:94-98`) | consistent with the plan | Plan 1 ships "binary and bounded continuous Y for two-level static, natural and IPSI effects, each measured in section 5"; 5.3 puts S-cont in the gated calibration family; open question 5 says "Bounded continuous Y is now measured (S-cont)". So S-cont's 6 calibration rows are what the plan intends for the interventional continuous claim. The label's claim is "the interval is calibrated with correctly specified nuisances, under Theorem 3's rates", and calibration on S-cont is exactly that claim for a beta outcome: it runs the fractional `b` fit, the `q_bounds` rescale and the `v` tilt on [0, 1] (all 6 rows calibrated, SE ratio 0.975 to 1.005, coverage 0.946 to 0.952). Robustness, rate, size and power are outcome-type-agnostic algebra plus the same code path, and the evidence page states the gap (limit "S-cont enters only the calibration family", `mediation-effects.md:517`). The implementer read natural-continuous as experimental, which is stricter than plan 1's wording and correct: S0 has a binary outcome. Sufficient. See m1 for the ratio scale. |
| `mediation_support` and docstring | correct | Learner-free; the supported text says correctly specified nuisances and Theorem 3 rates; experimental reasons for unmeasured, in-sample and three-arm. The doctest now reads `'supported'`. The module docstring (`mediation.py:36-38`) is accurate (flagged choice 4, below). |
| `EXEMPT_STUDIES` (`_support_rows.py:7317-7322`) | correct | Same form as the dose-response entry; names `MEDIATION_MEASURED` and `mediation_support` as the record. |
| Grid, matrix, how-to-read, method-evidence index | correct | Grid row in the point-treatment family with the pending-comparator label; matrix row in `technical-reference/index.md`; `how-to-read.md` pending row reads `medoutcon` at `307b576`, which the new `navigation.pinned_version` archive branch reads from the declared Dockerfile. |
| Clause bindings | correct | 19 rows covering every gated family's clauses; `none` is an established perturbation (69 rows elsewhere). The coverage-resolves reason for `root_n_and_efficiency` is the same reason the other rows give, with the rung named. The implementer's run of the `mediation-static` binding tests passed (21). |
| `EFFICIENCY_COLUMNS_ARE_READINGS` (`test_method_evidence.py:1036-1044`) | no weakening | For every study without the flag the assertion reduces to the old `flagged == declared == populated`. The new second assertion stops a study declaring readings it does not publish. |
| Endpoint checks for `mediation_robustness` and `submodel_witness` (`:2062-2093`) | no weakening | Filtered by property name, so a no-op for every other study; for mediation it recomputes each control on its declared side and the witness two-arm rule from the published columns. The study's own `coverage_witness_rule` uses the same band (0.92, 0.98). |
| `ENDPOINT_GATED_PROPERTIES`, `DIAGNOSTIC_PROPERTIES` (`:2411-2414`, `:2676-2679`) | no weakening | Both are set unions keyed by family name; no other study publishes `mediation_robustness`, `submodel_witness`, `mediation_robustness_reading` or a `calibration_reading` family (I checked every committed `properties.csv`). |
| `SAME_DRAW_FAMILIES` (`:2539-2542`) | correct | Plan 5.3: "A control arm that shares its parent cell's draws (... the untargeted plug-in ...)". The `S_iie__targeted` row and `S_b3__iie` are the same fits (both coverage 0.921, SE ratio 0.905), so the pair is exactly the declared sharing, as for `hazard-multinode`. |
| `TRUTH_BOUND_ELSEWHERE` + design test (`:2990-2994`; `test_mediation_static_design.py:1594-1646`) | acceptable, slightly weaker for this study | The shared test cannot read `dgp.truth()[estimand]` for a cell that writes three effects. The replacement binds every committed summary truth to the quadrature, ratios on the log scale, with a mutation control. It binds the summary, not each row, and at `rel_tol=1e-9` against the shared 1e-12 (m3). I confirmed all 1,008,000 rows carry one truth per cell, so nothing is mis-bound today. Other studies are untouched (`TRUTH_BOUND` is computed by exclusion). |
| NaN vs None in `calibration_reading_verdicts` (`property_verdicts.py:1327-1330`) | local | Only `mediation_static_properties` calls it; the committed table reads the column back as NaN, so writer and reader now agree. The design test moved to `pd.isna`. |
| Seed-test exclusion (`test_mediation_static_design.py:1266-1291`) | correct | Now that the study is registered, its own seeds are excluded from "used by others", and the final assertion became "registered exactly once". The shared `test_the_registered_studies_do_not_share_their_samples` still guards collisions across all records, and it passes. |
| `document.py` and `navigation.py` | correct | New `measured` branches for the two new families and the two robustness families in `_BIAS_GATED`; the archive-pin regex runs only after the `packageVersion` assertion misses, so other studies' pins are unchanged (the pending-comparator freshness tests pass). |
| Learner policy in docs | followed | The user guide opens with "You choose and check the models"; the reference page, evidence page and `methods-learners.md` say the user picks and validates all six learners, `pseudo_learner` included, that `validate()` reads the out-of-fold `g, h, q, r, b` only, and that the label reads no learner. No page certifies or singles out a learner class. |
| X130 links | none, correctly | `docs/roadmap.md` has no X130 entry, and no page links one. Pages say the tools are "planned" (flagged choice 1). |
| Roadmap links | resolve | X5, F43, X82 (part L added), X66 (part (m) added), F2 and Comparisons all exist as headings. |
| Citations | one wrong | Crossref: Díaz, Hejazi, Rudolph, van der Laan, *Biometrika* 108(3):627-641 (right); correction 111(2):723-726 (right); Tchetgen Tchetgen and Shpitser, *Ann. Statist.* 40(3):1816-1845 (right); Hejazi et al., *Biostatistics* 24(3):686-707 is **Hejazi, Rudolph, van der Laan, Díaz**, not "Hejazi, van der Laan, Rudolph" (M1). |
| Numbers in prose | match | Law-S limitation (0.968/0.940, 0.968/0.943, 0.979/0.942; n = 8000 0.954, 0.954, 0.941), the 16,000-draw RMS-SE and 0.948 pure-IC statements (both in `DIAGNOSED`), the witness 0.939/0.900, `S_h1+r1` coverage 0.677 with SE ratio 0.515, the 1.8 cost sentence (generated and test-bound), the remainder pins (−2.7306e-3, typeset 8.498e-4). |

## The implementer's four flagged choices

1. **X130 wording.** Agree. The public roadmap has no X130 row, so a link would break and a bare
   "X130" would name nothing a reader can find. "Planned, not built" states the fact; the PR body
   says the roadmap has no row yet. When the X130 thread adds its roadmap entry, that PR should add
   the link to the four sentences (n2).
2. **Author order.** Disagree for Hejazi et al. (2023). The implementer followed
   `rows/X5/sources-published.md:11` and `sources.md:14`, which have it wrong; Crossref, the
   journal and the old roadmap text give Hejazi, Rudolph, van der Laan, Díaz. See M1. Díaz et al.
   (2021) is right.
3. **Omitted second-law claim.** Agree. Plan 2.4 says the enumeration matches the corrected form
   "on two independent finite laws"; the second law (the reviewer's) is not in the repo, so no test
   backs it. The page claims only `tests/discrete_law_mediation.py`'s values, which
   `TestClosedForm` pins. Claiming the second law would break the rule that docs claim only what a
   test or artifact shows.
4. **Module docstring.** Agree. `mediation.py:36-38` now says the registered study measures the
   configurations of `MEDIATION_MEASURED`, which read `supported` when cross-fitted with two arms,
   and that everything else reads `experimental`. That is true and points at the single source of
   truth rather than repeating the list.

## Findings

### Major

**M1. Wrong author order for Hejazi et al. (2023).** The paper is Hejazi, Rudolph, van der Laan and
Díaz, *Biostatistics* 24(3):686-707 (Crossref for doi:10.1093/biostatistics/kxac002). The branch
writes "Hejazi, van der Laan, Rudolph" at `docs/references.md:2972`,
`docs/technical-reference/mediation.md:21`, `docs/technical-reference/natural-extension-verdicts.md:83`,
`docs/technical-reference/hard-stop-review.md:144`, `docs/roadmap.md:769-770` and
`src/cleverly/study.py:7589` (a refusal message). The previous `references.md` entry had it right.
Fix: restore "Hejazi, Rudolph, van der Laan & Díaz (2023)" in all six places (`grep -rn "Hejazi, van
der" docs src` plus the wrapped roadmap line). Also correct `rows/X5/sources.md:14` and
`sources-published.md:11` in this repo so the next reader does not copy it again.

**M2. The evidence page says no cell sees g + b on law S, but the committed reading does.**
`docs/technical-reference/method-evidence/mediation-effects.md:76` gives g + b on law S the status
"not robust in theory; the study cannot see the failure at n = 2000 on S", and the limits table
(`:513`) says these pairs fail "with no visible failure at n = 2,000". The run says otherwise:
`S_g2+b1__iie` (a reading) has bias −0.0080, −0.37 own SD, and a 99% interval (−0.0092, −0.0067)
wholly outside the 0.0054 margin. `S_g2+b1__ide` also reads +0.30 own SD. What the run lacks is a
*gated* control on S, because the engine pilot demoted the cell (−0.397 own SD against the 0.429
retention threshold, `mediation_static.py:328-332`). The plan reserves the "cannot see" sentence for
g + q and q + p (5.3); for a demoted g2+b1 it says only that g + b is "carried on S by the exact-law
pin of 4.1 and that reading, and in the study by S0 g2+b4". Fix: give the g + b row its own
status, for example "not robust in theory; no gated control on S. The reading `S_g2+b1` resolves the
iie bias (−0.37 own SD, 99% interval outside the margin) without a verdict, and `S0_g2+b4` is the
gated control". In the limits row keep only g + q and q + p as "no visible failure", and add g + b
on S as "visible in a reading, gated on S0 only".

**M3. The user guide omits that a wrong `h` breaks the indirect effect's interval.**
`docs/user-guide/mediation.md:111-116` tells the reader that with a wrong treatment model or
confounder model "the estimate stayed close to the truth but was up to 1.8 times as variable". A
reader will take that as the cost of a wrong model. But the run shows the cost of a wrong
`mediated_treatment_learner` (h) is a broken interval. The indirect effect's reported SE falls to
about half its empirical SD, and coverage falls to 0.68 to 0.73 (`S_h1__iie` 0.732, `S_h1+r1__iie`
0.677, `S_q1+h1__iie` 0.708; S0 `h1` nie 0.808). The evidence page states it (`:515`). The user
guide is the page that tells a data scientist how much to trust the interval, and
`.claude/rules/documentation.md` says a condition a claim needs stays in plain words. Fix: add one
sentence after `:116`, for example: "With a wrong model of the treatment given the mediators
(`mediated_treatment_learner`), the estimate of the indirect effect stayed close to the truth, but
its reported standard error was about half its real spread, and the 95% interval covered only about
70% of the time."

### Minor

**m1. The ratio scale of the natural effects has no calibration row, but the reference page says
it ships.** `docs/technical-reference/mediation.md:17` lists "the effects on the ratio scale (... and
the natural ones)" as "ships for a binary outcome". `MEDIATION_MEASURED` is keyed by functional and
outcome only, so `nde_rr` and its siblings read `supported`. Only S's three interventional ratios
have calibration rows, and `evidence.md` says so ("the natural ratios have no calibration row"). The
delta method on calibrated blocks makes this a small gap, not a wrong claim, but the page should
say it. Fix: in that row add "calibrated on law S's interventional ratios; the natural ratios rest on
the delta method over the calibrated S0 blocks, with no ratio row". If the plan intends them to stay
supported, add one sentence to plan 5.3 that says so.

**m2. The user guide does not say the continuous outcome's evidence is calibration only.**
`docs/user-guide/mediation.md:104-106` puts the bounded continuous outcome under `supported` with no
qualifier. The evidence page's limits row (`:517`) says S-cont enters only the calibration family.
Fix: add half a sentence, for example "for a bounded continuous outcome the study checked the
interval with correct models only".

**m3. The replacement truth binding is weaker than the shared one.**
`tests/unit/test_mediation_static_design.py:1619` compares the summary truth at `rel_tol=1e-9`, and
the mutation control (`:1642`) moves a truth by 1e-6. The shared test compares every replicate row at
`TRUTH_BINDING_TOLERANCE = 1e-12`, and its control moves a truth by 1e-9 relative. A summary truth is
a mean over rows, so one wrong row among 2,000 moves it by about 5e-4 of the error and could pass.
Every row is correct today (I checked all 1,008,000), so this is about the future strength of the
gate. Fix: run `_truth_findings` on `property-replicates.parquet` grouped by `(property, cell)`
(require one unique truth per cell, then bind it), use `rel_tol=1e-12, abs_tol=1e-15`, and move the
control's shift to 1e-9 relative.

**m4. The second sentence of the evidence page's intro is too broad.**
`mediation-effects.md:7-8` says "Every fit is cross-fitted on ten folds at n = 2,000". The rate cells
run at n = 500 and 8,000, and the readings run at 8,000. Fix: "Every fit is cross-fitted on ten
folds, at n = 2,000 unless a cell names another size."

### Nit

**n1. Source lines over 100 characters** in prose:
`docs/user-guide/mediation.md:25` (158), `docs/technical-reference/mediation.md:183` (112) and
`:195`, and `docs/architecture-invariants.md:210`. The table rows of `mediation.md:15-21` are
fine. Fix: rewrap the prose lines.

**n2. Follow-up for X130.** When X130 joins `docs/roadmap.md`, link it from
`user-guide/mediation.md:27`, `technical-reference/mediation.md:232`, `mediation-effects.md:422`
and the limits row. Record this in the X130 thread rather than in this PR.

**n3. PR body.** The Docs list should name `src/cleverly/study.py` once M1 touches it. The "Checks"
line for `test_method_evidence.py` can now cite this review's run (below).

## CI risk

The implementer reran only the `mediation-static` cases and the unparametrized cases after the
shared edits. I ran the rest at 6f159e40e with the repo's `.venv`, `-n 2 --dist loadgroup`, in two
batches.

1. **The shared-edit subset**: every parametrized case, for every registered study, of
   `test_the_exact_bound_flag_agrees_with_the_module_and_the_published_columns`,
   `test_every_verdict_is_the_consequence_of_its_recorded_endpoints`,
   `test_no_property_row_publishes_another_row_s_verdict`,
   `test_property_families_do_not_reuse_a_law_and_seed`, all of
   `TestPropertyTruthsAreTheDeclaredLawsOwn`, `test_the_published_table_is_the_one_its_results_render`,
   `test_every_quoted_value_is_the_one_the_generator_writes`, `test_the_table_reaches_every_family_of_result`,
   the pending-comparator and off-grid freshness tests, `TestTheStudyPagesArePlacedByFamily`, the
   grid and matrix link tests, `TestPropertyDifferential`, `TestDeclaredRules` and the seed-sharing
   test. Result: **1,634 passed, 281 skipped, 0 failed** in 3 min 06 s (1,915 selected). The skips
   are the standing ones: no cross-fit overfitting cells, no comparator, or no property cells.
2. **The rest of the file** (`-k "not (<batch 1>)"`, 10,768 cases), with a 30-minute limit: the run reached 42% (4,596 cases) before the limit stopped it, with **4,097 passed, 499 skipped and 0 failed**. The cases it reached are spread across the file's classes and studies in `loadgroup` order. The other 58%, mostly the 540-case table and negative-control parametrizations, were not run here. None of them reads a changed shared name except through the generator functions that batch 1 already covered.

Prediction: no CI failure from the shared test code. Each shared edit either keys on family names
that only this study publishes or reduces to the old assertion when the new flag is absent. The
remaining risks are outside this file and were not run here: `tests.prose` and `docs_impact` after
the M1 to M3 edits, and `nox -s docs` after any rewrap.

## Disposition

Fix M1 to M3 and m1 to m4 in one docs commit (M1 also touches `study.py`'s refusal text and the
tests that quote it, if any: `grep -rn "van der Laan, Rudolph" tests`). None of them changes a
verdict, a gate or an artefact, so no study reruns. Then run `python -m tests.prose`,
`python -m tests.docs_impact --worktree --body-file <body>` and `nox -s docs`, and open the PR.

## Addendum: CI tiers after the merge of `main`

Found after the report was sent. `origin/main` (7ed98ccdb) adds `tests/tiers.py` and
`tests/ci-budget.json`, and `tests/unit/test_test_tiers.py` requires every test module that imports
`tests.studies` or `tests.canonical` to be listed in `ONCE` or `EVERY_WITH_STUDY_IMPORTS`. The
cleverly-tmle worktree is in the middle of merging `main` (staged, not committed). The two branch
modules that import study code, `tests/unit/test_mediation_static_design.py` and
`tests/unit/test_mediation_registry.py`, are listed in neither, so CI will fail on the merged branch
(**major M4**). Fix: add both to `ONCE`, because their subject is a declaration and a committed
artifact. Check every new mediation module against the rule, and keep each group inside
`tests/ci-budget.json`. Then run `pytest -q tests/unit/test_test_tiers.py`.
