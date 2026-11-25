# X124 plan, rev 2

Rev 2 answers `plan-review.md` (F1 to F18): A1 also lists `tmle` as unavailable where the data
refuse every separable fit; A2 keeps two statements; B2's witness pins roadmap ids; B4 covers five
keywords and fixes the owner page; B6 is respecified from the review's probes; C1 keeps the record.

Messages, docstrings and records that misstate the code. Base: cleverly-tmle main `d30703e`
(0.2.8). Every item below was re-checked on that commit; the probe commands are in section 4.
No estimate, interval or label moves. No study runs.

## 0. Sources read

| source | locator | what it gives |
| --- | --- | --- |
| Stensrud, Young, Didelez, Robins and Hernán (2022), JASA 117(537) | read first-hand by X91 from arXiv:1901.09472v3 (`X91-sources.md:17, 32`): Sec 5.1 conditions, (5) estimand, (8) g-formula | identification needs exchangeability, consistency, positivity (6) and (7), and the dismissible components Δ1 and Δ2 of Sec 5.1, with the treatment split into A_Y and A_D; A2 copies these as `longitudinal-tmle.md:403-405` states them |
| arXiv:2405.07186v2 (adaptive TMLE) | not read in this row | not cited: B4's reasons state code facts only |

No new method, so no new theory is claimed.

## 1. Scope

Three cleverly-tmle PRs, merged in order. PR A goes first because X120 (c) re-executes the
separable notebook on its output.

| PR | items | kind |
| --- | --- | --- |
| A | A1 separable method table, A2 separable conditions table | code and tests |
| B | B1 bootstrap docstrings, B2 `TMLE(cluster_variance=)` docstring, B3 `LearnedRuleValue` docstring, B4 typed refusals on `TrialWithExternalData`, B5 `planned_refits` message, B6 truncation curve of a density-ratio fit, B7 the README-quickstart test, B8 rename `CTMLE(ctmle_estimand=)` | code, docstrings and tests |
| C | C1 adaptive-IPTW gate record (a module comment only), C2 count-pinning tests for the simulated-confounding fit-wide rules and the refuter operations | comment, owner-page text and tests |

Out of scope: reader pages that repeat a corrected docstring (X116 part 1 owns the bootstrap
sentences in `sequential-baselines.md:124`, `parametric-gformula.md:214`,
`longitudinal-tmle.md:2811` and `:3177`; X117 (b) owns the "comparator pending" prose; X113 (c)
owns the trial page). The PR descriptions name each so those rows pick them up. The one exception
is C2, whose test needs the owner tables it pins to be right (section 7).

## 2. Theory

None new. A2 adds identification statements the estimator already rests on
(`longitudinal-tmle.md:400-405`). B6 refuses a sweep that reads nothing. No remainder changes.

## 3. Code

### PR A

**A1. A separable plan's method table.** `IdentifiedEffect.available_methods`
(`src/cleverly/study.py:5945`) builds `sdr`, `ipsi`, `gcomp`, `ipw` and `parametric_gformula`
from `_sequential_methods` (`:6315`), `_baseline_methods` (`:6365`) and `_gformula_method`
(`:6388`), none of which reads `Separable`. Each fit refuses before any learner in
`_refuse_separable` (`src/cleverly/longitudinal/estimator.py:5687-5770`, first branch
`:5708-5714`, code `api_redirection`, roadmap X91).

- Lift the first branch into `SEPARABLE_ENGINE_REFUSAL: Refusal` in
  `src/cleverly/longitudinal/separable.py` (engine alternative, raised by the estimator), and a
  study-route twin `SEPARABLE_METHOD_REFUSAL` whose alternative names the method spec:
  "Use method=TMLEMethod(models=ModelSpec(survival_model='hazard'),
  targeting=Targeting(algorithm='one_step'))." (F1 (c), F13).
- Lift the data-determined branches (`data.eliminated` `:5730`, covariates after baseline
  `:5738`, `is_multinode(data)` `:5747`) into a function
  `separable_data_refusal(data: LongitudinalData) -> Refusal | None` in the same module, called
  by `_refuse_separable` in the same order, so the fit raises the same records.
- Add `declares_separable(regimens) -> bool` to `src/cleverly/longitudinal/regimen.py` beside
  `declares_tilt` and `declares_mtp`.
- In `available_methods`, when the functional is longitudinal and `declares_separable`: the five
  methods read unavailable with `SEPARABLE_METHOD_REFUSAL`; `tmle` reads unavailable with
  `separable_data_refusal(study.data)` when that is not `None`, and available otherwise. A
  default `TMLEMethod()` still refuses at fit (it runs `iterated_mean`), which the per-name
  contract allows (`methods.py:298-300`); the table's `tmle` line is right for the hazard,
  one-step spec. `drtmle` and `collaborative_tmle` already read unavailable with their fits'
  records (`drift.py:1230`, `collaborative.py:159`; the review's probe confirmed).
- Tests in `tests/unit/test_separable_effects_law.py`: the notebook-shaped plan lists only `tmle`
  as fitting and each of the five with `SEPARABLE_METHOD_REFUSAL`; default `TMLEMethod()` refuses
  with the X91 redirection and the hazard, one-step spec fits; one plan per data branch
  (eliminated cause, covariates after baseline, several nodes) makes `tmle` unavailable with the
  code the fit raises (F16); mutation control: without the override the table test fails.
  Module-level import from `study.py` checked for cycles.

**A2. The conditions a separable plan rests on.** Add `_LONGITUDINAL_SEPARABLE_IDENTIFICATION`
in `src/cleverly/study.py` after `_LONGITUDINAL_POLICY_IDENTIFICATION` (`:4595`): the four
statements of `_LONGITUDINAL_IDENTIFICATION` (`:4575`) plus two, from `longitudinal-tmle.md:393-405`
(F3):

1. "separable components: the treatment splits into a component that acts on the event of
   interest and a component that acts on the competing event, and each could be set to its own
   level"
2. "dismissible components (Delta 1 and Delta 2): the component for the competing event changes
   the event of interest only through the competing event, and the component for the event of
   interest changes the competing event only through the event of interest"

with reference "Stensrud, Young, Didelez, Robins & Hernán (2022)". Select it in the regimen branch
(`:5131-5139`) when `declares_separable(regimens)`, first. Add two plain entries to the condition
vocabulary (`src/cleverly/_summary/vocabulary.py`, beside `:2672-2700`), checkable "no"; the plain
sentence of the second says it fails, for example, when an unrecorded cause affects both events.
Add a separable question to `QUESTIONS` and `PINS` in `tests/unit/test_setup_summaries.py`
(`:410-423` requires every entry to be reached) (F8). The overlap row is unchanged: the compared
static arms already put mass on both levels the split uses.

### PR B

**B1. Bootstrap docstrings.** `IPSI` (`estimator.py:9949-9951`), `SequentialGComputation`
(`:10455-10457`), `SequentialIPW` (`:10680-10682`), and the method objects `SDRMethod` and `IPSIMethod`
(`methods.py:2301-2302`, `:2718-2719`; check each against its estimator, F9) say the bootstrap reports "a bootstrap sd and no percentile inference". Probe: an
`IPSI` fit and a GLM-nuisance baseline fit publish `bootstrap_ci_lower/upper`, a percentile or
BCa interval (`bootstrap_interval="bca"` runs on the baselines) and a sup-t band, each
`experimental`. A baseline fit with another learner takes `adaptive_baseline_plugin` and prints
`bootstrap SD (diagnostic)` and `percentile range (diagnostic)`. New text, each estimator: "The
bootstrap publishes a percentile (or, with `bootstrap_interval="bca"`, BCa) interval and a sup-t
band when the fit publishes inference, under the `experimental` label: no registered row lists a
bootstrap kind for this estimator. When the fit withholds its interval it reports the bootstrap
sd and percentile range as diagnostics." `IPSI` keeps the first sentence (it always publishes inference, and BCa runs on it too). `ParametricGFormula` documents `n_bootstrap` by reference to
`_Baseline`; check its rendered parameter text says the same. Add `bootstrap_interval` to the
parameter lists of `IPSI`, `SequentialGComputation`, `SequentialIPW` and `ParametricGFormula`,
which all accept it and none documents it (F9).

Test: `tests/unit/test_baseline_bootstrap_docstrings.py` (new, small): for `IPSI` and a GLM
`SequentialGComputation` fit with `n_bootstrap=5`, assert the frame has `bootstrap_ci_lower` and
`bootstrap_support == "experimental"`, and assert the docstrings do not contain "no percentile".
This ties text to behaviour without pinning prose.

**B2. `TMLE(cluster_variance=)`.** `tmle.py:1251-1262` says the jackknife "is experimental until
its validation study is registered", while `jackknife_family_refusal`
(`inference/cluster_jackknife.py:148`) refuses both `tmle_in_sample` (F28) and `tmle_stacked`
(X54) on every fit (`JACKKNIFE_FAMILY_REFUSALS`, `:125-145`). `inference.md:687-692` is right.
New text: "`TMLE` refuses `"jackknife"` today before any learner: the in-sample family failed its
floor study (roadmap F28) and the stacked family waits for its floor's redeclaration (roadmap
X54). `LTMLE` offers it." Keep the requirements sentence. Test (in
`tests/unit/test_cluster_jackknife.py`, F4): extract the `cluster_variance` paragraph of
`TMLE.__doc__` (numpydoc `docscrape`), assert it holds no "experimental until" and that the roadmap
ids it names equal `{roadmap for _, roadmap in JACKKNIFE_FAMILY_REFUSALS.values()}`; mutation
control: with the map monkeypatched to drop `tmle_stacked` the check fails. The X54 redeclaration
then fails this test until it rewrites the paragraph. Note it in the PR so the X54 thread sees it.

**B3. `LearnedRuleValue`.** `study.py:2591-2595` says the stacked report "reads experimental until
its study registers". Rows `T42.rows`, `T42.weighted`, `T42.clustered` and
`T42.clustered_equal_sizes` (`_support_rows.py:1116-1128`, study `learned-rule-stacked`) register
it. New text: the stacked report is registered by the `learned-rule-stacked` study within the
scope its rows state (rows, a known weight, clusters; no strata, fold targeting, rule-learner loss
or repeats). Check the scope words against `stacked_limits` (`_support_rows.py:1041-1062`). No new test:
`tests/unit/test_learned_rule_stacked.py:453-465` already pins `supported` from `T42.rows` with a
fold-targeting mutation (F11).

**B4. Typed refusals on `TrialWithExternalData`.** Today `weights=`, `cluster=`, `strata=`,
`intermediate=` and `treatment_missingness=` give Python's `TypeError` (frozen dataclass,
`study.py:960-966`), which `tests/unit/test_atmle_refusals.py:106-112` pins and
`scope-and-refusals.md:315` reports as "not a field of the design". Add the five fields with the
`PointTreatment` names and defaults, each `field(default=..., kw_only=True)` (F5), and refuse a
non-default value in `__post_init__` with `CapabilityError.from_refusal`, before any data is read.
Each record: code `implementation_gap`, roadmap F40, alternative "Fit the trial rows alone with
PointTreatment(<keyword>=...)." Reasons state what the code does, no unread locator:

- weights: "Adaptive TMLE for a trial with external data fits its working-model selection and
  the projection its interval covers without weights; no weighted form is derived here."
- cluster: "Adaptive TMLE for a trial with external data treats the pooled rows as independent:
  its cross-validated working-model selection does not split by cluster, and its influence curve
  is not summed within clusters; no clustered form is derived here."
- strata: "Adaptive TMLE for a trial with external data reports the effect over the population
  that population= names; a stratum effect would need its own working-model projection, which no
  form here derives."
- intermediate: "Adaptive TMLE for a trial with external data identifies the total effect of the
  randomized treatment; a direct effect with an intermediate held fixed has no adaptive form here."
- treatment_missingness: "Adaptive TMLE for a trial with external data reads the treatment of
  every row; a missing-treatment mechanism has no adaptive form here."

Add the five rows to the F40 table in `docs/roadmap.md` (`:2678-2682`; kind "regularity", with the
missing argument the weighted, clustered, stratum, held-intermediate or missing-treatment form of
the decomposition and working models). Rewrite `scope-and-refusals.md:315` to name the class and
code, and `test_atmle_refusals.py:106-112` to assert the typed refusal, its code and roadmap, and
that the default construction passes. Document the fields under `Parameters`. Tell X123 (its part
(f) adds a field to the same class).

**B5. `planned_refits` on a result that cannot refute.** `DiagnosticsFacade.planned_refits`
(`assessment.py:3951-3982`) calls `self._require("refute", kwargs)`, whose message reads
"diagnostic 'refute' is unavailable: ..." (`:2699-2704`). The behaviour is intended (it previews
`refute`), the message misnames the call. Give `_require` a keyword `called_as: str | None` and
prefix "diagnostic 'planned_refits' previews 'refute', which is unavailable: ...". Same
`Refusal` code and alternative. Teach `_candidate_error` (`_importance_assessment.py:267-289`) the
new form, or pass `called_as` through `_require_call`; update the docstring at
`assessment.py:3954` (F10). Test: on a projection-curve result and a trial result,
`planned_refits()` raises `CapabilityError` whose text starts with that prefix and whose
`refusal.reason` equals `refute`'s.

**B6. Truncation curve of a density-ratio fit.** The review's probes (`plan-review.md` F6) on
the study route: vector and scalar continuous shifts are flat with both `ratio="density"` and
`ratio="classifier"`; a discrete shift with `ratio="density"` moves (it reads the bounded
propensity, `interventions/policy.py:4061`); a discrete shift with `ratio="classifier"` is flat
while reporting truncated fractions up to 33.8%; a mixed vector fit with `ratio="density"` whose
policy moves the categorical component moves (`test_point_vector_assessment.py:107-138`), and one
whose policy moves only the continuous component is flat. So the curve sweeps a bound that the
estimate reads only through a discrete component's propensity under the density ratio.

Rule `("density_ratio", _refuse_unbounded_ratio)` in `_TRUNCATION_RULES`
(`sensitivity/positivity.py:1337`), on the treatment axis only: refuse when the fit is a policy fit
and no reported estimand's ratio reads a bounded arm probability, that is the ratio is
`"classifier"`, or every policy moves only continuous components. Code `invalid_declaration`, as
the sibling `_refuse_observation_axis` for "no mechanism in the clever covariate" (F7). Text: "this
fit's policies divide by a density ratio that the g(W) bounds of a truncation curve do not bound,
so every point of the curve would equal the fit." Alternative: "Use diagnostics.support() for the
policy weights; to trim the ratio, fit a one-node LongitudinalTreatment with ratio_trim=, or pass
mechanism=True when an observation mechanism was fitted." Confirm the classifier case on a mixed
set-flag policy before relying on it. A fit with some flat and some moving estimands keeps its
curve; the docstring of `truncation_curve` says a policy estimand moves only through a discrete
component's propensity. The truncated-fraction column of a refused fit is gone with the curve.

Fix the sibling misstatement in `_POINT_RATIO_TRIM` (`methods.py:1039-1046`), "A point-treatment
fit bounds its mechanism with g_bounds=", which is false for a continuous policy fit (F7).

Tests: the four flat cases refuse with the code; discrete density and mixed set-flag density still
sweep and move (nonzero witness); dropping the rule makes the row read available (mutation). Pins
to update: `tests/unit/_capability_sweep_support.py` kinds `shift` (`:2605`), `shift+missing`
(`:2679`, now a `mechanism` deferral), `policy_means` (`:2712`), `vector_policy` (`:2816`), and
`test_point_vector_assessment.py:80-88`. The longitudinal policy curve
(`longitudinal_truncation_refusal`, `estimator.py:11756-11790`) is out of this item; check it with
one probe and add it to the PR description as an owned follow-up only if it is flat.

**B7. The README-quickstart test.** `tests/e2e/test_backends_and_api.py:520-548`
(`test_the_readme_quickstart_runs`) says it runs the README quickstart as written, but drives
`TMLE.fit` on polars. The README's fences run as written in
`tests/unit/test_documentation_runtime.py` (`README.md` prelude at `:294`). Rename it
`test_the_engine_api_runs_on_polars` and say what it pins: the engine API on polars input, with
the README quickstart itself run by the documentation runtime test. Its sibling
`test_the_readme_end_to_end_example_runs` (`:550-575`) has the same misstatement; rename and
re-describe it too (F12).

**B8. One name for the C-TMLE selection estimand.** `CollaborativeTMLEMethod.selection_estimand`
maps to `CTMLE(ctmle_estimand=)` (`methods.py:1750`), the only keyword of that method whose
engine name differs (`selection_folds`, `selection_inner_folds`, `loss`, `penalty` pass through
unchanged, `:1740-1755`). Rename the engine keyword to `selection_estimand`
(`estimators/ctmle.py:1940, 2393, 2430, 2539-2542`, the patience table `:838`, the text at
`:1114` and `:1913`), and update every caller, driven by `git grep -n ctmle_estimand` (F17: 21 sites in `ctmle.py`,
9 unit test files, `tests/e2e/test_ctmle.py`, 7 study modules under `tests/studies/`), `tests/canonical/option_fixtures/parity.py:536`,
`tests/canonical/ctmle_sequence_witness/README.md:110`, and
`docs/technical-reference/collaborative-tmle.md:1148` (the predicate-table row). No compatibility
alias (CLAUDE.md). The study-module edits are a refactor; their manifest module hashes are not
gated, and no committed artifact holds the keyword (`git grep ctmle_estimand -- tests/canonical`
finds only the two files above). The review confirmed no cache, resume or manifest key and no committed artifact
holds the keyword.

### PR C

**C1. Adaptive-IPTW gate record.** `tests/studies/canonical_adaptive_iptw.py:59-68` keeps
`pending_reference="drtmle"` and a `PENDING_REASON` written before `adaptive-iptw-pairing` ran.
Decision (F2): keep the record and the manifest as run. Clearing it is not a result-neutral edit:
the manifest is a band-rerun composite whose frozen `configuration` and embedded baseline declare
drtmle pending (`tests/studies/evidence/band_rerun.py:1423-1450`), `comparator_findings`
(`tests/studies/evidence/manifest.py:410-460`) would force a hand edit of a manifest whose hash
`tests/canonical/band-rerun-decision.json:35` cites, and even a reason-string fix must match the
manifest's reason (`manifest.py:454`). The record states what the run declared, which is true; the
reason's "have not run" is the run's text. Add a module comment above `PENDING_REASON`: the pairing
study is registered (`canonical_adaptive_iptw_pairing.py`); `PENDING_REASON` is the committed run's
declaration and the manifest must match it; the next result-determining regeneration clears
`pending_reference` and `comparison`. No manifest, provenance or page change. X117 (b) owns the
prose and is told.

**C2. Counts pinned to code.** The simulated-confounding refusal section of
`validation-methods.md` names two stops in prose (`:2203-2208`), tables twelve provenance and shape
stops (`:2215-2228`) and counts "twelve" and "all fourteen" (`:2210-2213`, `:2230-2232`), against 18
rules in `_FIT_WIDE_RULES` (`sensitivity/_simulated_confounding_request.py:516-534`). The four it
never names (`projection`, `optimal_rule`, `learned_rule_level`, `learned_rule_splits`) are science
stops and go in the prose beside the two named stops, not in the shape table (F15). The refuter
section says "seven operations" (`:2976`) over a nine-row table (`:2983-2993`), against ten in
`_KNOWN_TESTS` (`validation/refute.py:848-859`); add the `future_treatment` row. Drop every count.
Tests: beside `tests/unit/test_simulated_confounding.py:2229`, each rule name appears in the page's
refusal section and no sentence there states a count of rules; in
`tests/unit/test_refusal_test_names.py`, each `_KNOWN_TESTS` name has a row in the refuter table and
no sentence states a count of operations. Tell X115 (a) and X110 (UG-07's reader page).

## 4. Tests and probes

Probes run on `d30703e` (scratch scripts, not committed):

- Bootstrap: `IPSI(TILTS, n_bootstrap=20)`, GLM `SequentialGComputation` and `SequentialIPW` with
  `n_bootstrap=20` on `make_longitudinal(n=400, seed=0)`: frames carry `bootstrap_ci_lower`,
  `bootstrap_support="experimental"`, `bootstrap_interval` in {percentile, bca}; summaries print
  "percentile 95% CI" or "BCa 95% CI" and "Bootstrap sup-t 95% bands". Linear-learner baselines
  print "bootstrap SD (diagnostic)".
- Separable: `make_heart_failure(n=2000, seed=11)` with the notebook's plans: methods table lists
  `sdr, ipsi, gcomp, ipw, parametric_gformula` as fitting; each `risks.estimate(method=...)`
  raises `CapabilityError` with the `estimator.py:5710` sentence.
- Truncation: `make_navigation_doses(n=1500, seed=23)`, both-doses `JointPolicy`,
  `ratio="classifier"`: capability `available, re-estimates`, `delta_from_fitted` 0.0 at all 8
  bounds, `truncated_fraction` NaN.

Each fix carries the witness named with it above. The mutation controls: A1 (drop the separable
override and the table test fails), B2 (drop a family from the refusal map and the paragraph test
fails), B6 (drop the rule and the capability test fails; discrete density still moves), C2 (delete
a table row and the pin fails).

## 5. Studies

None. C1 adds a comment only.

## 6. Plots and assessment

No new estimator, engine, target or option. B6 turns the truncation-curve row of a flat policy fit
from available to unavailable; the pins are listed under B6. B4 adds five refuse-only design
fields, so nothing downstream can run with them. A1 and A2 change the identify summary only.

## 7. Docs

- PR A: none in this PR; X120 (c) re-executes `separable-effects.ipynb` and rewrites note [2]
  and `identify-reading`. Any other stored notebook output that prints a separable identify
  summary: grep `docs/examples` for `Separable(` (only `separable-effects.ipynb` at `d30703e`).
- PR B: `docs/roadmap.md` F40 rows and `scope-and-refusals.md:315` (B4); `collaborative-tmle.md:1148` (B8). Notebook stored
  outputs that print `ctmle_estimand`: grep shows none.
- PR C: `validation-methods.md` refusal prose and refuter table (C2).
- For each PR: `python -m tests.prose`, judge, `--update`, ledger reasons; `nox -s docs`.

## 8. Order and dependencies

A, then B, then C; each merges on green CI. A before X120 (c). B2 interacts with the X54
registration PR (whichever merges second updates the docstring; the B2 test forces it). C2 before
X115 (a) touches the same two tables. Reader pages listed in section 1 follow in their own rows.

## 9. Open questions

1. C1: keep the record as run with a module comment (decided in rev 2, F2).
2. B8: rename (recommended: one name across the two layers) or keep and document. Recommend
   rename.
3. A2: two statements (decided in rev 2, F3).
4. X107's question (T01.continuous evidence): not a misstatement. The key's `unbounded` is the
   declared outcome bound (no `q_bounds`), which is what `canonical-tmle` fitted on its bounded
   law, and `_support_rows.py:7093-7097` records the design choice that `asymmetric-wald`
   measures the interval construction and no row names it. No change in this row.
