# Workstream A · Narration and return contracts on both installations

- Auditor: Codex, GPT-6, 20 December 2026
- Library: `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` and isolated PyPI `cleverly[all]` 0.2.11
- [Frozen brief](briefs/A-narration.md), [preflight](reviews/A-narration-preflight.md) and [probe](probes/A/narration.py) at plans `0868d5957ef4f8e1bd2f5b102cb09f38ad287471`
- Deposits: [environment](runs/wave-a-narration.txt) at `f8daeba6688`, [source](runs/A-narration/source.jsonl) at `6280b30ed15`, [wheel](runs/A-narration/wheel.jsonl) at `c247bfebd8e99555eef804766ed3afd66df5510d`
- Machine: GCP, Debian 12 x86-64, eight vCPUs, 31 GiB reported. Both interpreters reported Python 3.13.18, NumPy 2.5.5, SciPy 1.18.1, pandas 3.1.2, scikit-learn 1.10.0 and six thread settings at one.
- Time: [source](runs/A-narration/source.time) 6.58 s, 358,532 KiB maximum RSS and [wheel](runs/A-narration/wheel.time) 6.03 s, 257,664 KiB, excluding setup and review.

## Summary

Both installations reproduce the Riesz targeting error and omit the actual continuous survival result from the identified-effect return annotation. The quickstart's symmetric interval count is one hit low on the cited study rows. These are three distinct reporting or interface issues. The fixed calls also confirm EFA-065 through EFA-067. The source and wheel agree on the measured behavior despite different bytes in two modules. A separate reading of those differences identifies a possible additional guide-to-wheel problem with runtime settings. No study was regenerated and no estimate or coverage rule was retested.

| id | severity | confidence | lens | area | title |
| --- | --- | --- | --- | --- | --- |
| A-104 | S3 | confirmed | seam | DOCS | The documented targeting group causes an untyped Riesz planning error |
| A-107 | S3 | likely | seam | DOCS | The guide offers runtime settings that the wheel explicitly rejects |
| A-105 | S4 | confirmed | seam | RESULT | The identified-effect return annotation still omits the exact-time result |
| A-106 | S4 | confirmed | seam | DOCS | The quickstart understates symmetric interval coverage by one saved case |

## Execution and identity

The released command was `bash briefs/short.sh a-narration 0868d5957ef4f8e1bd2f5b102cb09f38ad287471`. The dispatcher ran the following from the audit directory, once per interpreter, with `kind` equal to source or wheel and `root` the pinned checkout. The snippets below document that run. They do not request another execution.

```bash
"$py" -u -B -I probes/A/narration.py "$kind" 0868d5957ef4f8e1bd2f5b102cb09f38ad287471 "$root"
```

Both statuses are zero, both stderr files empty. Source has 16 lines and wheel 15, including identity and end. All 14 source and 13 wheel case records report unchanged input and empty warning lists. The end records contain no harness errors. The probe specifically allows the generic Riesz exception and typed trial refusal into the transcript, and records accessor refusals as data. Exit zero alone would miss A-104 through A-106.

The seed was 72113031. The 1,040-row input had SHA-256 `22ce743091f0171276b389b92ac19fea3eb165ac59759e2a3df1a124f3a6ea1d` on both. Flipping the first response gave `94056dd5b8ed810f1ce1b5b1879c17a4fda7c4473f8cd463556e947f8b57b029` on both. Each case started from a separate copy with the original digest. This covers values, index and order in the CSV serialization. It has limited sensitivity to dtype-only changes.

Line 1 in each transcript identifies the intended import root. The three source module digests match the pinned Git blobs and the three wheel digests match the separately installed 0.2.11 wheel files. The hashes below are prefixes of those in the identity records.

| Module | Source | Wheel | Consequence |
| --- | --- | --- | --- |
| study.py | cf5e7f9c1357 | 2910341c9167 | Changes include original frame retention and scoring. The return omission is present on both. |
| methods.py | ee0363eecec0 | 040212e6a232 | Runtime budgets, trial jobs and refusal messages differ. See A-107. |
| riesz/adapters.py | b7138b1abd20 | b7138b1abd20 | The failing submodel read is identical. |

The file differences prevent any general claim that the builds are identical. Both sets of outputs independently establish the particular observed behaviors below. The files compared locally were verified by digest, without importing either installation.

## Controls and existing findings

References in the first column give source / wheel line numbers.

| Cases | Observed in both installations | Verdict |
| --- | --- | --- |
| saved, 3 / 2 | All eight archived checks were true. The stale count, missing learner role, old endpoint, experimental substitution and interchanged ranges each returned false. | Confirms EFA-065 for the default assessment only, 8 run and 9 skipped. Also corroborates EFA-013. |
| defaults, 4 / 3 | All 37 fields matched the seven tables in `docs/user-guide/settings.md:173–264` (14 collaborative, 9 DR, 2 adaptive IPTW, 4 trial, 2 EP, 1 IPW, 5 g-formula). Trial has five outer folds versus ten for ordinary TMLE. Sequential IPW, g-computation and parametric g-formula disable cross-fitting. TMLE enables it. | Matches lines 270–273. The contrasting defaults distinguish inheritance from overrides. Riesz separately uses DirectRiesz and RieszTargeting. |
| question, 5 / 4 | Assignment printed nothing and returned IdentifiedEffect. Its summary returned Summary with keyword-only detail defaulting to short. Binding full worked and an unknown keyword failed. For the continuous variant the full question gave names and a note. Only the availability table gave “yes, see note” for tmle, collaborative_tmle and drtmle. | Confirms EFA-066. The bounds or in-sample option remains visible. |
| trial_default, trial_named, trial_tmle, 6–8 / 5–7 | Omission and explicit atmle both returned PlannedFits, 75 fits, 1,350 candidate fits, five outer folds and an ATMLE working-model penalty path count of ten. Explicit tmle raised CapabilityError naming TrialATE and directing the caller to atmle. | Confirms EFA-067 on both installations. This was a planning check only. |
| riesz_native, riesz_keyword, riesz_generic, 9–11 / 8–10 | Native and keyword controls both returned 730 top-level fits, 180 candidate fits, ten outer folds, one repeat and two arms. Generic targeting alone raised AttributeError. | A-104. Equal plan counts do not show how many iterations a fit would use. |
| survival, 12 / 11 | The result was ContinuousSurvivalResult. Its curve had 12 rows. The two annotation membership checks returned true then false. | A-105. |
| greedy, derivative, adaptive, 13–15 / 12–14 | Three TMLEResult objects each yielded an ate ParameterEstimate. See below. | Observed ordinary and withheld inference align with the method guide for these inputs. |

The archived source and wheel digests match the actual pushed LF blobs at the release revision. The source blob `d63f063d700e7b851e44b0927ddef8c32ba6303e` hashes to `5ce6bcd9f7cf584429c177c6bca416a02353c3be614a3c052a2486a51e224c76`. The wheel blob `82192f08ba4d907d0a3ce7c100eda7fb1c845e49` hashes to `7bfe7a3a0e852eef02e9ee1f1434ccca9081bc4f7a2f137d52e5b5eb7c3320dd`. The Windows working copies use CRLF. The probe separately read each archived README and quickstart at lines 5 and 9. No archived rows or published answers fed the new fits.

### What a reader can export

| Method | ATE | Status and support | Accessors and export |
| --- | ---: | --- | --- |
| Greedy collaborative TMLE | .103595 | working_mechanism_plugin, experimental | Diagnostic SE .030807 and diagnostic interval [.042832, .163330] |
| Derivative collaborative TMLE | .102733 | influence_curve, supported | SE .030017, CI [.043393, .161120], p .000741 |
| Adaptive IPTW, estimated mechanism | .102736 | estimated_mechanism_plugin, supported | Diagnostic SE .031008 and diagnostic interval [.041961, .163510] |

For both diagnostic rows each of `ci`, `std_error` and `pvalue` raised a named CapabilityError. Exports had `inference` and the three plug-in fields in place of ordinary inference fields. The adaptive label therefore does not by itself authorize reporting a CI. The derivative fit supplied all three accessors and ordinary export columns. Its CTMLEDerivativeFit stored ten (.031, .013) pairs and printed them against indices 1 through 10 in order. Replacing .031 with .013 left zero matching rows. The guide uses (.02, .01), so copying that table could not satisfy the check. See `docs/user-guide/methods-learners.md:73–79,113–126,215–242`, `src/cleverly/estimators/base.py:1497–1506` and `src/cleverly/inference/influence.py:2518–2602`. This checks reported fields and controls, without assessing statistical validity.

## Findings

For A-104 and A-105, this is the common seeded input from [fresh()](probes/A/narration.py). Both examples use independent copies.

```python
import random
import pandas as pd
import cleverly as c

seed = 72113031
rng = random.Random(seed)
rows = []
for i in range(1040):
    u, v = rng.randrange(-3, 4), rng.randrange(-2, 3)
    a = int(rng.randrange(100) < 49 + 5*u - 4*v)
    y = int(rng.randrange(100) < 37 + 12*a + 4*u + 3*v)
    k = rng.randrange(10)
    rows.append((u, v, a, y, i % 2, 3+k if k < 3 else 8,
                 1 + int(rng.randrange(4) == 0) if k < 3 else 0))
df = pd.DataFrame(rows, columns=["u","v","offer","response","trial","day","code"])
```

### A-104: The documented targeting group causes an untyped Riesz planning error

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** RieszTMLEMethod, Targeting and IdentifiedEffect.planned_fits
- **Location:** [Settings reference, Method options](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/settings.md#L166-L171), lines 7–24,107,168–171, `src/cleverly/methods.py:3958–3963,4083–4084,4119–4172`, `src/cleverly/study.py:8937,8978–8981`, `src/cleverly/riesz/adapters.py:474`.

**What is wrong.** “Each method object takes the five groups above” includes Targeting. A reader moving max_iter from a keyword to that group gets a raw exception during cost planning.

**Why it is wrong.** The Riesz method actually declares `targeting: RieszTargeting = RieszTargeting()`. Construction accepts the generic group. The configuration check then reads `method.targeting.submodel`, which that object lacks. The specialized type is visible in the API, so the issue is misleading general instructions and an unhandled configuration error on a plausible input.

**Reproduction.** The released probe uses the following three requests on the same binary ATE.

```python
e = c.CausalStudy(df.copy(), design=c.PointTreatment(
    outcome="response", treatment="offer", adjustment=("u","v"))).identify(c.ATE(reference=0))
for kw in (dict(method=c.RieszTMLEMethod(targeting=c.RieszTargeting(max_iter=23))),
           dict(method="riesz_tmle", max_iter=23),
           dict(method=c.RieszTMLEMethod(targeting=c.Targeting(max_iter=23)))):
    print(e.planned_fits(random_state=seed, **kw))
```

The first two plans agreed on both installations. The third raised `AttributeError: 'Targeting' object has no attribute 'submodel'` outside CleverlyError. A grouped call should either work as advertised or refuse by name with the correct group.

**Impact.** The user cannot obtain a budget through this configuration. Code handling library refusals misses the exception. No wrong estimate was returned.

**Suggested fix.** Document RieszTargeting and representer in the settings guide and reject an incompatible group at construction with a named MethodConfigurationError.

**Related.** X147-F7 concerns the alpha name. EFA-007 concerns the Riesz evidence label.

---

### A-105: The identified-effect return annotation still omits the exact-time result

- **Severity:** S4
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** RESULT
- **Component:** IdentifiedEffect.estimate
- **Location:** `src/cleverly/study.py:7320–7338,7359–7365,8780–8799,8810–8815,8857–8860,9513–9524`, [API results](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/api/results-assessment.md#L53-L65).

**What is wrong.** The identified-effect overload, implementation signature and Returns section omit the exact-time result that the method returns. The direct study route's signature includes the class.

**Why it is wrong.** The method explicitly executes `return self._estimate_continuous(normalized)`. The API reference describes the distinct curve surface. The same Returns paragraph omits MediationResult, which is present in the implementation annotation and branch. The mediation observation is from source alone.

**Reproduction.** Use the common input with two event causes and two horizons.

```python
import inspect
design = c.TimeToEvent(time="day", event="code", treatment="offer", baseline=("u","v"),
                       grid="continuous", causes={1:"primary", 2:"other"})
e = c.CausalStudy(df.copy(), design=design).identify(c.RegimeContrast(
    {"active":1, "usual":0}, reference="usual", horizons=(3,5)))
r = e.estimate(random_state=seed, cross_fit=False)
print(type(r).__name__, len(r.curve()))
print([type(r).__name__ in str(inspect.signature(f).return_annotation)
       for f in (c.CausalStudy.estimate, c.IdentifiedEffect.estimate)])
```

Both installations gave `ContinuousSurvivalResult 12` and `[True, False]`, where both annotations should include it.

**Impact.** Users relying on generated signatures or type checkers may miss the actual result's curve API. The fit and curve retrieval succeeded.

**Suggested fix.** Align the identified-effect overload, annotation and Returns section with the result types already described in the API guide.

**Related.** [X148-F1](../library-audit-2026-12-06/findings/X148-F1.md), incomplete fix on the delegated entry point. The direct study annotation is corrected.

---

### A-106: The quickstart understates symmetric interval coverage by one saved case

- **Severity:** S4
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Quickstart, details on evidence for the printed interval
- **Location:** [Quickstart, What each check shows](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/getting-started/quickstart.md#L262-L269), `tests/canonical/tmle3/performance-tests.csv:13`, `tests/studies/point_study_helpers.py:158–177`, `tests/studies/evidence/schema.py:75–76`.

**What is wrong.** Line 268 says the symmetric normal interval covers the continuous ATE in 94.81% of 1,600 draws at n=1,000. That requires 1,517 hits. The symmetric normal interval computed from the cited estimates and standard errors covers 1,518 times, or 94.875%.

**Why it is wrong.** The guide explicitly refers to the symmetric construction. The [linked evidence table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/canonical-point-treatment-tmle.md#L56-L59) reports the stored endpoints instead. Those give a third count, 1,519 (94.9375%). The two calculations differ on exactly one row.

**Reproduction.** The [source-only record](runs/A-narration/source.jsonl) at line 2 reads pinned Git blob `a7e8f77b46a72292704857a97d87b1f5984c2e6e`. The release command above used the following arithmetic.

```python
from statistics import NormalDist
import pandas as pd
d = pd.read_parquet(root / "tests/canonical/tmle3/replicates.parquet", filters=[
    ("implementation","==","cleverly"), ("scenario","==","continuous"), ("estimand","==","ate")])
assert d.replicate.nunique() == len(d) == 1600 and d.n.eq(1000).all()
assert d.inference_scale.eq("identity").all()
saved = (d.ci_lower <= d.truth) & (d.truth <= d.ci_upper)
normal = (d.estimate-d.truth).abs() <= NormalDist().inv_cdf(.975)*d.std_error
print(saved.sum(), d.covered.sum(), normal.sum(), saved.ne(normal).sum())
```

Observed `1519 1519 1518 1` with z=1.9599639845400536. All saved flags agreed individually. Inverting one flag created exactly one discrepancy. This is deterministic bookkeeping on a fixed record. No Monte Carlo alarm or comparison of interval performance follows.

**Impact.** The advertised symmetric percentage cannot be recovered from the linked rows. The single-case discrepancy does not change the study verdict or validate the unbounded quickstart law.

**Suggested fix.** Derive the symmetric count from the cited artifact or quote the stored count and explicitly describe its interval construction.

**Related.** None. EFA-013 concerns the printed upper endpoint of the example fit.

---

### A-107: The guide offers runtime settings that the wheel explicitly rejects

- **Severity:** S3
- **Confidence:** likely
- **Lens:** seam
- **Area:** DOCS
- **Component:** Run-time guidance for the installed wheel
- **Location:** [Set a memory limit](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/run-time-and-memory.md#L241-L256), `docs/user-guide/settings.md:159`, `docs/user-guide/trial-with-external-data.md:201–202`. Pinned `src/cleverly/methods.py:2761–2762,2932–2944,3007–3010,3036,3181,4170–4174,4272`. Separate PyPI 0.2.11 `cleverly/methods.py:2746–2751,2914–2926,3037–3039,3112–3129,4153–4156`, SHA-256 `040212e6a23272bd684f471830c397e01a8135bdecc7c42d495f27a97b06981e`.

**What is wrong.** The pinned guide directs an installed user to set a memory budget on Riesz, trial and dose-response fits. The trial guide explicitly shows a four-job Runtime. Inspection of the wheel identified by the GCP transcript shows a refusal for these options.

**Why it is wrong.** In the wheel the Riesz initializer checks `if self.runtime.max_memory_bytes is not None` and raises MethodConfigurationError. The trial allow-list excludes both max_memory_bytes and n_jobs, and dose-response translation classifies the memory field as an implementation gap. The pinned code forwards the settings. This concerns what a reader can do when following the current installation and runtime instructions. A difference in file hashes alone is not a defect.

**Reproduction.** This is a source comparison prompted by line 1 of the two transcripts. The released calls used the default runtime and did **not** exercise these overrides. For a future distinct no-fit check, compare each constructor independently on the pin and wheel, with the omitted setting as control.

```python
import cleverly as c
for build, kw in [(c.RieszTMLEMethod, dict(max_memory_bytes=1<<30)),
                  (c.AdaptiveTMLEMethod, dict(max_memory_bytes=1<<30)),
                  (c.AdaptiveTMLEMethod, dict(n_jobs=4, threads_per_fit=1))]:
    for opts in ({}, kw):
        try:
            print(build(runtime=c.Runtime(random_state=72113031, **opts)).runtime)
        except c.CleverlyError as exc:
            print(type(exc).__name__, str(exc))
```

Expected from the guide, construction succeeds. Predicted from the wheel, the overrides refuse. Check a separate dose-response plan to establish the latter translation path. No runtime outcome for these calls is claimed.

**Impact.** A user may plan around unavailable resource controls. The observed code indicates an explicit stop, with no evidence here of a silently ignored budget, an OOM or a numerical change.

**Suggested fix.** Match the installed release's guide to the settings available there, and identify any checkout-only controls at the point of use.

**Related.** None identified. Keep separate from A-104, which reproduced on both installations at the default budget.

---

## Remaining limits

This readout supersedes the pending checks in [A-narration.md](A-narration.md) only where measured. The full slower assessment count, arm ESS, exact uncapped count, raw benchmark last digit, outcome SD, exact-time option overrides and other unretained Markdown output remain outside the paired evidence. No findings follow from missing printed text. The separate capabilities map, notebook queue and broader statistical and scale checks are unchanged.
