# X124 plan, rev 1

Messages, docstrings and records that misstate the code. Base: cleverly-tmle main `d30703e`
(0.2.8). Every item below was re-checked on that commit; the probe commands are in section 4.
No estimate, interval or label moves. No study runs.

## 0. Sources read

| source | locator | what it gives |
| --- | --- | --- |
| Stensrud, Young, Didelez, Robins and Hernán (2022), JASA 117(537) | not read first-hand in this row (journals blocked) | the dismissible-component conditions, used here only as `docs/technical-reference/longitudinal-tmle.md:403` and `src/cleverly/datasets/heart_failure.py:355` already state them; section 3, PR A, asks the review to check the wording against the page |
| arXiv:2405.07186v2 (adaptive TMLE) | as cited by `TRIAL_BINARY_TREATMENT_REFUSAL` (`src/cleverly/study.py:894`) and roadmap F40 | the estimator is derived for iid sampling of the pooled rows; used for the refusal text of PR B item B4 |

No new method, so no new theory is claimed.

## 1. Scope

Three cleverly-tmle PRs, merged in order. PR A goes first because X120 (c) re-executes the
separable notebook on its output.

| PR | items | kind |
| --- | --- | --- |
| A | A1 separable method table, A2 separable conditions table | code and tests |
| B | B1 bootstrap docstrings, B2 `TMLE(cluster_variance=)` docstring, B3 `LearnedRuleValue` docstring, B4 typed refusals on `TrialWithExternalData`, B5 `planned_refits` message, B6 truncation curve of a density-ratio fit, B7 the README-quickstart test, B8 rename `CTMLE(ctmle_estimand=)` | code, docstrings and tests |
| C | C1 adaptive-IPTW gate record, C2 count-pinning tests for the simulated-confounding fit-wide rules and the refuter operations | study record, owner-page tables and tests |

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
(`:6388`), none of which reads `Separable`. Each fit refuses before any learner with
`_SequentialEstimator`'s check (`src/cleverly/longitudinal/estimator.py:5708-5714`, code
`api_redirection`, roadmap X91). Probe (section 4) confirms all five refuse on the notebook's plan
while the table says they fit.

- Lift that refusal into a module constant `SEPARABLE_ENGINE_REFUSAL: Refusal` in
  `src/cleverly/longitudinal/separable.py` (beside the engine it redirects to), raise it from
  `estimator.py:5708` with `CapabilityError.from_refusal`, so the message is byte-identical to
  today's.
- Add `declares_separable(regimens) -> bool` to `src/cleverly/longitudinal/regimen.py` beside
  `declares_tilt` (`:2072`) and `declares_mtp` (`:2207`), reading plans through the same
  `_plans` helper.
- In `available_methods`, after the three helpers, when `declares_separable(...)`: set `sdr`,
  `ipsi`, `gcomp`, `ipw` and `parametric_gformula` to unavailable with
  `SEPARABLE_ENGINE_REFUSAL`. `tmle` stays available (LTMLE with the hazard engine fits it; the
  method spec defaults are checked in the test). `drtmle` and `collaborative_tmle` already read
  unavailable; check that their reasons are the fit's (`drift.py:1230`, `collaborative.py:159`)
  and not a generic one, and route them through those constants if not.

**A2. The conditions a separable plan rests on.** Add `_LONGITUDINAL_SEPARABLE_IDENTIFICATION`
in `src/cleverly/study.py` after `_LONGITUDINAL_POLICY_IDENTIFICATION` (`:4595`): the four
statements of `_LONGITUDINAL_IDENTIFICATION` (`:4575`) plus three, worded after
`longitudinal-tmle.md:393-405` and `heart_failure.py:355`:

1. "separable components: the treatment can be split into a component that acts on the event of
   interest and a component that acts on the competing event, and each could be given at its own
   level"
2. "dismissible components: the component for the event of interest changes the competing event
   only through the event of interest, and the component for the competing event changes the
   event of interest only through the competing event (conditions Delta 1 and Delta 2)"
3. "no unrecorded common cause of the two events given the recorded history"

and reference "Stensrud, Young, Didelez, Robins & Hernán (2022)". Select it in the regimen
branch (`:5131-5139`) when `declares_separable(regimens)`, ahead of the tilt branch (a tilt with
a separable plan is refused at fit, so order only matters for the summary). Add the three plain
entries to the condition vocabulary (`src/cleverly/_summary/vocabulary.py`, beside
`:2672-2700`), checkable "no", so `conditions()` (`_summary/_setup.py:593`) prints them in the
table instead of under "full summary only". Review check: the third statement is in the notebook
(`identify-reading`) and the dataset rationale; confirm it belongs in identification and is not
only a sufficient condition for the second. If it is only sufficient, drop it from the
identification and keep two.

### PR B

**B1. Bootstrap docstrings.** `IPSI` (`estimator.py:9949-9951`), `SequentialGComputation`
(`:10455-10457`), `SequentialIPW` (`:10680-10682`), and the method objects (`methods.py:2301-2302`,
`:2718-2719`) say the bootstrap reports "a bootstrap sd and no percentile inference". Probe: an
`IPSI` fit and a GLM-nuisance baseline fit publish `bootstrap_ci_lower/upper`, a percentile or
BCa interval (`bootstrap_interval="bca"` runs on the baselines) and a sup-t band, each
`experimental`. A baseline fit with another learner takes `adaptive_baseline_plugin` and prints
`bootstrap SD (diagnostic)` and `percentile range (diagnostic)`. New text, each estimator: "The
bootstrap publishes a percentile (or, with `bootstrap_interval="bca"`, BCa) interval and a sup-t
band when the fit publishes inference, under the `experimental` label: no registered row lists a
bootstrap kind for this estimator. When the fit withholds its interval it reports the bootstrap
sd and percentile range as diagnostics." `IPSI` keeps only the first sentence's IPSI form (it
always publishes inference). `ParametricGFormula` documents `n_bootstrap` by reference to
`_Baseline`; check its rendered parameter text says the same. Add `bootstrap_interval` to the
baselines' parameter lists where it is accepted and missing.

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
`tests/unit/test_cluster_jackknife.py`): when both families are in `JACKKNIFE_FAMILY_REFUSALS`,
`TMLE.__doc__` contains "refuses"; when the X54 redeclaration removes `tmle_stacked`, this test
fails and makes that PR fix the docstring. Note it in the PR so the X54 thread sees it.

**B3. `LearnedRuleValue`.** `study.py:2591-2595` says the stacked report "reads experimental until
its study registers". Rows `T42.rows`, `T42.weighted`, `T42.clustered` and
`T42.clustered_equal_sizes` (`_support_rows.py:1116-1128`, study `learned-rule-stacked`) register
it. New text: the stacked report is registered by the `learned-rule-stacked` study within the
scope its rows state (rows, a known weight, clusters; no strata, fold targeting, rule-learner loss
or repeats). Test: a stacked fit on the T42 configuration reads `supported` (reuse the
learned-rule-stacked unit fixture if one exists, else assert `classify_key` on the built key).

**B4. Typed refusals on `TrialWithExternalData`.** Today `weights=`, `cluster=` and `strata=` give
Python's `TypeError` (frozen dataclass, `study.py:960-966`). Add the three fields with the
`PointTreatment` names and defaults (`study.py:629-633`: `weights: str | None = None`,
`cluster: str | None = None`, `strata: Sequence[str] = ()`), and refuse a non-default value in
`__post_init__` with `CapabilityError.from_refusal`, before any data is read:

- `TRIAL_WEIGHTS_REFUSAL`, `implementation_gap`, roadmap F40: "Adaptive TMLE for a trial with
  external data is derived for unweighted sampling of the pooled rows (arXiv:2405.07186v2,
  Sec 2): its working-model selection and the projection its interval covers have no weighted
  form here." Alternative: "Fit the trial rows alone with PointTreatment(weights=...)."
- `TRIAL_CLUSTER_REFUSAL`, `implementation_gap`, F40: "Adaptive TMLE for a trial with external
  data treats the pooled rows as independent: its cross-validated working-model selection does
  not split by cluster and its influence curve is not summed within clusters." Alternative: the
  trial rows alone with `PointTreatment(cluster=...)`.
- `TRIAL_STRATA_REFUSAL`, `implementation_gap`, F40: "Adaptive TMLE for a trial with external
  data reports the trial effect over the whole trial population; a stratum effect would need its
  own working-model projection, which is not implemented." Alternative: the trial rows alone with
  `PointTreatment(strata=...)`.

Add the three rows to the F40 table in `docs/roadmap.md` (`:2678-2682`, kind "implementation"
for clusters and strata; for weights the missing argument is the weighted projection). Document
the fields under `Parameters` (frozen dataclass rule). Tests in
`tests/unit/test_trial_with_external_data*.py` (whichever holds the design tests): each keyword
raises `CapabilityError` with its reason code and roadmap, and the default construction still
passes. Reviewer check: whether a typed refusal through a field that can only refuse is the right
shape, against the CLAUDE.md "Refuse unsupported but well-posed compositions explicitly" rule.

**B5. `planned_refits` on a result that cannot refute.** `DiagnosticsFacade.planned_refits`
(`assessment.py:3951-3982`) calls `self._require("refute", kwargs)`, whose message reads
"diagnostic 'refute' is unavailable: ..." (`:2699-2704`). The behaviour is intended (it previews
`refute`), the message misnames the call. Give `_require` a keyword `called_as: str | None` and
prefix "diagnostic 'planned_refits' previews 'refute', which is unavailable: ...". Same
`Refusal` code and alternative. Test: on a projection-curve result and a trial result,
`planned_refits()` raises `CapabilityError` whose text starts with that prefix and whose
`refusal.reason` equals `refute`'s.

**B6. Truncation curve of a density-ratio fit.** On the vector MTP fit of
`schedules-and-intensity` (probe: n = 1,500, `ratio="classifier"`), the capability row reads
`available, re-estimates` and every bound returns the fitted estimate with `truncated_fraction`
NaN. Diagnosis: a policy fit's clever covariate divides by the density ratio, which `g_bounds`
does not bound; the sweep moves nothing the estimate reads. This is a capability row that reads
available while it measures nothing, not an estimator defect. Fix: add a rule
`("density_ratio", _refuse_density_ratio)` to `_TRUNCATION_RULES`
(`sensitivity/positivity.py:1337`) that refuses the treatment axis (`axis is False`) of a fit
whose nuisance divides by a density ratio (a continuous or vector treatment with policies; read
the nuisance flag the positivity report uses at `:221-235`, `"mtp"`), code `api_redirection`:
"a modified treatment policy divides by a density ratio, not an arm probability, so the
g(W) bounds of a truncation curve change nothing the estimate reads." Alternative:
"Use diagnostics.support(), which reports each policy's density-ratio weights, or pass
mechanism=True when an observation mechanism was fitted." Before coding, confirm on a scalar
continuous shift fit and a discrete-treatment shift fit which of them are flat; refuse exactly
the flat ones. The capability row then reads `unavailable` through `_truncation_gated`
(`assessment.py:3355-3378`) with no further change. Tests: the vector and scalar fits refuse with
the code; a mutation that drops the rule makes the capability row read `available` (test
asserts unavailable); a discrete arm fit still sweeps.

**B7. The README-quickstart test.** `tests/e2e/test_backends_and_api.py:520-548`
(`test_the_readme_quickstart_runs`) says it runs the README quickstart as written, but drives
`TMLE.fit` on polars. The README's fences run as written in
`tests/unit/test_documentation_runtime.py` (`README.md` prelude at `:294`). Rename it
`test_the_engine_api_runs_on_polars` and say what it pins: the engine API on polars input, with
the README quickstart itself run by the documentation runtime test.

**B8. One name for the C-TMLE selection estimand.** `CollaborativeTMLEMethod.selection_estimand`
maps to `CTMLE(ctmle_estimand=)` (`methods.py:1750`), the only keyword of that method whose
engine name differs (`selection_folds`, `selection_inner_folds`, `loss`, `penalty` pass through
unchanged, `:1740-1755`). Rename the engine keyword to `selection_estimand`
(`estimators/ctmle.py:1940, 2393, 2430, 2539-2542`, the patience table `:838`, the text at
`:1114` and `:1913`), and update every caller: 9 unit or e2e test files, 6 study modules under
`tests/studies/`, `tests/canonical/option_fixtures/parity.py:536`,
`tests/canonical/ctmle_sequence_witness/README.md:110`, and
`docs/technical-reference/collaborative-tmle.md:1148` (the predicate-table row). No compatibility
alias (CLAUDE.md). The study-module edits are a refactor; their manifest module hashes are not
gated, and no committed artifact holds the keyword (`git grep ctmle_estimand -- tests/canonical`
finds only the two files above). Check that no cache or resume key serializes the keyword name
(grep the study harness for `get_params`); if one does, the key change is not compatibility code
and stays.

### PR C

**C1. Adaptive-IPTW gate record.** `tests/studies/canonical_adaptive_iptw.py:59-68, 1035-1040`
keeps `pending_reference="drtmle"` and a `PENDING_REASON` that says the pairing runners "have not
run" and that the pairing study "clears pending_reference and comparison". The pairing study is
registered with `reference="drtmle"` (`canonical_adaptive_iptw_pairing.py`). Decision: the gate
record clears it. A pending reference says this record waits for a comparator run; this record
never runs R by design (its own reason says so) and its paired cells read 0/0, so the honest
record is `reference=None`, `pending_reference=None`, `comparison=None`,
`failure_bound={"adaptive_iptw": 0.01}`, with the module docstring pointing to
`adaptive-iptw-pairing` for the comparison. Steps: read how the registry, the manifest and the
committed artifacts encode the pending side (`tests/studies/evidence/registry.py:192-205,
382-404, 443, 512`) and whether removing it changes the recomputed verdicts or the expected
artifact set. If the committed CSVs hold `drtmle` rows with zero replicates, the fast suite's
recomputation must still pass without them; if it does not, a regenerate with
`--skip-r --skip-properties` that rewrites only the manifest's comparator state is the
result-neutral edit, recorded in `tests/canonical/provenance-revisions.md`. Any docs page the
evidence tests generate from the record moves with it; hand-written prose stays with X117 (b).

**C2. Counts pinned to code.** Two owner-page tables have drifted from code:
`validation-methods.md:2210-2232` against `_FIT_WIDE_RULES` (18 rules,
`sensitivity/_simulated_confounding_request.py:516-534`), and `validation-methods.md:2976-2993`
against `_KNOWN_TESTS` (10 operations, `validation/refute.py:848-859`; the table lists nine and the
sentence says seven). Add two tests to `tests/unit/test_documentation_api.py` (or the file that
already ties owner pages to code; check X115's plan if it exists by then): each rule name (code
spelling) appears in the first page table and each refuter operation has a row in the second, and
no sentence on the page states a count of either. Fix the two tables in the same PR (add the
missing rule rows and the `future_treatment` row; drop the numbers). Coordinate: X115 (a) lists
S2 and S3; this PR does only the tables these tests pin, and tells X115.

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
override and the table test fails), B2 (remove a family from the refusal map and the docstring
test fails), B6 (drop the rule and the capability test fails), C2 (delete a table row and the pin
fails).

## 5. Studies

None. C1 changes a record's comparator declaration, not a run; its manifest edit, if any, is a
declared result-neutral revision.

## 6. Plots and assessment

No new estimator, engine, target or option. B6 changes one capability row (truncation curve on a
density-ratio fit) from available to unavailable; check `tests/unit/test_sweep_coverage.py` and
the capability-sweep kinds (`tests/unit/_capability_sweep_support.py`) for a pinned expectation
of that row and update it with the reason. A1 and A2 change the identify summary only.

## 7. Docs

- PR A: none in this PR; X120 (c) re-executes `separable-effects.ipynb` and rewrites note [2]
  and `identify-reading`. Any other stored notebook output that prints a separable identify
  summary: grep `docs/examples` for `Separable(` (only `separable-effects.ipynb` at `d30703e`).
- PR B: `docs/roadmap.md` F40 rows (B4); `collaborative-tmle.md:1148` (B8). Notebook stored
  outputs that print `ctmle_estimand`: grep shows none.
- PR C: `validation-methods.md` two tables (C2); generated evidence pages if C1 moves them.
- For each PR: `python -m tests.prose`, judge, `--update`, ledger reasons; `nox -s docs`.

## 8. Order and dependencies

A, then B, then C; each merges on green CI. A before X120 (c). B2 interacts with the X54
registration PR (whichever merges second updates the docstring; the B2 test forces it). C2 before
X115 (a) touches the same two tables. Reader pages listed in section 1 follow in their own rows.

## 9. Open questions

1. C1: clear the pending reference (recommended, reason above) or keep it and fix only the
   reason string. Recommend clearing.
2. B8: rename (recommended: one name across the two layers) or keep and document. Recommend
   rename.
3. A2: two or three new statements. Recommend three unless the review finds the third only
   sufficient.
4. X107's question (T01.continuous evidence): not a misstatement. The key's `unbounded` is the
   declared outcome bound (no `q_bounds`), which is what `canonical-tmle` fitted on its bounded
   law, and `_support_rows.py:7093-7097` records the design choice that `asymmetric-wald`
   measures the interval construction and no row names it. No change in this row.
