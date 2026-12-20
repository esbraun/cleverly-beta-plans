# External follow-up audit findings

- Auditor: Codex (GPT-6), C journey follow-through
- Date: 2026-12-20
- cleverly-tmle commit: `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`
- PyPI version checked: none in this run. The [worker](runs/wave-journey-checks.txt) used source version 0.2.11.
- Machine: GCP, Debian 12 x86_64, eight vCPUs, 31 GiB visible, Python 3.13.18, NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1, one native thread.
- Time spent: 36.85 s across five probes plus source review and adjudication.

## Summary

No changed numerical answer surfaced in the measured save/load comparisons. Four named sequential refits reproduced their direct counterparts exactly. One new-customer action control failed because reversing the five predictions left every fold's decisions unchanged. That part remains inconclusive. Three reporting issues merit review. Two affect what users learn about missing-outcome intervals, and one affects how they describe a longitudinal refutation.

| id | severity | confidence | lens | area | title |
| --- | --- | --- | --- | --- | --- |
| C-114 | S3 | confirmed | seam | DOCS | The public tilt docstring still says every nonzero tilt reuses the original spread |
| C-115 | S3 | confirmed | seam | SENS | An exported tilt interval loses its descriptive qualification |
| C-116 | S4 | confirmed | seam | REFUTE | The longitudinal noise summary omits the added visit columns |

These IDs and severities are provisional. See the [brief](briefs/C-journey.md), [preflight](reviews/C-journey-preflight.md) and [comparison helper](probes/C/journey_common.py). The source-only worker ran `bash briefs/short.sh journey-checks 3f869ddefe99bc5fa777f65eea611cda48cf7997`. The coordinator deposited all five outputs through `26135bd76d9`. This review used the deposited records and the pinned source. No replacement run.

| Records | Seed | n | Lines | Attempts including nested calls | Checks | Failed controls | Time |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Hospital](runs/C/journey-hospital.jsonl) | 48001 | 3,600 | 44 | 6 | 32 | 0 | [6.32 s](runs/C/journey-hospital.time) |
| [Uplift](runs/C/journey-uplift.jsonl) | 48002 | 1,500 | 53 | 10 | 38 | 1 | [6.44 s](runs/C/journey-uplift.time) |
| [Visits](runs/C/journey-visits.jsonl) | 48004 | 1,800 | 41 | 8 | 31 | 0 | [8.30 s](runs/C/journey-visits.time) |
| [Event](runs/C/journey-event.jsonl) | 48005 | 1,800 | 93 | 19 | 72 | 0 | [9.10 s](runs/C/journey-event.time) |
| [Dose](runs/C/journey-dose.jsonl) | 48006 | 1,800 | 94 | 6 | 86 | 0 | [6.69 s](runs/C/journey-dose.time) |

All five statuses were zero, all stderr files empty, and each revision, plan and end record accounted for. The 325 lines include 49 attempts, ten expected exceptions and 259 checks. The 77 numerical comparisons requiring a difference include 76 that separated. All recorded attempt warning lists and both sequential refit warning lists were empty. No unexpected traceback, nonfinite comparison or missing planned case surfaced. The helper checks shape and finiteness before equality and compares exact numeric values after conversion to float. These checks cannot establish dtype identity or the absence of unrecorded metadata changes. Only the calls inside the warning contexts are covered.

## Findings

### C-114: The public tilt docstring still says every nonzero tilt reuses the original spread

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** `cleverly.sensitivity.missingness_tilt` and the result's `sensitivity.missingness` facade
- **Location:** `src/cleverly/sensitivity/missingness.py:52–64,523–530,758–780`, `src/cleverly/assessment.py:8233–8251`, `docs/api/sensitivity-validation.md:49` under Sensitivity.

**What is wrong.** The [public function](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/sensitivity/missingness.py#L523-L530) says “At ``gamma != 0`` every parameter reports its spread under ``plugin_std_err``” and describes the original spread centered on the tilted point. This fails for the ordinary TMLE arm contrast in the hospital check.

**Why it is wrong.** The [user guide, When outcomes are missing](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/sensitivity.md#L454-L483) distinguishes independently targeted intervals from diagnostic spreads. The [targeted branch](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/sensitivity/missingness.py#L758-L780) writes `"std_err": tilted.std_error` and the tilted interval. Whether a study licenses that interval is a separate question.

**Reproduction.** Run `python -u -B -I probes/C/journey_hospital.py "$root"` from the audit directory with the pinned library installed and `root` its checkout. The [seeded fixture](probes/C/journey_hospital.py) primes 0 versus 1 before saving and then asks for 2 versus 1. The same setup in an ordinary Python session is

```python
from probes.C.journey_hospital import np, pd, cl, loaded, LogisticRegression
n, g = 3600, np.random.default_rng(48001)
site, x, a = g.integers(90, size=n), g.uniform(-1, 1, n), g.integers(3, size=n)
m = g.binomial(1, .59 + .13*a - .12*x)
y = g.binomial(1, .15 + .1*a + .08*x)
df = pd.DataFrame(dict(site=site, w=(1+(site%4)/3)*(1+.6*x), x=x, a=a, m=m,
                       y=np.where(m, y, np.nan)), index=55+g.permutation(n))
design = cl.PointTreatment(treatment="a", outcome="y", adjustment=("x",),
                           cluster="site", missingness="m", weights="w")
model = LogisticRegression(max_iter=500)
r = cl.CausalStudy(df, design=design).identify(cl.ATE(reference=1)).estimate(
    outcome_learner=model, treatment_learner=model, missingness_learner=model,
    random_state=48001, cross_fit=False, g_bounds=(.001, .999), nuisance_bound=.001, n_jobs=1)
r.sensitivity.elements(estimand="ate[0.0 vs 1.0]", nu2_estimator="plugin")
b = loaded(r)
b.sensitivity.elements(estimand="ate[2.0 vs 1.0]", nu2_estimator="plugin")
t = b.sensitivity.missingness(estimands=("ate[2.0 vs 1.0]",), gamma=(0., .7),
                              arm_gamma={0: 0., 1: 0., 2: 1.})
print(t.descriptive, t.to_frame().to_dict("records"))
```

[Loaded and live](runs/C/journey-hospital.jsonl#L36-L40) agree. The gamma-zero SE is 0.024341515. Following the function docstring would predict that same value under `plugin_std_err` at .7. Instead the row reports `std_err=0.023967378` with `ci_lower=0.064634947` and `ci_upper=0.158861671`. The opposite direction gives SE 0.024234162. There are no `plugin_` fields.

**Impact.** An analyst following the API reference can look for absent columns or mistake a re-estimated spread for a fixed diagnostic. The observed numbers do not show the earlier numerical defect.

**Suggested fix.** Mirror the module's distinction between targeted intervals, descriptive coverage status and diagnostic plug-in spread in the function docstring.

**Related.** [CDR-001](../codex-deep-review-triage.md#L14) changed the implementation in two stages. This text still describes the interim behavior.

---

### C-115: An exported tilt interval loses its descriptive qualification

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SENS
- **Component:** `MissingnessTilt.to_frame()`
- **Location:** `src/cleverly/sensitivity/missingness.py:576–601,815–836`, `src/cleverly/sensitivity/_objects.py:143–155,521–524`, `src/cleverly/sensitivity/_summaries.py:1354–1357`.

**What is wrong.** The hospital tilt marks the selected contrast descriptive off zero. The exported table includes its interval without this qualification. Live and loaded results lose the same information at export.

**Why it is wrong.** The [evidence page](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/missingness-tilt.md#L177-L181) requires two arms. The [object](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/sensitivity/_objects.py#L521-L524) defines descriptive as “the estimands whose interval off ``gamma = 0`` no validation study licenses.” The summary reads this property. The frame uses `return emit_frame(self._payload(), backend=self.backend)`, which emits only stored row fields. The guide describes the summary and figure caveat correctly. The seam is the handoff of the same limits through a table.

**Reproduction.** Use C-114's command and fixture. [Lines 36–40](runs/C/journey-hospital.jsonl#L36-L40) give the two sides of the comparison.

```python
print(t.descriptive)
print(list(t.to_frame()))
```

The recorded property lists `ate[2.0 vs 1.0]`. The record keys are `gamma`, `estimand`, `psi`, `std_err`, `ci_lower`, `ci_upper`, `is_mar` and the three arm gammas. The .7 row should carry the descriptive qualification beside its bounds. `is_mar=False` says the assumption changed. It does not say whether coverage was measured.

**Impact.** A recipient of the table alone can read the interval as having the same validation as a measured tilt. No row explicitly claims calibrated coverage. The object retains the caveat.

**Suggested fix.** Export an interval-status field separating the original fit, licensed or descriptive targeted tilts, and diagnostic spreads. Derive it from the row and the existing reading.

**Related.** CDR-001 concerns interval computation. EFA-022 has an analogous loss in a separate dose-response exporter.

---

### C-116: The longitudinal noise summary omits the added visit columns

- **Severity:** S4
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** REFUTE
- **Component:** `random_common_cause` with `noise_nodes=True`
- **Location:** `src/cleverly/_summary/vocabulary.py:1041,1062–1065`, `src/cleverly/validation/_refute_summary.py:93–104,127–136`, `src/cleverly/validation/refute.py:5103–5136,6010–6024,6505–6508,7266–7284,7310–7321`.

**What is wrong.** The SDR and MSM summaries both say “cleverly adds a column of pure noise to the adjustment set.” The actual perturbation adds one baseline column and a column before each of two decisions. Neither summary identifies the selected option.

**Why it is wrong.** [Longitudinal refutation](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/validation-methods.md#L4916-L4920) distinguishes the two perturbations. The [refit](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/validation/refute.py#L6010-L6024) draws the extra matrix with `rng.normal(size=(data.n, data.n_times))`. The report's generic purpose is keyed by test name and the noise record carries no node option.

**Reproduction.** Run `python -u -B -I probes/C/journey_visits.py "$root"`. The shortened [fixture](probes/C/journey_visits.py) comparison from the audit directory is

```python
from probes.C.journey_visits import fit, loaded, np, N, NOISE
r = loaded(fit(False))
name = "ey_regimen[both]"
report = r.diagnostics.refute(estimand=name, tests=("random_common_cause",),
    n_replicates=2, noise_nodes=True, random_state=NOISE)
g = np.random.default_rng(NOISE)
u, nodes = g.normal(size=N), g.normal(size=(N, 2))
print(report.summary(), report.tests[0].values[0])
print(fit(False, (u, nodes))[name].psi, fit(False, u)[name].psi)
```

[SDR](runs/C/journey-visits.jsonl#L14-L20) gives 0.483987164 for both the first reported draw and the three-column refit. One column gives 0.483501958. [MSM](runs/C/journey-visits.jsonl#L33-L38) gives 0.124838996 versus 0.124853449. Expect the note to identify both the baseline and per-visit columns.

**Impact.** A reader reproducing the test from the note can choose the default perturbation and obtain different values. The result correctly gives no verdict.

**Suggested fix.** Preserve the node option on the test and select a purpose sentence that describes both additions.

**Related.** X174-F1 concerned checkpointing. EFA-082 concerns placebo interpretation. Neither addresses the noise summary.

---

## Journey reports

### B1 hospital

[Three-arm check](runs/C/journey-hospital.jsonl#L2-L35). There were 2,587 observed outcomes. The treatment and response probabilities stayed within bounds, and both 3,600 × 3 arrays survived loading exactly. The initial and changed aliases returned experimental effects −0.091866 and +0.080057. Both representers matched the observation mask times the signed arm indicators divided by their treatment and observation probabilities. The weighted second moments agreed within 1.8×10⁻¹⁵. For the changed alias the value was 7.993679 versus 7.870682 without weighting and 11.579889 using only observed rows. Dropping the observation factor, dropping the mask or switching arms changed the row values by up to 2.132, 5.148 and 7.588 respectively. Bare `ate` refused and named both choices.

The positive tilt matched across save/load. Tilting arm 2 down and up moved the point from 0.080057 to 0.052655 and 0.111748 respectively. The zero row takes the parent directly. This verifies routing and direction only. Preserve the descriptive caveat with the interval under C-115 and use the guide's distinction under C-114.

### B2 uplift

[Curves](runs/C/journey-uplift.jsonl#L1-L39). Both experimental fits preserved their coefficients, basis and new-row order. Reversal changed the unaligned comparisons by up to 1.2493 for EP and 1.0933 for TMLE. Both refused x = 2.01 outside [0, 2]. EP retained the three-cosine sieve, matched the width-13 calculation and the rebuilt EP fit, and refused an interval with projection advice. Its model had no covariance or band. The TMLE projection retained covariance −0.02122588 between intercept and slope. New-row SEs agreed within 2.8×10⁻¹⁷. Removing the covariance changed one SE by 0.16827. All four band centers and limits survived loading exactly. Widths agreed within 3.4×10⁻¹⁶ with the stored critical value 2.41947. Using one SE as half-width changed a width by 0.45396. The summary explicitly cautioned that this band's coverage was unmeasured.

**Failed control.** [Lines 40–53](runs/C/journey-uplift.jsonl#L40-L53) show matching new-row scores and decisions, but `new actions shuffled` has maximum difference **zero**. The three sequences were `20002`, `20002` and `20202`. Each is unchanged by reversal. The planned control cannot establish correct alignment of these five decisions under reversal. It remains failed.

**Supplementary check after inspection.** From [the deposited arrays](runs/C/journey-uplift.jsonl#L43), exchanging only the first two customers gives `02002`, `02002` and `02202`. Six of fifteen positions would differ, with maximum absolute code difference two. This is arithmetic on recorded decisions. No new prediction or shuffled model call ran, and this comparison does not replace the prescribed control.

All 4,500 decisions across the original rows and three folds and the 1,500 held-out selections matched. Resampled positions with a duplicate matched, and cycling the arm codes separated. Unchanged frozen replay succeeded and changed covariates gave a row-position refusal, a variant of X161-F5. These are fold-specific decisions. The third customer illustrates fold disagreement. No single deployable policy, CatBoost comparison or ranking conclusion follows.

### B4 visits

[SDR](runs/C/journey-visits.jsonl#L2-L22) and [identity MSM](runs/C/journey-visits.jsonl#L23-L41) preserved tables and selected covariance matrices. Both read experimental. The SDR both-minus-none difference was 0.252813 and its ratio 2.081357. The MSM fitted value at duration two was 0.506990. Reversing the two selected keys gave −0.252813 and 0.634813. Influence combinations and the SDR log-ratio curve matched exactly. Variance errors were below 3.3×10⁻¹⁹. The working-model coefficient ratio correctly refused with advice to use a contrast. [CapabilityError inherits ValueError](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/exceptions.py#L147), consistent with the broader documented exception.

Both reports kept the requested alias, original value, seed 48304 and descriptive L0 reading. Both point and plug-in spread matched each of two direct refits per method exactly. Wrong alias, unperturbed and baseline-only alternatives separated for both. Replacing SDR by TMLE changed the first point by 0.00008905. The numbers support the per-visit route despite C-116. The custom MSM function reports a projected level under the default `difference` scale. The same metadata issue appears for the event-free functions below and is adjacent to EFA-084. No additional plot or new cause is claimed.

### B5 event

[Competing causes](runs/C/journey-event.jsonl#L1-L61) and [collapsed event](runs/C/journey-event.jsonl#L62-L93) used distinct times 2 and 4. The grid fit requested means to expose the levels needed by the ratios. These calls do not settle EFA-009's contrast-only advice or EFA-014's close-time collision.

| Route | Relapse RR at 2 | Relapse RR at 4 | Death RR at 4 | Treated event-free at 4 | Collapsed risk RR at 4 | Collapsed survival RR at 4 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Exact times | 0.331112 | 0.367774 | 1.532842 | 0.496687 | 0.680861 | 1.902004 |
| Grid | 0.329617 | 0.366543 | 1.534321 | 0.497196 | 0.680269 | 1.905878 |

The ten ratios matched their respective named-level calculations within 2.3×10⁻¹⁶. The log curves matched and the opposite signs, reciprocals, changed times, causes and views separated. All derived tables retained experimental labels. Both competing fits refused to call a single complement survival. The exact-time route also refused a cross-cause ratio. Subtracting both incidences and their influence curves worked on each route. Ignoring death instead gave 0.801538 and 0.801863. The separately collapsed fits answer their own questions. No comparison assumes identical estimators across routes.

### B6 dose

[Shift](runs/C/journey-dose.jsonl#L1-L60). Classifier and explicit density fits gave experimental differences 0.041077 and 0.045300. Each matched its own mean targeted probability difference within 3.5×10⁻¹⁷. Initial and targeted probabilities, assigned doses and both ratio arrays survived exactly. For the 537 held rows both policy predictions agreed at each stage. Clamping, swapping policies and substituting the other evaluation dose separated. The density fit retained all 16 columns of bin probabilities. Evaluations at 5−A matched after load and differed from the original-dose evaluations. Both minimum denominators exceeded 0.15. Both assigned ratios and the observed ratio matched the calculation from the live density. Removing the held branch changed the ratio by one to floating-point precision. Classifier odds were checked for persistence only.

[Dose curve](runs/C/journey-dose.jsonl#L61-L94). All six queries matched their keys, estimates, point labels, influence curves and stored band limits. Choosing the other bandwidth changed a curve by at least 1.040 in maximum absolute difference. Bandwidth 0.81 refused with the documented KeyError. Each point said supported. EFA-021 through EFA-023 still govern how to read the band. Nothing here establishes simultaneous coverage.

## Coverage

This extends the [earlier comparisons](C-postfit-results.md#interrupted-panel-comparison-and-remaining-gaps) on one sample per journey. The results do not measure repeated-sampling validity, refutation power, package migration, larger cohorts, dynamic-rule evaluation on new histories or longer censored panels. The tilt and band comparisons reuse fitted inputs and the band's critical value. They do not validate the underlying solver or calibration independently.
