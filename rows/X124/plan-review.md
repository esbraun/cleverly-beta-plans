# X124 plan review (plan rev 1, code d30703e)

**Verdict: amend then implement.** Rev 2 must fix the blocker (C1) and the five majors. PR A can
start once A1 and A2 are amended. PR C's C1 needs a fresh decision before PR C starts.

Counts: 1 blocker, 5 major, 10 minor, 2 nit.

Reviewer probes ran on `d30703e` with `.venv/bin/python` from
`/tmp/claude-0/-home-user/95b16048-a502-50aa-81a3-5b5c1b616c48/scratchpad/review/` (deleted after
the review). Each command and its output is quoted at the finding that uses it.

## Verified plan claims

| claim | verdict |
| --- | --- |
| `available_methods` at `study.py:5945` builds sdr/ipsi/gcomp/ipw/parametric_gformula from `_sequential_methods` (`:6315`), `_baseline_methods` (`:6365`), `_gformula_method` (`:6388`), none reading `Separable` | true |
| each of those refuses a separable plan at `estimator.py:5708-5714`, `api_redirection`, X91 | true (probe: `sdr` raises that sentence) |
| `tmle` stays available because "LTMLE with the hazard engine fits it; the method spec defaults are checked in the test" | **false for the defaults**: `estimate(method="tmle")` with default `TMLEMethod()` raises the same X91 refusal (F1) |
| drtmle and collaborative_tmle already read unavailable with the fit's own reasons (`drift.py:1230`, `collaborative.py:159`) | true (probe table: both `implementation_gap`, X62, the fit's text) |
| `declares_tilt` `regimen.py:2072`, `declares_mtp` `:2207`, `_plans` helper | true (`_plans` at `:2231`) |
| identification constants at `study.py:4575`, `:4595`, branch at `:5131-5139` | true |
| adding a new longitudinal `Identification` trips no provenance matcher | true: `_matches_registered_point_identification` (`study.py:4545`), `_simulated_confounding_common.py:114-133` and `refute.py:2992-3006` all return early unless the functional is a `BackdoorMeanContrast` on a `PointTreatment`; no protocol fingerprint reads `identification` (`grep -n identification src/cleverly/provenance.py src/cleverly/protocol.py` finds only docstring text) |
| only `separable-effects.ipynb` prints a separable identify summary | true (`grep -rl "Separable(" docs` gives the notebook, `user-guide/survival.md`, `longitudinal-tmle.md`; the two pages print no identify summary) |
| bootstrap docstrings at `estimator.py:9951, 10457, 10682` and `methods.py:2301-2302, 2718-2719` say "no percentile inference" | true, but the two `methods.py` sites are `SDRMethod` and `IPSIMethod`, not baseline method objects (F9) |
| IPSI and GLM baselines publish `bootstrap_ci_lower/upper`, `experimental`, percentile or BCa, sup-t band; a non-GLM baseline prints `bootstrap SD (diagnostic)` | true (probe B1) |
| `TMLE(cluster_variance="jackknife")` is refused on every fit | true (F4) |
| `tmle.py:1251-1262` says the jackknife is "experimental until its validation study is registered"; `inference.md:687-692` is right | true |
| stacked `LearnedRuleValue` reads `supported`, row `T42.rows` | true, and already pinned (F11) |
| `TrialWithExternalData(weights=...)` raises `TypeError` | true, and pinned deliberately by `test_atmle_refusals.py:106-112` (F5) |
| `planned_refits` refuses through `_require("refute", ...)`, message "diagnostic 'refute' is unavailable: ..." | true (`assessment.py:3980`, `:2699-2704`) |
| vector MTP fit: truncation curve flat, row available | true; scalar continuous shifts are flat too, but the plan's rule is wrong (F6) |
| `test_the_readme_quickstart_runs` drives `TMLE.fit` on polars; README fences run in the documentation runtime test | true |
| `ctmle_estimand` is the only renamed keyword in `CollaborativeTMLEMethod.estimator_kwargs` | true (`methods.py:1740-1755`); `SurvivalCTMLE` already uses `selection_estimand` (`longitudinal/collaborative.py:1773`) |
| no committed artifact serializes `ctmle_estimand` | true (F17) |
| file counts for B8: "9 unit or e2e test files, 6 study modules" | **off**: 9 unit + 1 e2e, 7 study modules (F17) |
| C1 "a regenerate with `--skip-r --skip-properties` that rewrites only the manifest's comparator state" | **false**: no such mode exists; a declared run reruns every Python fit (F2) |
| C2 counts: `_FIT_WIDE_RULES` 18, `_KNOWN_TESTS` 10; page table has 9 refuter rows and says "seven" | true (F18) |

## Findings

### F1. major. A1 leaves `tmle` "available" where every configuration refuses

Evidence. Probe (`sep.py`, `make_heart_failure(n=2000, seed=11)`, the notebook's design and
plans, `risks.available_methods().to_frame()` then `risks.estimate(method=name)`):

```
tmle   True  NaN
sdr    True  NaN   ... (ipsi, gcomp, ipw, parametric_gformula True)
tmle CapabilityError a Separable regimen needs the cause-specific hazards at two treatment levels, which only LTMLE(survival_model='hazard') fits. X91 ... api_redirection
sdr  CapabilityError (same sentence) api_redirection
```

`TMLEMethod.estimator_kwargs` passes `"survival_model": models.survival_model or "iterated_mean"`
(`methods.py:1300`) and `targeting.algorithm` (default not `"one_step"`), so the default `tmle`
refuses. That much is allowed by the per-name contract (`MethodAvailability.available`,
`methods.py:298-300`: "A configuration of an available method can still refuse"), but the plan's
claim that "the method spec defaults are checked in the test" is false, and a test written to it
fails.

Worse, `_refuse_separable` (`estimator.py:5687-5770`) refuses **every** `tmle` configuration on
data the identify step already holds: covariates after baseline (`INFERENCE_GAP`, witnessed by
`tests/unit/test_hazard_time_varying.py:950-972`), `eliminate=` (`DIFFERENT_ESTIMAND`), a
treatment at several nodes (H18), and a learned regimen or `msm=`. On such a plan the amended table
would still list `tmle` as the one method that fits, which is the same defect A1 fixes for the
other five.

Remediation. (a) In the A1 test, assert the opposite of the plan: default `TMLEMethod()` refuses
with the X91 redirection, and `TMLEMethod(models=ModelSpec(survival_model="hazard"),
targeting=Targeting(algorithm="one_step"))` fits. (b) Lift the data-determined branches of
`_refuse_separable` (covariates after baseline, eliminated cause, multinode) into constants or a
function of `LongitudinalData`, and make `tmle` unavailable with that refusal when the identify
step's data trip one. (c) Give the separable refusal's `alternative` the study-route form beside
the engine form (or a second constant for the listing), since a reader of the methods table holds a
`TMLEMethod`, not an `LTMLE`; the "byte-identical message" constraint is not worth a redirection
that names the wrong layer (minor part of this finding).

### F2. blocker. C1's mechanism does not exist, and clearing the record is not a result-neutral edit as planned

Evidence.

1. `tests/canonical/adaptive_iptw/regenerate.py:1-14`: a declared run reruns the Python study
   ("the full Python run costs about 4 CPU-hours"). `--skip-r`/`--skip-properties` live in the
   shared driver (`tests/canonical/regenerate.py:992, 1070-1071`) and skip parts of a run; none
   rewrites only a manifest. The row forbids studies, and a rerun writes a new manifest, so it is
   not "result-neutral" either.
2. The manifest is a band-rerun composite (`generation_mode: targeted_band_rerun`).
   `validate_composite_manifest` (`tests/studies/evidence/band_rerun.py:1423-1450`) refuses any
   change to `configuration`, `generated_with`, `study_module_sha256`, `reference_sha256`, `study`,
   `slug` ("historical field restamped"). `configuration` holds `failure_bound: {adaptive_iptw:
   0.01, drtmle: 0.01}` and `reference: "none yet; the drtmle 538a3a2 pairing runs in
   adaptive-iptw-pairing"`, and the embedded baseline manifest (`composite.baseline.manifest_utf8`,
   hash-checked) holds the pending comparator block. None of these can move.
3. `comparator_findings` (`tests/studies/evidence/manifest.py:410-460`, run by
   `test_method_evidence.py:441-452`) requires, for a record with no comparator, that the top-level
   `comparator` block be absent. So clearing the record forces a hand edit of the committed
   manifest. Its current hash is recorded in `tests/canonical/band-rerun-decision.json`:
   `sha256sum tests/canonical/adaptive_iptw/manifest.json` gives `edfd4ca3...42242ee`, and
   `git grep -l edfd4ca3...` finds only `band-rerun-decision.json:35`. The edit leaves that
   decision record citing a manifest that no longer exists.
4. `tests/canonical/provenance-revisions.md`'s first table is a gate keyed by source hashes
   (`source | recorded | current | judgement`); a manifest-field edit has no row shape there. The
   prose sections ("Registration edits after a run", "Descriptive manifest text") are the precedent
   for a post-run declaration edit.
5. Hand-written text that the fast tier gates must change in the same PR, so "hand-written prose
   stays with X117 (b)" fails CI: `test_method_evidence.py:3413-3425` (grid cell must say "none
   claimed" once the state is `none`), `:3773-3785` (the section must say "no canonical
   implementation is compared"; today `method-evidence/adaptive-iptw.md:61` sits after the
   `<!-- /generated -->` marker at `:55`, so it is hand-written), and `:4803` (comparison must be
   `None`).
6. Keeping the record and fixing only the reason string (open question 1's alternative) also needs
   a manifest edit: `comparator_findings` requires `manifest.comparator.reason ==
   record.pending_reason` (`manifest.py:454`).

On the merits: the committed run declared drtmle as pending, and its frozen `configuration` still
says so. The pairing study compares on its own scenarios and seeds (`adaptive-iptw.md:15-18`), so
this study's cells will never be paired. Both readings are defensible. Neither is free.

Remediation. Re-decide C1 with the costs above in the plan. Recommended: **keep** the record and
the manifest as run, add a module comment (not a record field) to
`canonical_adaptive_iptw.py` saying the pairing study landed and that `PENDING_REASON` is the run's
text, kept until the next result-determining regeneration clears `pending_reference`; X117 (b)
already owns the prose and the page already names the pairing study. If the row clears it anyway,
the plan must list: the record edit (`reference=None`, `pending_reference=None`,
`pending_reason=""`, `comparison=None`, `failure_bound={IMPLEMENTATION: FAILURE_BOUND}`); deletion
of the top-level `comparator` block only (no `configuration` edit); a prose section in
`provenance-revisions.md` stating that `configuration.failure_bound.drtmle`,
`configuration.reference` and the embedded baseline keep the run's declaration and that
`band-rerun-decision.json` cites the pre-edit hash; the grid cells at `validation-grid.md:155` and
the hand-written section at `method-evidence/adaptive-iptw.md:59-63`; and the tests to run
(`test_method_evidence.py`, `test_band_rerun.py`, `test_study_provenance.py`,
`test_failure_accounting.py::TestPrimaryBound`, `test_canonical_runner_parity.py`).

### F3. major. A2's third statement is not an identification condition

Evidence. `longitudinal-tmle.md:403-405` states identification as exchangeability, consistency,
positivity (6) and (7), and $\Delta 1$, $\Delta 2$ of Stensrud et al. (2022), Section 5.1. An
unrecorded common cause $U$ of $Y$ and $D$ violates $\Delta 1$: conditioning on being free of $D$
opens $A_D \to D \leftarrow U \to Y$, so $A_D$ changes the hazard of $Y$ through a path other than
$D$ (symmetrically for $\Delta 2$). The absence of such a $U$ is therefore a graphical condition
under which $\Delta 1$/$\Delta 2$ can hold (and, under faithfulness, one they need), not a further
assumption beyond them. Listing it as a separate statement double-counts it and suggests that
identification needs it independently. The heart-failure rationale
(`datasets/heart_failure.py:358-359`) is a protocol's justification, which is a different place.

Remediation. Two statements (open question 3: two). Fold the common-cause point into the plain
sentence of the dismissible entry in the vocabulary ("this fails, for example, when an unrecorded
cause affects both events"). Write the dismissible statement as $\Delta 1$ then $\Delta 2$ in that
order (the plan's sentence states $\Delta 2$ first and labels the pair "Delta 1 and Delta 2").
Statement 1 (separable components) is the decomposition premise that makes the estimand defined;
keeping it is fine.

### F4. major. B2's docstring witness is vacuous and its mutation control cannot fail

Evidence.

```
$ .venv/bin/python -c "from cleverly.estimators import TMLE; d=TMLE.__doc__; print('refuses count', d.count('refuses'), 'jackknife count', d.count('jackknife'))"
refuses count 10 jackknife count 4
```

"`TMLE.__doc__` contains 'refuses'" already holds at `d30703e`. A test that runs only "when both
families are in `JACKKNIFE_FAMILY_REFUSALS`" passes (vacuously) when X54 removes `tmle_stacked`,
so it does not "fail and make that PR fix the docstring". The refusal itself is confirmed:

```
$ jk.py  (TMLE(LinearRegression(), LogisticRegression(), cluster_variance="jackknife", ...))
{}                   CapabilityError X54 cluster_variance='jackknife' is not yet offered for a stacked cross-fitted TMLE...
{'n_folds': 1}       CapabilityError X54 (same)
{'cross_fit': False} CapabilityError F28 cluster_variance='jackknife' is refused for an in-sample TMLE...
```

Every path through `_jackknife_configuration_refusal` (`tmle.py:1598-1645`) ends in a learner
refusal or `jackknife_family_refusal("tmle_stacked" if self.cross_fit else "tmle_in_sample")`, so
both families cover every fit.

Remediation. Extract the `cluster_variance` paragraph (numpydoc `docscrape` or a split on the
parameter name) and assert: it contains no "experimental until"; the set of roadmap ids it names
equals `{roadmap for _, roadmap in JACKKNIFE_FAMILY_REFUSALS.values()}`. Removing a family then
fails the test until the paragraph changes. Mutation control: monkeypatch the map without
`tmle_stacked` and assert the check fails.

### F5. major. B4 contradicts a deliberate test and the owner page, covers three of five keywords, and two reasons are wrong

Evidence.

- `tests/unit/test_atmle_refusals.py:106-112` parametrizes all five keywords (`weights`, `cluster`,
  `strata`, `intermediate`, `treatment_missingness`) and asserts `TypeError`. The plan does not
  mention it.
- `scope-and-refusals.md:315` (the owner page for these refusals) says "`weights=`, `cluster=`,
  `strata=`, `intermediate=` or `treatment_missingness=` | not a field of the design | no source
  derives them". After B4 that row is false for three keywords, and the plan's docs list (section
  7) names only the roadmap.
- The `strata` reason, "reports the trial effect over the whole trial population", is false:
  `TrialATE(population=...)` is required and is `"pooled"` or `"trial"` (`study.py:2239-2275`);
  the pooled target averages over the pooled covariates (`estimators/atmle.py:7-9`).
- The `weights` reason cites "arXiv:2405.07186v2, Sec 2" for unweighted sampling, and section 0
  says the paper was not read in this row. `guide/science.md:55-63`: never cite unread material.
- The owner page says "no source derives them", which is missing theory; the plan's sentences
  frame each as an implementation gap. `IMPLEMENTATION_GAP` is consistent with the binary-treatment
  precedent (`TRIAL_BINARY_TREATMENT_REFUSAL`, F40), so the code is acceptable, but the sentences
  should name the missing argument, as the F40 table does.

On shape: refuse-only fields are the right tool under CLAUDE.md ("Refuse unsupported but well-posed
compositions explicitly"). They are not compatibility code, because no keyword is being removed. A
`TypeError` hook (custom `__init__` or catching unknown kwargs) is worse: it would also swallow
typos and leaves the options out of the signature and the docs. Use
`field(default=..., kw_only=True)` so the positional order and the repr stay readable.

Remediation. Treat all five keywords alike (or state why `intermediate=` and
`treatment_missingness=` keep `TypeError`). Rewrite `test_atmle_refusals.py:106-112` to the typed
refusal with its code and roadmap, and the `scope-and-refusals.md:315` row with the new class and
code. Reword the strata reason ("...over the population `population=` names; a stratum effect needs
its own working-model projection, which no source gives"). Drop the section locator from the
weights reason and state the code fact ("the working-model selection and its projection are fitted
without weights here"), or read the paper first-hand through the local research thread.

### F6. major. B6's diagnosis and rule are wrong: flatness depends on the ratio and on which components a policy moves

Evidence. Probe `trunc.py` (study route, `CrossFitting(enabled=False)`, logistic outcome model,
`diagnostics.truncation_curve()` default bounds):

```
vector classifier  (navigation doses, both-doses JointPolicy, n=1500)  max|delta| 0.0  trunc_frac all NaN
vector density                                                          max|delta| 0.0  trunc_frac all NaN
scalar classifier  (Shift(0.5, cap=7) on navigator_hours)               max|delta| 0.0  trunc_frac all NaN
scalar density     (density_bins=10)                                    max|delta| 0.0  trunc_frac all NaN
scalar classifier + 15% missing outcome: default axis 0.0; mechanism=True 0.0 (no bound binds)
discrete shift, ratio="density"    (A in {0,1,2}, Shift(1, cap=2))
   bound 0.1 truncated_fraction 0.047333 delta 0.000038; bound 0.2 truncated_fraction 0.338000 delta 0.000834
discrete shift, ratio="classifier"
   bound 0.2 truncated_fraction 0.338000 delta 0.0
```

So:

- A discrete-treatment shift with `ratio="density"` moves: the discrete formula reads the bounded
  propensity (`interventions/policy.py:4061` `discrete_ratio`). The plan's sentence "a policy fit's
  clever covariate divides by the density ratio, which `g_bounds` does not bound" is false there.
- A discrete shift with `ratio="classifier"` is flat **while reporting truncated fractions up to
  33.8%**. That is the most misleading case, and a rule keyed on "a continuous or vector
  treatment" misses it.
- A mixed vector fit with `ratio="density"` whose policy moves the categorical component moves
  under the bound: `test_point_vector_assessment.py:107-138`
  (`test_a_truncation_curve_row_equals_the_refit_at_its_bound`, `SET_FLAG_ONLY`) pins that. A rule
  keyed on the `"mtp"` group or on "vector treatment with policies" refuses it and breaks that
  test.
- The same mixed fit with a policy that moves only the continuous component is flat, because the
  categorical factor cancels in the ratio. Flatness is a property of each estimand's policy, so one
  fit can hold a flat estimand and a moving one.

Remediation. Respecify the rule: refuse the treatment axis only when no reported estimand's ratio
reads a bounded arm probability, that is every policy moves only continuous components, or the
ratio is `"classifier"`. Confirm the classifier case on a mixed set-flag policy before relying on
it. When some estimands move and others do not, run the curve and mark or drop the flat estimands
rather than refuse the fit. Tests: the four flat cases above refuse; discrete density and mixed
set-flag density still sweep and move (nonzero witness); a mutation that drops the rule makes the
row read available. The pins to update are larger than section 6 says. In
`tests/unit/_capability_sweep_support.py`, the kinds `shift` (`:2605`), `shift+missing` (`:2679`,
which becomes a `mechanism` deferral), `policy_means` (`:2712`) and `vector_policy` (`:2816`, a
classifier ratio) list `truncation_curve` as answered. `test_point_vector_assessment.py:80-88`
asserts `truncation_curve` available on `_sample_fits()`, whose default ratio is `"classifier"`
(`test_point_vector_treatment.py:617`). Check the longitudinal MTP curve as well, or say why it is
out of scope (`longitudinal_truncation_refusal`, `estimator.py:11756-11790`, has no policy rule;
the hazard engine already refuses H25).

### F7. minor. B6's code and alternative, and a sibling misstatement

`API_REDIRECTION` "points to a working call" and "does not mark a missing capability"
(`_refusal.py:44-46`). `diagnostics.support()` is not a truncation sweep. The incremental precedent
uses `DIFFERENT_ESTIMAND` with the same alternative (`positivity.py:1276-1288`). Pick the code on
purpose. A working redirection exists: `_POINT_RATIO_TRIM` (`methods.py:1039-1046`) sends a point
user to a one-node `LongitudinalTreatment` with `ratio_trim=`. That same refusal says "A
point-treatment fit bounds its mechanism with g_bounds=", which is false for a continuous policy
fit (F6's probe). It is a message that misstates the code, in this row's scope: fix it in B6.

### F8. minor. A2's vocabulary entries need a pinned question

`tests/unit/test_setup_summaries.py:410-423` (`test_every_entry_of_the_condition_words_is_reached`)
fails for a new `CONDITION_WORDS` entry that no pinned question in `QUESTIONS` reaches, unless it
goes into `UNREACHED`. Add a separable question to `QUESTIONS` and `PINS` (preferred) so the
entries are reached and the pins cover the new rows. Check the plain positivity sentence as well: a
separable plan needs a chance of each of the two levels its split uses.

### F9. minor. B1 names the wrong objects and misses IPSI's BCa

Probe `boot.py`/`boot2.py` (`make_longitudinal(n=400, seed=0)`, nodes of
`_inference_status_support.LONGITUDINAL_NODES`, `n_bootstrap=5`):

```
IPSI          bootstrap_interval percentile, experimental; summary has percentile, sup-t
gcomp-glm     percentile, experimental; sup-t
gcomp-glm-bca bca, experimental; BCa, sup-t
ipw-glm-bca   bca, experimental; BCa, sup-t
gcomp-linear  bootstrap_sd, bootstrap_range_lower/upper; "bootstrap SD", "diagnostic"; no sup-t
IPSI bca:     ['bca', 'experimental']
PGF (covariate_types={'L2': 'normal'}, bca): ['bca', 'experimental'], sup-t True, BCa True
bootstrap_interval in docs: IPSI False, SequentialGComputation False, SequentialIPW False, ParametricGFormula False, SDR True, LTMLE True
```

`methods.py:2301` is `SDRMethod` and `:2718` is `IPSIMethod`; `SDRMethod` should mirror the `SDR`
docstring (`estimator.py:9638-9646`, already right). IPSI runs BCa, so "IPSI keeps only the first
sentence's IPSI form" should keep the BCa clause, and IPSI's parameter list needs
`bootstrap_interval` too. `ParametricGFormula` lists `n_bootstrap` by name and states nothing false
(`estimator.py:10947-10949`); add `bootstrap_interval` to its list. The new test is fine as a
behaviour tie; the "no percentile" negative check is weak but harmless.

### F10. minor. B5 breaks the importance facade's prefix parser and the parity docstring

`_importance_assessment.py:267-289` (`_candidate_error`) matches
`"<kind> '<operation>' is (\w+): "` at the start of a candidate's refusal. A candidate refusal
raised from `facade.planned_refits` with the new prefix no longer matches and falls back to the bare
record (`:283-284`). The importance `planned_refits` (`:452-465`) runs `_require_call("refute")`
first, so in practice the candidate path names `refute` too. Either pass `called_as` through
`_require_call` and teach `_candidate_error` the new form, or leave the importance path alone and
say so. Update `planned_refits`'s docstring (`assessment.py:3954`: "raises what :meth:`refute`
raises"). No test pins the old text: `grep -rn "planned_refits()" tests` finds only a fixture, and
`test_refute_checkpoint.py:271` compares module-level `planned_refits` errors, not the facade's.

### F11. minor. B3's test already exists

`tests/unit/test_learned_rule_stacked.py:453-465` asserts `support.label == "supported"` and
`row == "T42.rows"` for the stacked fit, with a fold-targeting mutation that reads `experimental`.
`test_learned_rule_arms.py:832` and `test_learned_rule_optimal.py:623` pin `T42.rows` too. Cite
those tests and change only the docstring. Check the scope sentence against `stacked_limits`
(`_support_rows.py:1041-1062`) word for word.

### F12. minor. B7 misses its sibling

`tests/e2e/test_backends_and_api.py:550-575` (`test_the_readme_end_to_end_example_runs`) says it
runs "The README's end-to-end fit", but README.md has one example, the study-route quick start
(`grep -n "TMLE(\|CausalStudy" README.md` finds only `CausalStudy` at `:59, :65`). Rename and
re-describe both tests in B7.

### F13. minor. A1's alternative text and import placement

The listing quotes the engine alternative to study-route readers (F1 (c)). Putting
`SEPARABLE_ENGINE_REFUSAL` in `longitudinal/separable.py` is fine, but check that `study.py` can
import it at module level without a cycle (`study.py` already imports from `longitudinal`).

### F14. minor. Stensrud et al. (2022) citation on a new record

A2 writes the paper into `Identification.references`, and section 0 says it was not read in this
row. The statements are copied from `longitudinal-tmle.md:403-405`, which another row read. State
in the plan which row read it, or send the check to the local research thread, as
`guide/science.md:55-63` requires.

### F15. minor. C2's test shape does not fit the page

The page splits the 18 rules: two "named stops" in prose (`validation-methods.md:2203-2208`), twelve
"provenance and shape stops" in the table (`:2210-2228`). The four rules it never names
(`projection`, `optimal_rule`, `learned_rule_level`, `learned_rule_splits`) are science stops, not
shape stops, so "add the missing rule rows" to the first table misfiles them, and a test that wants
every rule in that table forces the misfiling. The twelve-row table is right for its category; the
drift is the prose ("Two named stops", "all fourteen" at `:2231`). The existing ties to code live in
`tests/unit/test_simulated_confounding.py:2216-2250` (order, whose docstring quotes "the twelve rules
that assume their predecessors passed") and `tests/unit/test_documentation_links.py:315-345`
(roadmap citations). `test_documentation_api.py` has no page-table tie. Put the new tests beside
`test_simulated_confounding.py:2229` and `tests/unit/test_refusal_test_names.py` (which already
imports `_KNOWN_TESTS`). The test should check that each rule appears in the page's refusal section,
with the named and science stops in prose and the shape stops in the table, and that no sentence
there states a count.

### F16. minor. A1 needs the full refusal set in the test

When F1's data refusals are added, test one plan per branch (baseline-only passes; covariates after
baseline, `eliminate=`, multinode each make `tmle` unavailable with the fit's code), plus the
mutation the plan names.

### F17. nit. B8's file list and counts

```
$ git grep -n ctmle_estimand | awk -F: '{print $1}' | sort | uniq -c
  1 docs/technical-reference/collaborative-tmle.md   21 src/cleverly/estimators/ctmle.py   1 src/cleverly/methods.py
  1 tests/canonical/ctmle_sequence_witness/README.md  1 tests/canonical/option_fixtures/parity.py  1 tests/e2e/test_ctmle.py
  7 study modules (_option_patience_laws, canonical_ctmle_selector, canonical_ctmle_sequences,
    canonical_multi_arm_ctmle_selector, ctmle_selector_properties, ctmle_sequence_properties,
    multi_arm_ctmle_selector_properties)
  9 unit test files
```

`ctmle.py` has sites beyond those listed (`:2555-2562`, `:2841`, `:4263-4279`, `:4550`, `:4580`).
Drive the edit from the grep. No notebook, R file, JSON or CSV holds the keyword, and no committed
compressed artifact does either:

```
zcat every tracked *.gz | grep ctmle_estimand  -> no hit
pyarrow schema+metadata of 368 tracked parquet files -> hits []
```

No cache, resume or manifest key reads the keyword name (`grep -rn "get_params" tests/studies/evidence`
finds nothing; the study dicts at `canonical_ctmle_sequences.py:754`,
`multi_arm_ctmle_selector_properties.py:109` and `_option_patience_laws.py:338` feed fits only).
Saved CTMLE results record constructor settings by name (`ctmle.py:2750-2753`), so old pickles stop
loading; CLAUDE.md accepts that.

### F18. nit. C2 page line numbers

The fit-wide table is `validation-methods.md:2215-2228` with its counted sentences at `:2210-2213`
and `:2230-2232`. The refuter sentence is `:2976` and its table `:2983-2993`. The counts are
confirmed:

```
$ python -c "...len(_FIT_WIDE_RULES), len(_KNOWN_TESTS)"
18 [... 'provider']
10 (..., 'future_treatment')
```

## Scope check (dropped or partly dropped items)

- tr-longitudinal ST2 names five places, including the `SDR` page; the `SDR` estimator docstring is
  already right and `SDRMethod` is not (F9).
- ug-effects TR-S2 lists five keywords; B4 takes three (F5).
- ug-analysis UG-07's reader page (`results-assessment.md:1289-1296`) stays with X110 by the accepted
  split; C2 should tell X110 that the owner page's counts move.
- Nothing else in the cited review files is dropped. X107's question 4 is accepted and not
  re-raised.
