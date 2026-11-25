# P1 plan, PR 4: P1 leaves the roadmap, and the hte3 comparator of the EP curve (rev 2)

Base: cleverly-tmle main `84c3d521` (P1 PRs #701, #738, #750 and #757 merged at `80578dc3`).
Line numbers are at that commit and drift, so the implementer works from names. `plan.md` 1.1,
1.4 and 6 ("When P1 leaves `docs/roadmap.md`") assign this PR its work. The carry-overs come from
`plan-pr2.md` (answer 3, 1.5, 1.6) and `plan-pr3.md` (1.4, 1.5, 11, Revision 2). Rev 2 applies
`plan-pr4-review.md` (APPROVE WITH CHANGES). The Revision 2 table is at the end.

## 0. Verdict on the split

**PR 4 splits in two, and PR 4a merges before any comparator run.** A missing comparator never
blocks a method, a release or a dependent row (`docs/architecture-invariants.md` "Theory and
comparators", last row; `docs/development/method-benchmarking.md` "Comparator runs pending";
`guide/decisions.md` 2026-10-14). The recoding and the roadmap move depend on nothing. The
comparator needs a cloud pilot, a local R image, a smoke that checks the runner against hte3,
and a local queue slot with idle capacity.

| PR | content | merges when | CPU-h |
| --- | --- | --- | --- |
| **4a** | every refusal, status and text that names P1 recoded or repointed (2); F42 written (3); the P1 section and table row deleted, a `roadmap-delivered.md` row added; docs; the guard test | green CI | 0 (fast suite, `nox -s docs`) |
| **4b** | the hte3 comparison of `ep-cate` and `ep-crr` on identical nuisances, as a comparison artifact, not a registered study (4) | its artifacts are committed and the fast tier recomputes them. A red reading is published red and diagnosed. It blocks nothing shipped | pilot 6.7 (cloud); run about 30, ceiling 45 (local queue) |

The P1 plans row stays open between 4a and 4b, with the TRACKER status "PR 4b (hte3 comparator)
pending (not blocking)". X91 row 40 is the precedent. Nothing in 4a waits on 4b. `close-row` runs
in the plans PR after 4b merges (6).

## 1. Scope

In scope:

1. 4a: recode R7-ct, the non-TMLE method records, R-curve-ep and the curve sensitivity rows
   (2.1).
2. 4a: repoint every other refusal, status record, reason and doc line that claims P1 owns a
   current gap (2.2, 2.3). Write F42 (3).
3. 4a: delete roadmap P1 (`docs/roadmap.md:132`, `:1996-2056`), add its delivered row, and update
   the pages that link `#p1-ep-learner` or say "roadmap P1".
4. 4b: the comparison of the EP curve with hte3 `Lrnr_cate_EP` and `Lrnr_crr_EP` at `eac64673`
   (4).

Not in scope, and why:

- **The `ep-assessment` comparator** (`plan.md` 1.4 (g1) names it). No package computes those
  readings, as `ep-assessment.md:11-12` and its grid row already say, and hte3 has no analogue.
  No doc change is needed beyond the roadmap text that goes with P1.
- **A projection comparator.** No maintained package fits a projection TMLE on a declared basis
  (`conditional-projection.md:14-15`).
- **R8, scalar aggregates of an EP curve.** No API aggregates a curve, so nothing refuses and
  nothing is recoded. The roadmap sentence goes with P1, and one sentence in
  `conditional-effects.md` "The EP learner" points to the direct fit (2.4).
- **"Other losses and contrasts need their own derivations"** (roadmap P1, `:2049`). No refusal
  names it, and the EP learner is defined only on the two shipped scales. A new loss is a new
  roadmap request when someone needs one. It is dropped and not moved to F42, which keeps claims
  blocked by a missing argument.
- **The reporting-owner move to F42** (`plan.md` 6). No P1 study has a red row. The four gated
  studies cannot publish one, and `projection-methods` (reporting) reads 22 passed and 0 red
  (`red-cells.md:480`). The red-cell owners table names no P1 row.
- **No study is regenerated.** The implementer greps the committed artifacts under
  `tests/canonical/` for each changed message before committing. A generated table that quotes one
  is regenerated as a document, not a study.
- **Why R7-ct opens no F row.** `plan.md` 1.4 (b) calls this "missing fundamental theory", and F39
  holds the analogous fixed-dose curve. But the request as declared names arms that do not exist.
  A smoothed conditional dose contrast would be a different estimand, which a future request
  would declare. The refusal is a declaration error (`scope-and-refusals.md:29`), as
  `TMLE_WITHOUT_MODEL_REFUSAL` is.

## 2. PR 4a: code changes

Every refusal stays raised before any learner. Each new or changed text is pinned by its existing
pre-fit test, updated. An `API_REDIRECTION` or `INVALID_DECLARATION` carries no roadmap
(`test_refusal_codes.py`, `TestOnlyAGapNamesARoadmapItem`). `API_REDIRECTION` promises a working
call (`_refusal.py:44-46`, `scope-and-refusals.md:33`). So a redirection is emitted only where the
call it names runs (B2).

### 2.1 Recodes

**R7-ct.** In `effect_modification.py`, one module-level record replaces `COMPOSITION_GAPS`,
`_COMPOSITION_ALTERNATIVE` and `effect_modification_gap`. It is raised from
`effect_modification_data_refusal`. Code `INVALID_DECLARATION`, no roadmap. Text: "A conditional
contrast compares two arms, and a dose has none: the effect of two fixed values of a continuous
treatment, or of a treatment with a continuous component, is not pathwise differentiable in a
nonparametric model." Alternative: "Discretize the treatment and declare treatment= and
reference=, or fit DoseResponseTMLE for the dose-response curve." The `vector` kind has a
continuous component (`data/causal_data.py:109-112`).

**Method records of a conditional contrast** (`CausalStudy._effect_modification_methods`,
`study.py:6365-6413`, B1). Today the loop sends every record other than `tmle` and `ep` to the
`else` branch. That branch also catches `riesz_tmle`, and `drtmle` and `collaborative_tmle` when
`tmle_refusal is not None` (`model=None` or a CV-sized sieve). The branch gets explicit cases:

| record | when | record after 4a |
| --- | --- | --- |
| `tmle`, `ep` | always | unchanged |
| `drtmle`, `collaborative_tmle` | `tmle_refusal is None` | unchanged (their PR 3 availability records) |
| `drtmle`, `collaborative_tmle` | `tmle_refusal is not None` | `tmle_refusal` itself (`TMLE_WITHOUT_MODEL_REFUSAL` or `TMLE_CV_SIEVE_REFUSAL`, both `INVALID_DECLARATION`) |
| `gcomp`, `ipw`, `parametric_gformula`, `atmle` | always | the incoming record, which is already true and not a gap: `BASELINE_POINT_REFUSAL`, `IPW_POINT_REFUSAL` (`API_REDIRECTION`), `ATMLE_POINT_REFUSAL` (`INVALID_DECLARATION`) |
| `adaptive_iptw`, `sdr`, `ipsi`, `riesz_tmle` | always | new `API_REDIRECTION`: "{name} has no projection target for a conditional contrast. A conditional contrast is fitted by method='tmle', 'drtmle' or the per-arm 'collaborative_tmle' with model= declared, or by method='ep' for the curve." Alternative: "Fit method='tmle' with model= declared, or method='ep' for the curve." |

`riesz_tmle` is redirected rather than given its R1 record: R1's catalog (`roadmap.md`, R1
section) lists no `ConditionalContrast`, so an R1 pointer would promise work that R1 does not
hold. The redirection is true today.

**Curve rows: per-operation resolution** (`assessment.py`: the EP `truncation_curve` row at
`:893-905`, `curve_sensitivity_refusal` and `_CURVE_SENSITIVITY` at `:5802-5841`, resolved in
`_curve_fit_wide_rules`). Every row of `_STRUCTURAL_SENSITIVITY` is resolved per curve and per
operation:

| curve | the target fit's row for the operation | the curve's row |
| --- | --- | --- |
| projection curve | available on the producing fit | `API_REDIRECTION`: "A curve is computed from a fit and reports no estimand of its own. Run {operation} on the fit that produced the curve." Alternative: "Call it on the producing fit, naming a coefficient such as 'cate_projection[W1]'." |
| projection curve | refused on the producing fit (R9 and R-ovb-strata, now X82; R-ovb-ratio, X82; R-evalue-slope) | that fit's own record: its code, roadmap, text and alternative |
| EP curve | available on the same-basis projection by `method="tmle"` at the curve's scale | `API_REDIRECTION`: "An EP curve has no influence curve, and {operation} reads one. The projection on the same basis is the related estimand it is defined for." Alternative: "Fit ConditionalContrast(..., model=basis) with method='tmle' and run {operation} on that fit." |
| EP curve | refused on that projection | that projection's record, prefixed by "An EP curve has no influence curve. On the projection on the same basis, " |

The EP `truncation_curve` row: `API_REDIRECTION`, status `UNAVAILABLE` as `CURVE_REFUTE_REFUSAL`.
Text: "The truncation curve reports an estimate and its interval at each bound, and an EP curve
has no interval. The projection on the same basis has both." Alternative: "Fit
ConditionalContrast(..., model=basis) with method='tmle' and call truncation_curve() on that fit."

The "same-basis projection" row is resolved from the curve's scale and its estimand flags
(strata, weights, missing data) through the same availability predicates the projection fit
uses. It is computed without a refit. `conditional-effects.md` states when the EP curve and the
projection target the same function. On the difference scale, with a fixed sieve and the
least-squares final stage, both target the best approximation in that basis. With a CV size or a
declared learner they do not. The refusal does not say this.

### 2.2 Repointed to the item that owns the missing work

Settled with the coordinator (open question 1): F42 keeps the EP theory claims. Gaps that a
natural extension closes go to the main items that hold their siblings. Records whose own text
says a derivation is missing go to F5, as kept claims (B3). Reason: a future-investigation row
holds a claim that "needs an argument of a new kind" (`roadmap.md:207-211`). F5 already holds
DR-TMLE and C-TMLE claims of exactly this form.

| record | site | code | to | why |
| --- | --- | --- | --- | --- |
| R-dr-ratio | `estimators/drtmle.py` `PROJECTION_RATIO_REFUSAL` | `IMPLEMENTATION_GAP` | **F5**, kept claim, asymptotic | the weight $\mathrm{expit}(\varphi^\top\beta)$ is not known, so BCLG Theorem 1 with a known weight does not carry it, and the text says no derivation covers it |
| R-dr-bivariate | `PROJECTION_BIVARIATE_REFUSAL` | `IMPLEMENTATION_GAP` | **F5**, asymptotic | "no derivation here says what it must condition on" |
| R-ct-strategy | `estimators/ctmle.py` `PROJECTION_STRATEGY_REFUSAL` | `IMPLEMENTATION_GAP` | **F5**, regularity | a selector path chooses its mechanism by the arm-means loss, and the shared design has no derivation for a weighted target. X51 excludes paths that need their own derivation |
| `reduced_regression_plugin` | `_inference_status.py` (`reopened_by`; the "P1 in docs/roadmap.md" reason and "P1 in the roadmap" note) | status | **F5**, asymptotic | the interval needs a conditioning term to vanish that no fit can check |
| R-dr-missing, R-dr-strata, R-dr-one-step | `PROJECTION_MISSING_REFUSAL`, `PROJECTION_STRATA_REFUSAL`, `PROJECTION_ONE_STEP_REFUSAL` | `IMPLEMENTATION_GAP` | **X62**, new part (h) | per-term reduced regressions over a shipped mechanism; X62 holds the other DR-TMLE and C-TMLE compositions |
| R-dr-tools, C-TMLE curve tools | `DRTMLE_CURVE_TOOLS_REFUSAL`, `CTMLE_CURVE_TOOLS_REFUSAL` (`effect_modification.py`) | `IMPLEMENTATION_GAP` | X62 (h) | diagnostic tools on those fits' curves, not further C-TMLE targets |
| R-ct-data | `PROJECTION_DATA_REFUSAL` | `IMPLEMENTATION_GAP` | **X51**, new part (f) | the per-arm point contract for strata and missing data, a further C-TMLE point target |
| R9 (`missingness`, `tipping_gamma`, `simulated_confounding`, `marginal_bounds` of a projection) | `assessment.py` `projection_operation_refusal` (`:394-413`) | `IMPLEMENTATION_GAP` | **X82** | rows in part G "Further sensitivity requests" (tilt, `tipping_gamma`), part F (simulated confounding), part H (marginal bounds) |
| R-ovb-strata | `sensitivity/omitted_variable.py` `PROJECTION_STRATA_BOUND_REFUSAL` | `IMPLEMENTATION_GAP` | X82 part G, "Remaining linear functionals" | a representer per stratum and marginal coefficient |
| R-int-strata, R-ep-int, CDE curve tools | `INTERMEDIATE_STRATA_REFUSAL`, `EP_INTERMEDIATE_REFUSAL`, `CDE_CURVE_TOOLS_REFUSAL` | `IMPLEMENTATION_GAP` | **X63**, new part (e) | the CDE clever covariate or pseudo-outcome, with $1\{Z = z\}$ and $q_z$, in a shipped construction |
| EP optimal value with a declared final learner | `interventions/learned.py` `ep_rule_condition` (`:2756-2809`), a support condition appended in `tmle.py:4162-4166` | `INFERENCE_GAP` record, used as a condition | **F42** | no limit is claimed for a final learner (EPL Sec 7.1). The fit runs with its interval labelled experimental |
| R1 (`EP_INTERVAL_REFUSAL`) | `estimators/ep.py:100-111` | `INFERENCE_GAP`, no roadmap | add `roadmap="F42"` | the curve's missing limit law |
| EP curve experimental reasons (CV size, declared final learner) | `estimators/ep.py` `ep_support` reasons | label reasons | append "F42 in docs/roadmap.md holds the missing argument." | the claims F42 keeps |

F5's three new rows are reworded as kept claims ("a derivation of ..."). Each refusal text is
already true for that framing, and the texts do not change; only the roadmap ID changes. If a
later audit finds a natural extension for one of them, the Eligibility record and the text
rewrite go with the move to X62 or X51, not here.

### 2.3 Comment policy and stale claims

`roadmap-delivered.md` lets code comments name delivered items by ID. So provenance citations
stay: "R6 of the P1 plan", "P1 part (a)", "(P1 PR 3)", "P1 plan 5.2", about 86 lines in `src/`. No
sweep. A text that claims P1 *owns a current refusal or gap* changes. These are the sites:

- `estimators/tmle.py:1105-1110`: the docstring lists strata, repeats, the bootstrap, an
  intermediate and a missing treatment as refused "(P1 in ``docs/roadmap.md``)". All of these now
  compose. Rewrite it to name what refuses today.
- The "Returns ... roadmap ``P1``" docstrings of the helpers being recoded:
  `effect_modification.py:95` (deleted with the helper), `assessment.py:404` (R9 now names X82),
  `assessment.py:5813` (the curve helper, rewritten for 2.1).
- "outside P1": `effect_modification.py:70`, `:85`, `study.py:4630-4631`
  (`_refuse_conditional_contrast` docstring: "The compositions outside P1 (R7)" becomes "a dose
  (R7-ct) and strata beside an intermediate").
- `effect_curves.py:745` and `:780` ("every row refuses on a curve (P1)") become the 2.1
  per-operation resolution. `assessment.py:5825` and `tmle.py:4162` take the new owner.
- Kept as provenance: `sensitivity/_simulated_confounding_request.py:254` ("R9 of the P1 plan")
  cites the plan and claims no ownership. `_support_rows.py:874` ("the ATE (P1)") is the support
  family. `tests/studies/ep_cate.py:753` and `ep_crr.py:537` (`COMPARATOR.reason`) are replaced in
  4b.

### 2.4 Docs

| page | change |
| --- | --- |
| `docs/roadmap.md` | delete the P1 row (`:132`) and section (`:1996-2056`); add the F42 grid row and contract (3); X62 (h), X51 (f), X63 (e); X82 rows in part F, part G (both tables: the R9 tilt and `tipping_gamma` rows; "a stratified projection" and "a log-ratio projection coefficient" in "Remaining linear functionals", the second for R-ovb-ratio, which names X82 and has no row today, S1) and part H; F5 kept-claim rows for R-dr-ratio, R-dr-bivariate, R-ct-strategy and the DR-TMLE projection interval with an estimated mechanism |
| `docs/roadmap-delivered.md` | new top row "P1 (EP learner compositions)": the projection with a missing treatment in sample, `strata=`, repeats and the full-refit bootstrap (`projection-compositions`); the EP rule interval with a declared sieve or learner (`learned-rule-ep-declared`); the CDE projection, the pooled outcome regression and the Rademacher projection band (`projection-evidence`); the score check under weights, clusters, missing outcomes, a pair of three arms and an in-sample ATE fit (`score-assessment-compositions`); a declared final learner on the log ratio; DR-TMLE and per-arm C-TMLE projections (`projection-methods`); the truncation curve, refutations and omitted-variable bound of a projection. It links the roadmap at the last main commit before 4a merges, which still holds the P1 section |
| `docs/technical-reference/conditional-effects.md` | `:664` rewritten with 2.1's per-operation outcome (M2); refusal table `:803-828`: codes and owners per 2.1 and 2.2, plus the method-record rows and the EP curve rows; the same-target condition of 2.1; in "The EP learner": "The average effect in a subgroup, which an average of the curve would estimate, is fitted directly: `PointTreatment(..., strata=[s])` with `ATE()` gives one estimate per level of a declared baseline column, and a projection whose basis holds the subgroup indicator gives it as a coefficient. A subgroup of a continuous modifier needs a derived column." (S5) |
| `docs/technical-reference/scope-and-refusals.md:93` | drop "a composition outside P1" and "roadmap P1"; name the owners |
| `docs/technical-reference/inference.md:316` | `reduced_regression_plugin` links `[F5](...)` |
| `docs/technical-reference/validation-methods.md:951` | R-ovb-strata links X82 |
| `tests/prose-report.md` | `python -m tests.prose`, judge, `--update`, `accepted:` reasons |

No data-scientist page names P1, so the reader review does not apply.

### 2.5 Tests (fast tier)

- **Guard: no text names a removed item** (`tests/unit/test_roadmap_layout.py`, new). Generic
  form, with no hand-kept tuple of removed IDs:
  - in `src/**/*.py` and every reader Markdown, RST and notebook source under `docs/` (except
    `roadmap-delivered.md`, `docs/_build/` and generated API pages), every match of
    `\b[XFRP]\d+[a-z]? in (``)?(docs/roadmap\.md|the roadmap)(``)?`, `` roadmap ``ID`` ``,
    `roadmap ID` in a table cell, and `roadmap\.md#[xfrp]\d+` must name a roadmap heading;
  - for P1 specifically, docs: every `\bP1\b` outside an allow-list of provenance and family uses
    (`P1 plan`, `P1 PR \d`, `P1 part`, `family P1`, `families P1 and P2`, `Probe P1`, `P1 primary`,
    the method-evidence "fixed before ... in the P1" sentences) fails; `src/`: `outside P1`,
    `` roadmap ``P1`` ``, `roadmap="P1"` and `reopened_by="P1"` fail.
  A self-test feeds one line of each pattern and requires a finding, and feeds each allow-listed
  form and requires none. A bare `"P1"` cannot be the `src/` pattern, because `"P1"` is a
  support-row family.
- **Existing check, moved together:** `test_inference_status_registry.py:171-208` already requires
  `reopened_by` to have a heading, `"{id} in docs/roadmap.md"` in the reason, `"{id} in the
  roadmap"` in the note, and `[id](` in the `inference.md` row. It fails until
  `_inference_status.py`, `inference.md` and F5 move together. `test_refusal_codes.py:553-571`
  fails any `roadmap=` literal without a heading.
- **Recode tests:** grep for `roadmap == "P1"` and `"P1" in`. Known sites:
  `test_conditional_contrast.py:178`, `:239`; `test_projection_refutations.py:349`;
  `test_curve_assessment.py:245-255`; `test_cde_projection.py:372`; `test_learned_rule_ep.py:607`
  (`"P1" in estimate.support.evidence` becomes F42); `test_simulated_confounding_attributable.py:331-338`
  (test-local prose only; reword, no failure expected). Each pins the code, roadmap, message and
  alternative.
- **Curve-row witness:** on one EP curve and one projection curve, one operation of each outcome
  of 2.1: a redirected operation (`omitted_confounding` on a difference-scale projection curve),
  one that carries the producing fit's X82 record (`missingness`), and the EP versions of both.
  The EP truncation row reads its text. Mutation controls (`tests/unit/_source_mutation.mutate`):
  invert `_is_ep_curve` in the resolver; make the resolver ignore the target fit's row (always
  redirect). Each must fail a test.
- **Method records:** `available_methods()` on a `ConditionalContrast` with a fixed basis, with
  `model=None`, and with a CV sieve. `drtmle` and `collaborative_tmle` read their PR 3 records or
  the TMLE refusal. `gcomp`, `ipw`, `parametric_gformula` and `atmle` read their incoming records.
  The four names of 2.1 read the redirection, with no roadmap.
- **Roadmap layout:** `test_roadmap_layout.py` (F42 has one row and one contract; P1 is gone) and
  the docs link test, which resolves anchors against headings.
- Checks: `pytest -q -n auto --dist loadgroup`, ruff, mypy, `nox -s docs`.

## 3. F42 text (4a)

Grid row, in the Future investigations table:

| investigation | kept claim | kind of missing argument | current boundary | details |
| --- | --- | --- | --- | --- |
| EP learner theory | an interval for the EP curve, pointwise or over a range; the EP curve with a sieve size chosen by cross-validation; a declared final learner on the curve, on either scale; the value of the optimal rule from an EP rule with a declared final learner | asymptotic; adaptive-optimum inference for the CV size and the optimal value | the EP curve reports points with no interval. A declared fixed-size sieve reads supported where `ep-cate` and `ep-crr` measured it. A CV-chosen size and a declared final learner read experimental. `T51` and `T51.optimal` label the EP rule's learned value supported with a declared sieve or learner. The optimal value with a declared final learner keeps its interval, labelled experimental | [F42](#f42-ep-learner-theory) |

Contract section `### F42. EP learner theory`. Its base is van der Laan, Carone and Luedtke,
arXiv:2402.01972v2, read first-hand. The row's sources file is deleted when the row closes, so
F42 and the code reasons cite the arXiv locators directly.

| kept claim | kind | missing argument |
| --- | --- | --- |
| an interval for the EP curve | asymptotic | EPL Section 5 proves rates and the efficiency of the risk, not a limit law for the curve. A pointwise or uniform interval for a sieve-debiased curve needs a limit theorem at a growing $k(n)$ |
| the CV-chosen sieve size | adaptive-optimum inference | EPL Theorems 4 and 5 hold for a deterministic $k(n)$. Section 5.1 states the oracle property of Algorithm 4 without proof ("it can be shown") |
| a declared final learner on the curve | asymptotic | the theorems need empirical risk minimization over a declared convex class (Section 7.1). A greedy learner is outside them, and the package cannot check the class |
| the optimal-rule value from an EP rule with a declared final learner | adaptive-optimum inference | the fold rules must converge to a fixed rule (C3), and no limit is claimed for a final learner's rules. F27 keeps the exceptional law |

Acceptance: a published theorem for the claim, read first-hand; then the exact checks and a
registered study of the configuration it covers. A comparator never moves a claim out of F42.

## 4. PR 4b: the hte3 comparator

### 4.1 Registration route (settled: a comparison artifact)

Two forms are coherent (review C1):

- (a) A registered study `ep-hte3` with its own `StudyRecord`, grid row and evidence page,
  `reference="hte3"`. The harness's primary rows pair interval estimates, and the EP curve has
  none. It needs a `seed=` (the parent's, or a new one) and a `publication_policy`. Under
  `gated` a red row fails `test_red_cell_ledger.py`. Under `reporting` it needs a red-cell owner,
  and no roadmap item can own a comparator red now that P1 is gone (an F row holds theory, not a
  comparator reading).
- (b) **Recommended:** a comparison artifact on the precedent of
  `tests/canonical/econml_dynamic_dml/` and `test_structural_econml_parity.py`, with no
  `StudyRecord`. The parents keep `reference=None`. Their grid cells keep "none claimed"
  (`test_method_evidence.py:3477-3500`), and their sections keep "No canonical implementation is
  compared." (`:3861`), followed by one sentence and a link to the comparison. The fast tier
  gates the Dockerfile and runner hashes, and recomputes every reading from the committed rows.

Reason for (b): the comparison pairs ISE readings of property cells, not interval rows. It must
never block, and (b) carries no gate that a red could trip. It adds no machinery beyond a
precedent the repo already tests. The rule in `method-benchmarking.md` that "a second comparator
needs a second registered study" concerns a study's paired primary rows, and these parents have
none to pair.

**A red reading.** It is published red in `comparison.csv` and on the comparison page, and no
test asserts a pass. The row thread diagnoses it with the curve distance, the pilot emulation
(4.4) and the basis index. If the diagnosis finds a `cleverly` defect, a fix row owns it (the
only owner the roadmap allows), and that fix reruns the parent study's affected cells. If the
difference is the two methods or the two bases, the page records the explanation, and no owner
is needed. A comparison artifact is not a registered study's red cell.

### 4.2 What hte3 offers (read at `eac64673`)

The pending runners `tests/canonical/ep_cate/hte3_ep_runner.R` and `ep_crr/hte3_crr_runner.R`
were written without R. They are replaced. API facts the runner and the brief must follow:

- **Supplied nuisances.** `make_hte3_Task_tx(data, modifiers, confounders, treatment, outcome,
  ..., pi.hat = NULL, mu.hat = NULL, ..., cross_fit_and_cv = TRUE, folds = 10, ...,
  for_prediction = FALSE)` (`R/hte3_Task_tx.R:56-68`). `cross_fit_and_cv` and `folds` are task
  arguments, not learner arguments. Supplied `pi.hat` and `mu.hat` become `LF_known` factors
  (`:173-190`), and `m.hat` is derived from them (`:204-213`). `folds` must be a single integer
  (`:76-77`). With supplied nuisances and a fixed sieve size, the EP step pools all rows and reads
  no folds.
- **Column order.** Column $j$ is level `sort(unique(A))[j]` (`:21`, `:25`). For $A \in \{0, 1\}$
  that is $(\pi(0), \pi(1))$ and $(\mu(0), \mu(1))$. The runner passes `treatment_level = 1,
  control_level = 0`, and the R smoke asserts that `task$get_nuisance_estimates("mu")` and
  `("pi")` (`R/hte3_Task.R:57`) equal the inputs.
- **CATE debiasing** (`R/Lrnr_cate_EP.R:1-47`): glmnet ridge at lambda `1e-8`, no intercept, of
  $Y$ on $(2A - 1)\varphi(W)$, offset $\mu_n(A, W)$, weights $1/\pi_n(A \mid W)$. That is EPL's
  linear Method 2. `cleverly` uses its logistic fluctuation within `q_bounds`. The pseudo-outcome
  is $\mu_1^* - \mu_0^*$ at the training rows.
- **CRR debiasing** (`R/Lrnr_crr_EP.R`): per-arm logistic on the sieve, weights $1/\pi$, with
  $\mu$ bounded by `bound_probability`. `Lrnr_hte` applies `transform_function = bounded_qlogis`
  to the base learner's predictions (`:40-44`) and passes `pseudo_weights` $= \mu_1^* + \mu_0^*$.
  That matches `cleverly`'s `logistic_newton(design, share, w * total)` (`ep.py:606-608`).
- **Base learner.** `Lrnr_cate_EP$new(base_learner, ...)` and `Lrnr_crr_EP$new(base_learner, ...)`
  require it: it is the final stage on the pseudo-outcome. Both pending runners omit it. The
  runner defines `Lrnr_sieve_ls`, a runner-local subclass (precedent: the `tmle3` l2 updater
  subclass), so hte3 is not patched. For the CATE it fits least squares of the pseudo-outcome on
  hte3's sieve and predicts on the outcome scale. For the CRR it fits quasibinomial with the
  pseudo-weights and predicts **on the probability scale**, because `bounded_qlogis` is then
  applied once. This is EPL Algorithm 3 with the sieve final stage, `cleverly`'s default
  (`ep.py:597-609`).
- **Sieve.** `make_sieve_basis` calls `Sieve::sieve_preprocess(X, basisN + 1, interaction_order,
  type = "cosine")$Phi` (`R/utils.R:827-838`), which normalizes by the training sample's range.
  `Lrnr_sieve_ls` keeps the preprocess object and applies the training normalization to the 20,000
  prediction points. Prediction builds a `for_prediction = TRUE` task with placeholder `A` and `Y`
  columns.
- **Basis set.** The runner passes `sieve_interaction_order = 1` and `sieve_num_basis = k * d`,
  giving $kd + 1$ columns. The smoke writes Sieve's index matrix per cell. The design test
  requires the columns to be the constant plus the first $k$ cosines of each modifier, as a set.
  At d = 20 an uneven ordering would give a different basis with the same count. If the set
  differs, the runner builds the index list explicitly, and the plan records it.

### 4.3 Design

**Question.** On the same draws and the same nuisances, is `cleverly`'s EP curve as accurate as
the authors' implementation? Comparison kind: `different estimator` (Method 1 against Method 2 on
the difference scale, and two cosine parameterizations). Paired statistic per replicate:
$D = \log \mathrm{ISE}(\text{cleverly EP}) - \log \mathrm{ISE}(\text{hte3 EP})$, each ISE on the
parent study's 20,000 fixed ISE points.

**Law and draws.** The parent laws, unchanged. The declared run uses the parent groups' own draws
(`draw_replicate(parent.STUDY, ...)`, leading replicate indices) and ISE points
(`stream_seed(parent.STUDY, "ise_points", law)`). It declares no new root seed. Seeds checked:
`ep-cate` 20261121 and 20261122, `ep-crr` 20261123 and 20261124. Both are registered and unique
among the `SEED`s under `tests/studies/` (20261125 and 20261126 are `ep-assessment`'s). The cloud
pilot (4.4) uses a new label, `stream_seed(parent.STUDY, "hte3_pilot", law)`, so its draws are
disjoint from the declared ones. The design test asserts that the label is used nowhere else.
hte3's fit is deterministic given the nuisances (glmnet at a fixed lambda, no CV). The runner
calls `set.seed(0)` anyway.

**Python phase.** For each cell the driver refits `cleverly`'s EP at `random_state = replicate`
(`ep_cate.fit_ep`, as `fit_replicate` does). It exports $W, A, Y, k$, $\mu_n(0, W), \mu_n(1, W)$
(the arm regressions `_pseudo_outcomes` returns) and $\pi_n$ after `g_bounds`. In the same
process it computes `cleverly`'s ISE, the oracle ISE and the T-learner ISE, so the pairing does
not depend on the committed rows. It reports each replicate's drift from the committed
`oracle_comparison` value as a diagnostic: library versions float.

**R phase.** The task gets `mu.hat`, `pi.hat` and `cross_fit_and_cv = FALSE`. The learner is
`Lrnr_cate_EP(base_learner = Lrnr_sieve_ls, sieve_num_basis = k * d, sieve_interaction_order = 1,
targeting_style = "dr", screen_basis_with_lasso = FALSE)` or `Lrnr_crr_EP` with the same sieve
arguments. The runner writes $\hat\theta$ at the ISE points. Python reduces it to one row per
replicate. The prediction files are not committed, and the manifest records a SHA-256 of each
cell's concatenated predictions (M6).

**Cells** (all at n = 4,000; R from 4.4; each parent group holds 300 replicates):

| cell | parent group, learner | committed SD of the EP oracle comparison | R (planning, worst case) | role |
| --- | --- | ---: | ---: | --- |
| E1 | `ep-cate` `d3_simple_moderate_4k`, ensemble | 0.102 | 100 | gated reading |
| E2 | `d3_simple_limited_4k`, ensemble | 0.127 | 100 | gated |
| E3 | `d3_complex_moderate_4k`, ensemble | 0.100 | 100 | gated |
| E4 | `d3_complex_limited_4k`, ensemble | 0.114 | 100 | gated |
| E5 | `d20_simple_4k`, ensemble | 0.081 | 100 | gated |
| E6 | `d20_complex_4k`, ensemble | 0.087 | 100 | gated |
| E7 | `d3_complex_moderate_noise2_4k`, misspecified | 0.365 | 300 | gated and witness |
| E8 | `d3_complex_limited_noise2_4k`, misspecified | 0.367 | 300 | gated and witness |
| C1 | `ep-crr` `d3_simple_moderate_4k`, ensemble | 0.083 | 100 | gated |
| C2 | `d3_simple_limited_4k`, ensemble | 0.139 | 100 | gated |
| C3 | `d3_complex_moderate_4k`, ensemble | 0.087 | 100 | gated |
| C4 | `d3_complex_limited_4k`, ensemble | 0.131 | 300 (the fits C5 and C6 need) | gated |
| C5 | `d3_complex_limited_4k`, intercept learner | 0.130 | 300 | gated and witness |
| C6 | `d3_complex_limited_4k`, offset learner | 0.343 | 300 | gated and witness of the $1/\pi$ weight |
| M2 | C6 inputs with `pi.hat` set to 0.5 for both arms | committed unit-weight mutation 1.72 (SD 0.34) | 20 | mutation control, must fail |
| M1 | E8 inputs with `pi.hat` set to 0.5 | none committed | 20 if the pilot sizes it, else reported | mutation control or reported (C4) |

**Readings** (one-sided 99% Student bounds, as in the parents; margins fixed now):

| reading | rule | role |
| --- | --- | --- |
| non-inferiority | upper bound of mean $D$ below $\log 1.25$ | the comparator verdict, per gated cell |
| similarity | two-sided 98% interval of mean $D$ inside $\pm\log 1.25$ | reported |
| reference validity | hte3's own oracle comparison at the parent's margin: $\log 1.5$ for the ensemble cells and C5, C6; $\log 3$ for E7, E8 | reported as `reference_valid` |
| targeting witness | E7, E8, C5, C6: lower bound of mean $\log \mathrm{ISE}(T) - \log \mathrm{ISE}(\text{hte3})$ above $\log 1.5$, with T the plug-in on the same nuisances and the `cleverly` sieve | shows that hte3 debiased rather than returned its plug-in |
| mutation | M2 (and M1 if gated): lower bound of hte3's oracle comparison above the rescue margin ($\log 1.5$ for M2, $\log 3$ for M1) | must fail. A mutation that passes voids the witness |
| curve distance | per replicate $\int(\hat\theta_{cl} - \hat\theta_{hte3})^2\,dP_V / \mathrm{ISE}(\text{oracle})$; declared diagnostic threshold: cell mean above 1 while both ISE readings pass | reported. Its signature (two curves far apart, each near the oracle) points at a runner defect that the ISE readings cannot see, and it opens a diagnosis (C6) |

The margin is $\log 1.25$, not the parents' $\log 1.5$: with identical nuisances only the
debiasing step and the basis differ. Both implementations should sit near the oracle (committed
`ep` cells at 4k read mean log ratio 0.02 to 0.06 on `ep-cate`, -0.08 to -0.03 on `ep-crr`). The
design review may widen the margin only with a stated reason, never after a reading.

### 4.4 Sizing, and the numpy pilot in the cloud

**Planning worst case** (review C2). $D$ is a difference of two oracle comparisons, so with each
implementation's SD at most $s$ (the cell's committed SD) the worst case is correlation $-1$:
$\mathrm{SD}(D) \le 2s$. The pass probability at a true mean $D_0$ is
$\Phi\big((\log 1.25 - D_0 - t_{0.99, R-1}\,2s/\sqrt R)\,/\,(2s/\sqrt R)\big)$:

| cells | R | pass at $D_0 = 0$ | pass at $D_0 = \log 1.1$ |
| --- | ---: | --- | --- |
| E1 to E6, C1 to C5 (s 0.08 to 0.14) | 100 | 1.000 each | 0.987 to 1.000 (product 0.972) |
| E7, E8 (s 0.365, 0.367) | 150 | 0.918, 0.915 | 0.42 |
| E7, E8 | 300 | 0.998 each | 0.75 |
| C6 (s 0.343) | 150 | 0.949 | 0.47 |
| C6 | 300 | 1.000 | 0.81 |

Family over the 14 gated cells at the planning R (100, and 300 for E7, E8, C6; C4 and C5 at 300
change nothing): **0.996 at $D_0 = 0$; 0.45 at $D_0 = \log 1.1$.** Rev 1's 0.92 rested on
correlation 0 and the wrong SD. At $D_0 = \log 1.1$ no R up to the parents' 300 makes the
worst-case rescue cells pass reliably. The rescue cells are exactly where linear and logistic
debiasing differ most, because the correction is large. So $D_0 = 0$ cannot be assumed there, and
the R of those cells comes from a measured paired SD, not from the worst case.

**Cloud pilot (numpy, no R; review C3).** hte3's two debiasing steps are a few lines on the
exported nuisances. The CATE step is weighted least squares of $Y$ on $(2A-1)\varphi$ with offset
$\mu_n(A, W)$, weights $1/\pi_n$ and ridge $10^{-8}$, followed by the sieve least-squares final
stage. The CRR step is per-arm weighted logistic regression, followed by the quasibinomial final
stage. Both use a sample-min/max-normalized cosine basis of the 4.2 column set. Module
`tests/studies/ep_hte3_pilot.py` emulates them and writes `tests/studies/ep_hte3_pilot.csv`.

- Draws: 30 replicates per cell on the `hte3_pilot` stream. Mutation M1 runs on E8's 30.
- Output per cell: the mean and SD of $D$, the correlation of the two oracle comparisons, and M1's
  mean and SD.
- Cost: d = 3 `ep-cate` 4 x 30 x about 58 s, d = 20 2 x 30 x 168 s, rescue 2 x 30 x 19 s; `ep-crr`
  3 x 30 x 45 s and 30 x 58 s. That is about 24,000 s, **6.7 CPU-h on a cloud runner** (Python
  only).
- The emulation stays in the repo. At the R smoke, the R output and the emulation must agree to
  $10^{-6}$ per point on the smoke replicates. This is an independent check of the runner, and the
  design test reads it.

**Sizing rule** (in `design_numbers()`, pinned by the design test, declared before the run):

1. Per cell, take the planning mean $\bar D_p = \max(\text{pilot mean}, \log 1.1)$ and the planning
   SD as the pilot SD times the upper 95% chi-square factor for 29 degrees of freedom (1.30).
2. Take the smallest R in {100, 150, 200, 250, 300} with a per-cell pass probability of at least
   0.90 and a family product of at least 0.90.
3. A cell that no R up to 300 sizes is declared **reported** before the run, with the pilot
   numbers in the declaration. This is not a margin move and not a dropped cell: its reading is
   still computed and published.
4. M1 is gated at 20 replicates if the pilot gives it a failure probability below $10^{-3}$ at
   that R (as M2 has from its committed reading, below $10^{-6}$). Otherwise M1 is reported, and
   the witness rests on M2 and the targeting witness (review C4).
5. Without a pilot (the fallback if the cloud runner is unavailable), the planning R of the cells
   table applies, and E7, E8 and C6 are declared reported.

With identical nuisances the realized correlation should be near $+1$ and the paired SD far below
$2s$, so most cells are expected to size at 100.

### 4.5 Cost

Pilot seconds per replicate (`ep_cate_pilot.csv`, `ep_crr_pilot.csv`). The export refits the
needed learner only, so these are upper bounds:

| part | where | CPU-h |
| --- | --- | ---: |
| numpy pilot (4.4) | cloud runner | 6.7 |
| export, `ep-cate` d = 3 (4 x 100 x 47 to 71 s) | local | 6.4 |
| export, `ep-cate` d = 20 (2 x 100 x 168 s) | local | 9.3 |
| export, `ep-cate` rescue (2 x 300 x 19 s) | local | 3.2 |
| export, `ep-crr` (3 x 100 x 45 s; 300 x 58 s for C4 to C6) | local | 8.6 |
| R: about 3,100 EP fits plus 40 mutations at 1 to 3 s, 20,000-point predictions | local | 2.0 |
| R smoke: 2 replicates per cell, both phases | local | 0.6 |
| **local total** | | **about 30** (ceiling 45, re-costed at the smoke; lower if the pilot sizes the rescue cells below 300) |

**Where it runs.** The pilot runs on a cloud runner. The declared run goes to the local Study queue
as an R comparator item that reads "pending (not blocking)". It runs only on idle capacity, after
the fix-row studies and every Python phase that gates a merge (`guide/studies.md`, "The local
Study queue"). R package downloads are blocked in the cloud. The image is
`cleverly-hte3:eac64673`, containers run with `--rm`, and
`python -m tests.canonical.docker_hygiene` runs after the job.

### 4.6 Files (4b)

| file | content |
| --- | --- |
| `tests/canonical/hte3_ep/Dockerfile` | `rocker/r-ver:4.5.2` at the digest of `tests/canonical/tmle3/Dockerfile`, the same `SL3_COMMIT` and `TMLE3_COMMIT`, `HTE3_COMMIT=eac64673f6fdf75f130275646657f08d1cb198e9`, hte3's CRAN dependencies (`Sieve`, `glmnet`, `data.table`, `uuid`, `R6`) from a dated Posit snapshot, and a `stopifnot` on each version |
| `tests/canonical/hte3_ep/hte3_ep_runner.R` | one runner for both scales (4.2): reads an inputs archive and the points; asserts the nuisance round trip; writes $\hat\theta$, `sessionInfo()` and the sieve index matrix; every `stop()` inside `study_stage`. The two pending runners are deleted |
| `tests/studies/ep_hte3.py` | the declaration: cells, the sizing rule, margins, readings, `design_numbers()`, the export hook, the reducer and the verdict functions. Its docstring holds the red-reading route of 4.1 |
| `tests/studies/ep_hte3_pilot.py`, `ep_hte3_pilot.csv` | the numpy emulation and its committed pilot |
| `tests/canonical/hte3_ep/regenerate.py` | the driver, with the shared run guard (clean tree, HEAD equal to a pushed upstream), `--output`, `--jobs`, `--smoke N`, and checkpoints per cell and chunk |
| `tests/canonical/hte3_ep/` artifacts | `replicates.csv.gz` (per cell and replicate: `log_ise_cleverly`, `log_ise_hte3`, `log_ise_oracle`, `log_ise_t`, curve distance, drift), `comparison.csv` (readings), `manifest.json` (Dockerfile, runner and module hashes; the three commits; image digest; R and package versions; the prediction digests) |
| `tests/studies/ep_cate.py`, `ep_crr.py` | `COMPARATOR` is deleted and points to `ep_hte3`. These are recorded modules, so the result-neutral edit is declared in `tests/canonical/provenance-revisions.md` |
| `tests/unit/test_ep_hte3_design.py` | R from the sizing rule and the committed pilot; the cells are leading prefixes of committed groups; no root seed of its own; the `hte3_pilot` label is unique; one replicate re-drawn and compared bit for bit with the parent draw; the exported `mu.hat` and `pi.hat` of one tiny replicate equal the fit's nuisances; the emulation agrees with the committed R smoke rows to $10^{-6}$ |
| `tests/unit/test_ep_hte3_comparator.py` | before the run: the pending state (no artifacts; the comparison page says "comparator runs pending"). After: the Dockerfile and runner hashes equal the manifest (gated, as `test_structural_econml_parity.py:129-137`); every reading recomputed from `replicates.csv.gz`; M2 (and a gated M1) reads failed; a copy with `log_ise_hte3` replaced by `log_ise_t` fails the witness. No test asserts that a non-inferiority reading passes |
| docs | a new page `docs/technical-reference/method-evidence/ep-hte3-comparison.md` (not a grid row) with the readings; `ep-cate.md` and `ep-crr.md` keep "No canonical implementation is compared." and add one sentence linking it; the `conditional-effects.md` evidence paragraphs near `:1061`; an "EP learner" candidate table in `method-benchmarking.md` "Choose the comparator before you write the runner" (hte3 used; EconML `DRLearner` and grf causal forests rejected as different estimators that estimate the CATE without the EP debiasing) |

### 4.7 Order of work (4b)

1. Cloud: write 4.6's code with the comparison pending. Run the numpy pilot (6.7 CPU-h, runner
   brief `rows/P1/runner-brief-hte3-pilot.md`) and commit its CSV. Run `design_numbers()`. Then a
   design review (`guide/studies.md` step 2) of 4.3 and 4.4 with the pilot in hand.
2. Local (brief `rows/P1/runner-brief-hte3.md`): build the image and run `--smoke 2`. Report the
   API checks of 4.2 (the nuisance round trip, the sieve index matrix per cell, seconds per fit),
   the R-against-emulation agreement, and M1 and M2 on their two replicates.
3. Cloud: fix the runner from the smoke; declaration commit; queue item 62 ("pending (not
   blocking)", budget 45).
4. Local queue: the declared run; commit its artifacts to the branch.
5. Cloud: read, diagnose any red (4.1), write the comparison page, PR 4b, merge.

## 5. Order of work (4a)

1. Implementation of 2.1 to 2.4. Write the guard test first and show it failing on main. Then the
   prose ledger, `nox -s docs` and the fast suite.
2. Implementation review, PR 4a, merge.
3. Plans PR: TRACKER row 61 status "PR 4a merged; PR 4b (hte3 comparator) pending (not
   blocking)"; remove queue item 61 (`learned-rule-ep-declared`, registered in #750); one progress
   line.

4b's step 1 can run in parallel with 4a. The two PRs share `conditional-effects.md` (4b edits only
the evidence paragraphs) and `tests/prose-report.md`. Whichever merges second rebases and
refreshes the ledger with `python -m tests.prose --update` (M5).

## 6. Closing the row

After 4b merges, run `python tools/plans.py close-row P1 --prs "#701, #738, #750, #757, #<4a>,
#<4b>" --dry-run`, then the real run. It moves row 61, its queue items and its log lines to the
archive, and deletes `rows/P1/`. It stops if a live file still names a P1 file, so grep
`TRACKER.md` and the other rows' folders for `rows/P1/` first. `archive/tracker-history.md` already
names them; that is history.

If the comparison stalls for weeks on queue capacity, the row can close after 4b's declaration
commit: the design lives in `tests/studies/ep_hte3.py`, and queue item 62 owns the run. Reading and
registration would then need an owner thread, so this plan does not recommend it.

## 7. Open questions, with answers

1. **Where do the non-theory P1 refusals go?** Settled (coordinator, after review): to the
   sibling rows (X62 (h), X51 (f), X82, X63 (e)). The three records that state a missing
   derivation and the DR-TMLE estimated-mechanism interval go to F5, and the EP theory to F42
   (2.2). No new ID is needed.
2. **Keep the P1 row open until 4b?** Yes (X91 row 40), with the status "pending (not blocking)".
3. **Drop `ep-assessment` from the comparator?** Yes.
4. **Matched nuisances?** Yes, through hte3's `LF_known` path (4.2).
5. **Final stage in hte3:** the runner-local `Lrnr_sieve_ls` (EPL Algorithm 3), probability-scale
   predictions for the CRR, training normalization reused.
6. **Margin $\log 1.25$:** fixed now. R comes from the sizing rule of 4.4.
7. **R7-ct for a vector with a dose component:** one record for both.
8. **R8:** nothing to recode; the corrected sentence of 2.4.
9. **Projection curve sensitivity rows:** redirect only where the producing fit's row runs;
   otherwise carry its record (2.1).
10. **Registration route:** the comparison artifact (4.1 (b)). A study record would need a
    red-cell owner that no roadmap item can be.

Nothing in this revision needs Eric. If he prefers a registered study (4.1 (a)), only 4.1 and
4.6 change, and he must name the owner of a comparator red.

## Revision 2

| finding | change | where |
| --- | --- | --- |
| B1 `else` branch catches `riesz_tmle`, and `drtmle`/`collaborative_tmle` at `model=None` | explicit cases; `drtmle` and `collaborative_tmle` carry `tmle_refusal`; `gcomp`, `ipw`, `parametric_gformula` and `atmle` keep their incoming records; `adaptive_iptw`, `sdr`, `ipsi` and `riesz_tmle` are redirected (R1's catalog has no `ConditionalContrast`); test at a fixed basis, at `model=None` and with a CV sieve | 2.1, 2.5 |
| B2 redirections to calls that refuse | per-operation resolution: redirect where the target fit's row runs, else carry its record (EP prefixed); EP truncation text reworded; same-target condition in `conditional-effects.md`; witness for both outcomes, with two mutations | 2.1, 2.4, 2.5 |
| B3 three "no derivation" records | R-dr-ratio and R-dr-bivariate (asymptotic) and R-ct-strategy (regularity) go to F5; `CTMLE_CURVE_TOOLS_REFUSAL` goes to X62 (h) | 2.2, 2.4, 7.1 |
| B4 F42 row misstates the optimal-value fit | "keeps its interval, labelled experimental"; 2.2 names `ep_rule_condition` as a support condition | 3, 2.2 |
| S1 X82 row for R-ovb-ratio | "a log-ratio projection coefficient" added to "Remaining linear functionals" | 2.4 |
| S2 backstop already exists | reworded as the existing check, moved together with F5 | 2.5 |
| S3 guard patterns | generic ID-must-resolve patterns; P1 docs allow-list; `src/` backticked and "outside P1" forms; self-test both ways | 2.5 |
| S4 comment policy and stale sites | policy stated (provenance stays); `study.py:4630-4631` and the "Returns" docstrings added; `_simulated_confounding_request.py:254` kept as a provenance citation (it claims no ownership); `_support_rows.py:874` untouched | 2.3 |
| S5 R8 sentence false | replaced with the reviewer's direct-fit sentence | 2.4 |
| S6 missed tests | `test_learned_rule_ep.py:607`; grep `"P1" in`; the prose-only file noted | 2.5 |
| S7 delivered row incomplete | adds the score-check compositions, the pooled outcome regression and the Rademacher band; links the last pre-4a main | 2.4 |
| C1 registration route | settled: comparison artifact; parents keep "none claimed"; red route via a fix row or a recorded explanation | 4.1, 4.6 |
| C2 sizing | worst case $2s$; per-cell committed SDs; family pass probability stated (0.996 at 0; 0.45 at $\log 1.1$); rescue R from a measured paired SD | 4.3, 4.4 |
| C3 numpy pilot | added: 30 replicates per cell on a disjoint stream, 6.7 CPU-h on the cloud, and the emulation as the runner's independent check | 4.4, 4.6, 4.7 |
| C4 M1 unsized | gated only if the pilot sizes it, else reported | 4.3, 4.4 |
| C5 hte3 API | task arguments, `LF_known`, column order and its round-trip check, probability-scale CRR predictions, pseudo-weights, training normalization, `for_prediction` task, basis set from the index matrix; C4's R stated (300) | 4.2, 4.3 |
| C6 readings | red published red, no pass asserted; curve-distance threshold declared | 4.3, 4.6 |
| M1 line drift | work from names | header |
| M2 `conditional-effects.md:664` | rewritten with the per-operation outcome | 2.4 |
| M3 "Other losses and contrasts" | dropped, with the reason | 1 |
| M4 why R7-ct opens no F row | one paragraph | 1 |
| M5 ledger conflict | rebase and refresh rule | 5 |
| M6 prediction digests | in the manifest | 4.3, 4.6 |
| M7 `ep-assessment` docs | no change needed | 1 |
