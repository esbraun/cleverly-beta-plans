# Batch E: independent review of the finished change

# Verdict — Request changes

**3 blockers · 6 major · 2 minor**

Verified library HEAD **`f78182cfb35896508b5b899075c37e23bf4d491b`** and plans HEAD `f059b507893f043fbf72bdffb675bc533246579a`.

I found no numerical regression or changed fit admission in the comparisons I ran. The public listing still makes incorrect offers, including on designs covered by the proposed release notes. A new regression test can pass while those offers are wrong.

## Findings

### 1. Blocker · X277 — Sampling corrections still admit unsupported targets

`src/cleverly/study.py:8020`  
`src/cleverly/estimators/two_phase.py:1071–1085`  
`rows/X248/pr-body.md:3–7`

**Input.** The new `_catalog_effect("phase")` and `_catalog_effect("case")` fixtures, identifying additional targets on their existing studies.

Both designs produced the following results.

| Target | TMLE listing | Default preview |
|---|---|---|
| Natural-course mean | Available, unrestricted | Refused |
| Population attributable risk | Available, unrestricted | Refused |
| Population attributable fraction | Available, unrestricted | Refused |
| Optimal rule value | Available, unrestricted | Refused |
| Incremental mean | Available, unrestricted | Refused |
| MSM projection | Available, unrestricted | Refused |

The listing shares the engine-type check but omits the subsequent sampling-design option restrictions. These are knowable before splitting. I also verified that `cross_fit=False` fails for the natural-course and learned-rule examples, by name and method object.

**Confidence:** High.

**Smallest fix:** Share the declaration-dependent portion of `design_refusal` with the listing. Retain the engine's existing validation order. Add both sampling fixtures crossed with these targets.

### 2. Blocker · X277 — Longitudinal replicate weights leave three impossible methods available

`src/cleverly/study.py:8041–8042`  
`src/cleverly/longitudinal/estimator.py:7697–7700`  
`rows/X248/pr-body.md:4`

**Input.** Two binary treatment visits, never versus always, 960 observations, 32 PSUs, BRR weights, with and without the 16 declared PSU pairs.

| Method | No replicates | BRR without strata | Paired BRR |
|---|---:|---:|---:|
| TMLE | 60 | 60 | 12 |
| SDR | 80 | 80 | 16 |
| IPSI | 80 | 80 | 16 |
| G-computation | 6 | Refused | Refused |
| IPW | 2 | Refused | Refused |
| Parametric g-formula | 4 | Refused | Refused |
| Riesz TMLE | 1,480 | 1,480 | 296 |

Every cell was listed available without `only`. Numbers are planned fits.

The longitudinal engine explicitly excludes the three baselines whenever replicates are present. The new listing refinement checks the point-treatment replicate restriction alone.

This also invalidates the unconditional four-fit g-formula alternative when the fixed-dose design additionally carries replicate weights.

**Confidence:** High.

**Smallest fix:** Share the longitudinal replicate-engine predicate and corresponding `baseline_refusal`. Test both BRR variants with a longitudinal control.

### 3. Blocker · X277/X278 — The new exclusion gate passes with fabricated availability

`tests/unit/test_causal_study.py:2193–2208,2303–2356`

**Input.** I replaced the public refinement in memory so that unavailable rows became available with `only="cross_fit=False"`. I also gave the fixed-dose g-formula row this bogus restriction.

The new exclusion tests returned:

```text
fixed passes
case passes
phase passes
```

The loop immediately skips every row carrying `only`. Consequently, the fixed-dose test can lose its four-fit positive control and all its meaningful exclusions together.

There is a second hole. Appending `or strategy='greedy'` to the paired-BRR derivative hint also passed the paired-BRR test. The actual greedy preview refused. `_advertised_plans` recognizes selected substrings and silently ignores the additional alternative.

**Confidence:** High. Both mutations were executed.

**Smallest fix:** Assert the expected availability and `only` states independently for each design. Check the four-fit g-formula outside the conditional loop. Require the advertised-setting translator to consume the entire hint, or compare a structured set of expected configurations.

### 4. Major · X278 — Restricted treatment adjustment contradicts the per-arm OAT recommendation

`src/cleverly/study.py:8089–8096,8143–8154,8599–8621`  
`src/cleverly/estimators/ctmle.py:4598–4604`

**Input.** Adjustment `("u", "v", "S")`, `treatment_adjustment=("u",)`, tested for binary and continuous outcomes, with and without missing outcomes and weights.

- Both conditional-contrast scales advertise per-arm OAT. Every advertised OAT configuration refused.
- A missing-outcome ATE advertises per-arm OAT or an in-sample fit. The OAT alternative refused, including with the advertised bounds.
- The same failures occurred with weights retained.

The engine rejects OAT because its treatment model uses outcome predictions and cannot honor the restricted covariate declaration. A projection has no other collaborative strategy.

**Confidence:** High.

**Smallest fix:** Include the existing treatment-pool incompatibility in public refinement. Exclude collaborative projections on this design. For ordinary missing-outcome targets, retain only the feasible in-sample alternative.

### 5. Major · X278 — Missing treatment is absent from the settings calculation

`src/cleverly/study.py:8063–8159`  
`src/cleverly/estimators/composite.py:510–576`

**Input.** A binary treatment observed only where `D=1`, `treatment_missingness="D"`, 240 rows, 136 missing treatments in the first fixture. I repeated the comparison with clusters, strata, weights and continuous outcomes.

For the binary ATE, TMLE, DR-TMLE and collaborative TMLE were all listed unrestricted. All three default previews refused.

| Configuration | Without clusters | With clusters |
|---|---:|---:|
| TMLE, `cross_fit=False` | 3 | 3 |
| DR-TMLE, `cross_fit=False` | 309 | 309 |
| Greedy C-TMLE, in sample | Refused | Refused |
| Per-arm OAT, in sample | 5 | Refused |
| Derivative C-TMLE, in sample | Refused | Refused |

The continuous-outcome bounds alternative also fails because it leaves cross-fitting enabled. Conditional TMLE has the same missing-treatment restriction.

For clustered missing treatment, the advertised derivative route is impossible, and the only otherwise eligible collaborative strategy refuses clustering.

**Confidence:** High.

**Smallest fix:** Incorporate the composite-indicator restrictions into `_point_settings` and collaborative availability. Require the in-sample route where supported, combining it with zero-based bounds for a continuous log-ratio contrast. Exclude the collaborative method where no strategy remains.

### 6. Major · X278 — Weighted known probabilities lose the DR guard requirement on projections

`src/cleverly/study.py:8238–8245,8579,8623–8634`  
`src/cleverly/estimators/drtmle.py:1789–1795`

**Input.** Nonconstant probability weights, known treatment probabilities 0.5 per arm, `mechanism_law="sample"`, fixed-basis conditional difference contrast.

The binary-outcome listing offered unrestricted DR-TMLE. The continuous-outcome listing offered bounds or `cross_fit=False`. All three configurations refused because the default nonempty guard treats the estimated tilted mechanism as fixed.

I verified that `DRTMLEMethod(guard=())` retained the weights and planned **20 fits** on the binary example.

The projection-specific record replaces the earlier estimated-declaration restriction.

**Confidence:** High.

**Smallest fix:** Apply the estimated-declaration constraint to the projection record too. Advertise `guard=()` with applicable scale settings and explain that it gives ordinary TMLE, or consistently redirect to ordinary TMLE.

### 7. Major · X278 — Continuous log-ratio hints can specify impossible bounds

`src/cleverly/study.py:8086–8100`  
`src/cleverly/effect_modification.py:335–354`  
`docs/user-guide/capabilities.md:244–248`

**Input.** Conditional log ratio, continuous outcome with observed minimum approximately **−0.9883**.

The listing offers `q_bounds=(0, upper)` for TMLE, collaborative TMLE and EP. All three advertised previews raised `DataError` because observed outcomes fall outside those bounds.

Bounds covering the observed negative values instead produce the log-ratio scale refusal. Turning off cross-fitting does not resolve that conflict. EP additionally requires cross-fitting.

The guide gives the necessary support qualification. The listing omits it despite reading the observed minimum while constructing the underlying refusal.

**Confidence:** High.

**Smallest fix:** When observed support already contradicts the mandatory zero lower bound, mark the affected rows unavailable. Give the difference-scale alternative explicitly as a change of estimand.

### 8. Major · X279 — Clustered refusal suggests methods that cannot answer the question

`src/cleverly/estimators/ctmle.py:2121–2131`  
`src/cleverly/study.py:8026–8033`  
`docs/technical-reference/cv-tmle.md:488`

The alternative filters derivative advice using baseline strata and known treatment probabilities alone.

Two counterexamples:

- **Clustered conditional contrast, either scale.** The refusal recommends checking derivative C-TMLE. Derivative refuses because a projection requires per-arm OAT. Per-arm OAT refuses clustering. Ordinary clustered TMLE did plan 20 fits.
- **Clustered continuous-outcome risk ratio.** The refusal offers both ordinary TMLE and derivative C-TMLE. Both refuse the binary-outcome requirement, including in sample. This was also true with missing outcomes.

The missing-treatment example in finding 5 supplies another impossible derivative recommendation.

The replacement correctly retains clusters, but does not establish eligibility for the alternatives. The documentation's qualification about where derivative fits therefore overstates the implementation.

**Confidence:** High.

**Smallest fix:** Condition the recommendations on target, family and composite-indicator eligibility as well as the existing design conditions. Where neither alternative fits, state the actual target restriction without proposing removal of clusters or weights.

### 9. Major · X278/X280 — Public documentation overstates what the record guarantees

`src/cleverly/methods.py:350–359`  
`src/cleverly/study.py:7964–7973`  
`docs/technical-reference/scope-and-refusals.md:35–40`

Three statements need narrower conditions.

- `MethodAvailability.only` says ordinary TMLE can use bounds or turn off cross-fitting for a nonbinary outcome. Missing continuous natural-course means and PAR still require declared bounds in sample. I confirmed that `cross_fit=False` alone refused both, while bounds planned 20 and 30 fits respectively.
- The refusal guide says a blocked method adds the method and target to the condition. The refined public list includes engine exclusions that the admission list does not block. For the paired-BRR adaptive IPTW and sampling exclusions the engine's unprefixed refusal remains possible. The SDR-on-ATE example itself is correct.
- The `available_methods()` docstring's learner-independent `CapabilityError` promise is too broad alongside configuration errors and failures dependent on actual splits. For learned rules with continuous outcomes, the stated default stacked configuration also requires a fixed scale.

**Confidence:** High.

**Smallest fix:** Describe the specific scale exceptions, distinguish functional admission from later engine checks, and restrict the default learned-rule statement to designs meeting its scale requirements.

### 10. Minor · X278 — Refined listing introduces a quadratic PSU-counting path

`src/cleverly/study.py:8122–8130`  
`src/cleverly/learners/crossfit.py:1403–1410`

**Input.** Paired strata with increasing numbers of distinct PSUs.

The extracted layout computes one full-length Boolean scan per stratum. The cost grows with the product of the number of PSUs and strata.

Measured mean time for the layout helper over three calls:

| PSUs | Strata | Time |
|---:|---:|---:|
| 1,000 | 500 | 0.84 ms |
| 2,000 | 1,000 | 2.61 ms |
| 4,000 | 2,000 | 5.06 ms |
| 8,000 | 4,000 | 13.14 ms |
| 16,000 | 8,000 | 39.85 ms |

This calculation already existed for drawing folds. It is newly incurred by listing and summaries. The plan's 100,000-row timing with few distinct PSUs does not address this dimension.

**Confidence:** High on complexity, moderate on practical impact.

**Smallest fix:** Count live groups using grouped counts of their stratum codes, preserving zero-count strata and the existing resolution rule. Test paired layouts with many distinct PSUs.

### 11. Minor · X278/X279 — Shared assertions permit additional incorrect advice

| Location | Lost protection |
|---|---|
| `tests/unit/test_clustered_ctmle_methods.py:47,69` | Exact equality became `startswith`. Arbitrary trailing alternatives now pass. |
| `tests/unit/test_point_targeting_settings.py:213` | Exact equality became substring membership. Incorrect prefixes or suffixes can pass. |
| `tests/unit/test_fold_policy_rules.py:682` | The strategy regex accepts any nonempty strategy name. |
| `tests/unit/_capability_sweep_support.py:4932` | Same arbitrary-strategy acceptance in the shared sweep. |
| `tests/unit/test_group_a_experimental_fits.py:695` | The old actionable-remedy check became a generic prohibition fragment. It no longer checks the alternative. |

The new clustered test checks the greedy name, and the paired-BRR test checks OAT. Existing summary assertions retain the original bounds phrase. These provide partial protection. None restores exact alternatives throughout the affected cases or rejects appended harmful advice universally.

The successful greedy-alternative mutation in finding 3 demonstrates the remaining exposure.

**Confidence:** High.

**Smallest fix:** Pin the complete expected alternatives for these small representative fixtures. Assert the actual requested strategy and explicitly reject advice to discard clusters or weights.

## Checks with no finding

### Moved checks and fit behavior

**No finding.** I compared the source expressions and ran a 256-state Boolean grid, with additional axis substitutions and 192 PSU-mask/fold-count cases.

| Check | Condition verified |
|---|---|
| `_sampling_engine_refusal` | Sampling design present and engine other than ordinary TMLE |
| `_natural_course_needs_bounds` | Nonbinary family and no bounds, within the existing natural-course branch |
| `_missing_off_contract` | Ordinary cross-fitted TMLE with missing outcomes, outside the two supported axes or with an intermediate |
| `_needs_scale` | Cross-fitting, nonbinary family and no bounds |
| `_cluster_refusal` | Cluster declared and strategy other than derivative |
| `_stratified_derivative` | Baseline strata and derivative strategy |
| `_uses_foldwise` | Nonempty guard, cross-fitting and foldwise reduction |
| `_psu_layout` | Same live-group calculation and minimum-stratum fold cap |
| `_needs_hazard` | Engine other than TMLE or survival model other than hazard |

The no-design sampling case is reachable from the new public listing. The fit's `design_refusal` already returns at `two_phase.py:1046` before calling the helper on that state. I found no changed fit behavior from the additional guard.

The adaptive replicate check, missing-outcome DR check and one-step targeting constant also preserve their original conditions.

### Method selection and numerical comparison

**No finding.** I compared 456 old/new preview requests, including invalid overrides, method objects, in-sample settings and controlled direct effects. The observed differences were the intended clustered-refusal wording changes. The two `_listed_methods()` substitutions preserve functional admission before configured engine checks.

The quickstart fit gave identical values on both revisions.

| Quantity | Both revisions |
|---|---:|
| Estimate | 1.512865120968896 |
| Standard error | 0.04636258209326476 |
| Lower limit | 1.4218633155006835 |
| Upper limit | 1.6038941004695642 |

The outcome-tail warning text was unchanged.

### Controlled direct effects of conditional contrasts

**No finding.** All 240 compared requests refused on both revisions, covering both scales, both outcome families, ordinary, clustered and missing-outcome designs, and multiple method-object configurations.

The source establishes the broader result. DR-TMLE checks `data.has_intermediate` at `drtmle.py:1771–1772`. Collaborative TMLE checks it at `ctmle.py:4634–4635`. Neither predicate depends on the contrast scale, guard, reduction, strategy or cross-fitting setting. Earlier refusals remain possible.

The corresponding PR statement is supported.

### Other listing controls

**No finding** on the tested ordinary binary and continuous ATE controls, three-arm controls, baseline strata, ordinary cluster-plus-missing-outcome combinations, ordinary known-probability controls, learned-rule controls, fixed continuous doses without replicates, or the separable-effect fixture.

The fixed-dose fixture retained the four-fit g-formula. The separable fixture required both hazard modeling and one-step targeting and planned 90 fits. The paired-BRR collaborative derivative planned two fits, and its unpaired counterpart planned ten.

### Listing side effects

**No finding** for learner training, planning, fold drawing, warning emission or random-state consumption on the exercised listings.

Profiling observed no calls to the monitored training, planning, partition or random-generator construction functions. Fifty calls on each of four representative fixtures produced zero warnings and left the checked Python and NumPy random states unchanged. The ordinary paired-BRR fixture averaged approximately 0.09 ms per listing.

The distinct-PSU scaling exception is finding 10.

### Regression sensitivity

**No finding** for complete removal of the principal changes. I ran the new fixed, phase, case, paired-BRR, unpaired-BRR, separable, continuous plain, missing and clustered catalog test functions against both implementations. All nine passed on HEAD and failed on the base implementation.

The new split-plan and continuous-survival checks likewise passed on HEAD and failed against the base. The continuous-survival result supplied the expected 12-row curve.

The partial-mutation and shared-assertion weaknesses remain as reported above.

### X248, X249, X254, X256 and documentation waivers

**No finding** on the following checks:

- The quickstart assessment reported eight checks run and nine not run. The extended example reported thirteen run and four not run. The separate calibration call returned `LearnerAssessment`.
- The short question summary has `method` and `name`. The full summary adds the refusal section. The availability summary has `method`, `fits`, `name` and the settings indicator.
- Split-plan unchanged replay, partial reordering, added covariate, deliberate unbinding and the separate row-count check behaved as intended.
- The delegated general overload and implementation include `ContinuousSurvivalResult`. The existing mediation branch is documented.
- The changed notebook sources and inspected numerical text outputs showed no changed reported estimates. The refreshed notes reflect the new listing for their illustrated designs.

I reviewed all 15 `Docs-waiver` reasons in `rows/X248/pr-body.md:23–37`. **No finding** on their narrow claims about unchanged estimator rules, learner assignment, identification, declarations, provenance and fitting arguments. The sampling and replicate listing defects concern the broader release-note claims, independently of those waivers.

## What I could not check

- I did not run a full suite, study, full notebook regeneration, Sphinx build or static type-checking pass.
- I did not establish numerical identity for every estimator and every supported option. The numerical comparison was a small-data control, supplemented by source and preview comparisons.
- I inspected notebook output changes without establishing pixel-level equivalence of regenerated figures.
- The unavailable-method checks were finite configuration probes plus source inspection. Native optional-backend coverage was incomplete because `pyarrow` and `polars` were unavailable.
- The initial shell exited during the large plans checkout, which cleared its private `/dev/shm`. I recovered using one replacement shell and sparse plans checkout. Both final commits were verified. All review files and locally installed dependencies were confined to the replacement clone. No tracked files were changed or pushed.

## Commands and tools used

Only the shell execution and persistent-shell input tools were used. No browser, app, connector or `gh` was used.

The following is the command inventory, grouping repeated invocations and file-selection arguments. The Python scripts were temporary review probes created inside the clone using shell heredocs.

**Shell and repository setup**

```bash
bash --noprofile --norc
set +o history
git clone --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-tmle.git /dev/shm/tmle
cd /dev/shm/tmle
git sparse-checkout set --no-cone '/*' '!/tests/canonical/*'
git checkout --detach f78182cfb35896508b5b899075c37e23bf4d491b
git clone --filter=blob:none https://github.com/esbraun/cleverly-beta-plans.git /dev/shm/plans
git -C /dev/shm/plans checkout --detach f059b507893f
pwd
df -h /dev/shm
ls
ls /dev/shm
which rg
which pip
python -V
```

**Recovery and verification**

```bash
exec bash --noprofile --norc
git clone -q --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-tmle.git /dev/shm/tmle &
git clone -q --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-beta-plans.git /dev/shm/plans &
wait 858
wait 859
git checkout -q --detach f78182cfb35896508b5b899075c37e23bf4d491b
git -C /dev/shm/plans sparse-checkout set --no-cone '/rows/X248/*.md' /rows/X{249,254,256,277,278,279,280}/scope.md
git -C /dev/shm/plans checkout -q --detach f059b507893f
git rev-parse HEAD
git -C /dev/shm/plans rev-parse HEAD
git status --short --untracked-files=no
jobs
```

**Environment and dependencies**

```bash
export GIT_PAGER=cat PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export PYTHONPATH=src TMPDIR=$PWD
export PYTHONPATH=src:deps:tests/unit
python -c 'import numpy,pandas,sklearn'
python -c 'import cleverly'
python -c 'import sklearn,cleverly; print(sklearn.__version__)'
pip install --disable-pip-version-check --no-cache-dir --no-deps -t deps narwhals cloudpickle
python -m pip install --disable-pip-version-check --no-cache-dir --no-deps -t deps narwhals cloudpickle
python -m pip install --disable-pip-version-check --no-cache-dir -t deps pytest
python -c "import test_causal_study as a; print(a._catalog_effect('pair').planned_fits())"
python -c "import test_causal_study as a; print(a._catalog_effect('pair').planned_fits().total_fits)"
```

**Diff, plan, source and output inspection**

```bash
b=635c98ffc23b9135c66fe872369c187714257e89
p=/dev/shm/plans/rows
s=src/cleverly
t=tests/unit
q=docs/getting-started/quickstart.md
git diff --stat $b HEAD
git diff --name-only $b HEAD -- src
git diff --numstat $b HEAD -- src
git diff --check $b HEAD
d(){ git diff -U0 $b HEAD -- "$@"; }
d src/cleverly/study.py
d src ':!src/cleverly/study.py'
d tests/unit/test_causal_study.py
d tests ':!tests/unit/test_causal_study.py'
d docs/'*.md'
d docs/technical-reference/'*.md'
d docs/examples
git diff -U0 $b HEAD -- docs/technical-reference/scope-and-refusals.md
cat $p/X248/pr-body.md
cat $p/X248/batch-e-plan.md
wc -l $p/X*/scope.md
mkdir old
cp -r src/cleverly old/
for f in $(git diff --name-only $b HEAD -- src); do git show $b:$f >old/${f#src/}; done
```

Repeated read and extraction commands used `cat`, `head`, `tail`, `sed -n`, `sed -i`, `rg`, `grep`, `cut`, `awk`, `nl -ba`, `wc -l`, `diff`, `echo` and shell `for` loops over the named plans, changed files, related guards, fixtures, documentation, notebook outputs and probe logs. Notebook comparisons used inline Python with `json`, `subprocess`, `difflib`, `git diff --name-only` and `git show`.

**Small-data scripts and test probes**

```bash
sed -n '1,85p;2112,$p' tests/unit/test_causal_study.py >fixtures.py
timeout 55 python -u probe.py
timeout 55 python -u extra.py
timeout 50 python extra.py
timeout 40 python extra.py
timeout 40 python miss.py
timeout 55 python compare.py
PYTHONPATH=old:deps timeout 55 python compare.py
timeout 45 python details.py
timeout 50 python gates.py
PYTHONPATH=old:deps timeout 50 python gates.py
timeout 40 python curve.py
PYTHONPATH=old:deps timeout 35 python curve.py
timeout 30 python split.py
PYTHONPATH=old:deps timeout 30 python split.py
timeout 50 python quick.py
timeout 45 python long.py
timeout 35 python truth.py
timeout 35 python mutate.py
timeout 35 python mutation2.py
timeout 40 python perf.py
timeout 35 python fit.py
PYTHONPATH=old:deps timeout 35 python fit.py
timeout 35 python examine.py
diff old.log new.log
diff f0 f1
```

Additional inline `python -` probes inspected family refusals, default listings and notebook output differences. Scripts were assembled with `cat >… <<'PY'`, `sed` extraction and shell redirection, with background execution for independent short probes.
