# External follow-up audit findings

- Auditor: Codex (GPT-6), C data, folds and process-state checks
- Date: 2026-12-20
- cleverly-tmle commit: `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`
- PyPI version checked: none in this replay. The [environment](runs/wave-crossings.txt) records source version 0.2.11.
- Machine: GCP, Debian 12 x86_64, eight vCPUs, 31 GiB reported, Python 3.13.18, NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1, matplotlib 3.11.2, Agg and one native thread by default.
- Time spent: [6.33 s for data](runs/C/crossings-data.time) and [12.43 s for state](runs/C/crossings-state.time), plus source review and adjudication.

## Summary

All 29 invalid designs raised `DataError` during ingestion. Three omitted the user's column names. A fourth correctly named the adjustment but suggested a remedy that fails if followed on its own. The split-plan check correctly refused a reordered frame, although its explanation overstates what changed. No input mutation, incorrect estimate, unstable interval or residual caller-state change surfaced in these comparisons. These fixed cases establish neither coverage nor a general performance guarantee.

| id | severity | confidence | lens | area | title |
| --- | --- | --- | --- | --- | --- |
| C-104 | S3 | confirmed | seam | DATA | The adjustment error suggests adding an indicator while the original gap remains invalid |
| C-105 | S4 | confirmed | seam | DATA | A missing mapped assignment probability loses its column name |
| C-106 | S4 | confirmed | seam | DATA | The duplicate panel key refusal omits both input column names |
| C-107 | S4 | confirmed | seam | LEARN | The bound-plan refusal says every label points to a different unit |

The [brief](briefs/C-crossings.md) and [preflight](reviews/C-crossings-preflight.md) specify the comparisons. Checkpoint `22d5c499eaf` contains results for plans `f6d3eb20da7572ddcdcfaa164eed94cc3a03c672`. The [data](runs/C/crossings-data.jsonl) and [state](runs/C/crossings-state.jsonl) files have all 46 and 19 observations respectively. Both [data](runs/C/crossings-data.status) and [state](runs/C/crossings-state.status) statuses are zero. Both stderr files are empty. I reviewed the records and pinned source without rerunning the fits.

From the audit directory with the pinned source installed, the recorded replay commands for C-104 through C-106 and C-107 respectively are

```bash
REV=f6d3eb20da7572ddcdcfaa164eed94cc3a03c672
python -u -B -I probes/C/crossings_data.py "$REV"
python -u -B -I probes/C/crossings_state.py "$REV"
```

The examples below reduce the public calls in those scripts. The recorded observations come from the full scripts. The two point examples use this common setup from [crossings_data.py](probes/C/crossings_data.py#L141-L157), omitting unrelated roles.

```python
import numpy as np
import pandas as pd
from cleverly import CausalStudy, PointTreatment
from cleverly.exceptions import CleverlyError

g = np.random.default_rng(47503)
age, risk, extra = g.normal(size=(3, 1200))
p = 1 / (1 + np.exp(-.35*age + .2*risk))
a = g.binomial(1, p)
y = g.binomial(1, 1 / (1 + np.exp(-.6*age + .3*risk - .45*a - .8*extra)))
f = pd.DataFrame(dict(therapy=a, recovered=y, age_z=age, risk_z=risk,
                      mass=1+abs(risk), clinic=np.arange(1200) % 80,
                      chance0=1-p, chance1=p))

def ingest(frame, adjustment=("age_z", "risk_z"), **options):
    design = PointTreatment(outcome="recovered", treatment="therapy",
                            adjustment=adjustment, **options)
    try:
        CausalStudy(frame, design=design)
        print("accepted")
    except CleverlyError as exc:
        print(type(exc).__name__, str(exc))
```

## Findings

### C-104: The adjustment error suggests adding an indicator while the original gap remains invalid

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DATA
- **Component:** `CausalStudy`, numeric adjustment in `PointTreatment`
- **Location:** `src/cleverly/data/validate.py:675–686`, “Impute them first, or add an explicit missingness-indicator column”. The matrix comes from `src/cleverly/data/causal_data.py:828,1099–1101,3362–3367`.

**What is wrong.** The refusal correctly identifies `age_z`. It offers adding a missingness indicator as a second remedy. Adding that column alone leaves the original adjustment invalid even when the analyst explicitly includes the new column in the adjustment set.

**Why it is wrong.** The [design guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/data-design.md#L22-L25) rules out silent imputation. The [indicator table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/data-design.md#L302-L309) gives roles for treatment and outcome. The [matrix builder](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/data/causal_data.py#L3362-L3367) copies each numeric input separately. The [validator](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/data/validate.py#L675-L686) takes per-column minima and maxima before screening. An extra finite column cannot change the NaN extrema in `age_z`. This is an exact implication of the code.

**Reproduction.**

```python
opts = dict(weights="mass", cluster="clinic")
ingest(f, **opts)
bad = f.copy()
bad.loc[0, "age_z"] = np.nan
ingest(bad, **opts)
# Source deduction only. Follow the suggested second remedy literally.
ingest(bad.assign(age_gap=bad.age_z.isna().astype(int)),
       ("age_z", "risk_z", "age_gap"), **opts)
```

[Records 3 and 6](runs/C/crossings-data.jsonl#L3-L6) show clean acceptance and the quoted advice on the single gap. The last line was not a worker cell. It necessarily encounters the same nonfinite column. Expected guidance would state that the retained numeric adjustment must be finite, even with an indicator.

**Impact.** An analyst following the second option encounters the same refusal and may mistake the outcome or treatment indicator API for a way to model covariate missingness. Ingestion stops safely.

**Suggested fix.** Require finite values in each retained adjustment and explain that a missingness indicator alone cannot fill a gap. Leave the missing-data strategy to the analyst.

**Related.** [X160-F4](../library-audit-2026-12-06/findings/X160-F4.md) quotes this message after a candidate exposure is treated as a covariate. Its fix concerns candidate validation order. This input is a genuine covariate and reaches the advice directly. [X147-F6](../library-audit-2026-12-06/findings/X147-F6.md) covers other coercion and diagnostic errors.

---

### C-105: A missing mapped assignment probability loses its column name

- **Severity:** S4
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DATA
- **Component:** `PointTreatment(treatment_probabilities=...)`, mapping from treatment level to frame column
- **Location:** `src/cleverly/data/causal_data.py:872–877,1179–1189` passes `columns=known_columns`. `src/cleverly/data/known_mechanism.py:805–808,835–840` reduces across all entries with `np.all(np.isfinite(values))` and emits a generic error.

**What is wrong.** Changing the location of the gap from the control to the treated probability produces the same message. Neither the mapped name nor the affected arm appears.

**Why it is wrong.** [Protocol §5](../external-follow-up-audit.md#L271-L276) requires errors naming the user's column. The [guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/data-design.md#L147-L161) recommends naming one probability column per arm. The [validator](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/data/known_mechanism.py#L805-L840) has those names available.

**Reproduction.**

```python
opts = dict(treatment_probabilities={0: "chance0", 1: "chance1"})
ingest(f, **opts)
for name in ("chance0", "chance1"):
    bad = f.copy()
    bad.loc[0, name] = np.nan
    ingest(bad, **opts)
```

[Records 13–15](runs/C/crossings-data.jsonl#L13-L15) show clean acceptance and two identical `DataError` messages, “treatment_probabilities must be finite and strictly between 0 and 1”. Expected `chance0` on the first gap and `chance1` on the second. Both messages give the correct validity rule.

**Impact.** The analyst must inspect the mapped columns to locate the defect. The trial design is refused before any fit.

**Suggested fix.** Identify the invalid matrix columns on failure and map their arm levels back to the declared names. Keep the array-only path meaningful when no names exist.

**Related.** None with this cause. [X147-F6](../library-audit-2026-12-06/findings/X147-F6.md) concerns other invalid inputs. EFA-011 concerns an unused non-string column.

---

### C-106: The duplicate panel key refusal omits both input column names

- **Severity:** S4
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DATA
- **Component:** `LongPanel(unit=..., time=..., cluster=...)` when IDs are reused within sites
- **Location:** `src/cleverly/longitudinal/panel.py:292–302,339–348,567`. The duplicate check reports “(unit, decision time) pair(s)” using fixed role names.

**What is wrong.** The message identifies the first offending pair by value and gives a count, but omits both `person` and `visit`. The same reader names each supplied column when it contains a missing key.

**Why it is wrong.** [Protocol §5](../external-follow-up-audit.md#L271-L276) requires the user's column names. The [panel guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/longitudinal.md#L234-L246) requires one row per unit and time. The [reader](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/panel.py#L339-L348) enforces that constraint correctly. Clustering does not make a local identifier unique.

**Reproduction.** This reduction keeps the keys from [crossings_data.py:182–203](probes/C/crossings_data.py#L182-L203) and simplifies the other columns. The worker used the full weighted panel.

```python
import numpy as np
import pandas as pd
from cleverly import CausalStudy, LongPanel

g = np.random.default_rng(47503)
i = np.repeat(np.arange(720), 2)
local = pd.DataFrame(dict(person=i % 10, site=i // 10, visit=np.tile([10, 20], 720),
                          age_z=np.repeat(g.normal(size=720), 2),
                          therapy=g.integers(2, size=1440),
                          recovered=np.repeat(g.integers(2, size=720), 2)))
design = LongPanel(unit="person", time="visit", cluster="site", baseline=["age_z"],
                   treatment="therapy", outcome="recovered")
CausalStudy(local.assign(person=10*local.site + local.person), design=design)
CausalStudy(local, design=design)
```

The [last three observations](runs/C/crossings-data.jsonl#L46-L48) show “20 (unit, decision time) pair(s) appear on more than one row” and the first pair, unit 0 at 10. Expected the same information with `person` and `visit`. Changing site within one person instead names `site`. Rebuilding globally unique IDs succeeds and reproduces the entire reference fit.

**Impact.** Analysts combining sites have to trace the declared ID and time columns themselves. The library prevents a silent merge of trajectories on this input.

**Suggested fix.** Interpolate the actual `unit` and `time` names alongside the first pair and retain the uniqueness rule.

**Related.** None with this cause. X147-F3 concerns a missing cluster identifier. EFA-014 concerns continuous survival time keys.

---

### C-107: The bound-plan refusal says every label points to a different unit

- **Severity:** S4
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** LEARN
- **Component:** `SplitPlan` binding validation on a reordered frame
- **Location:** `src/cleverly/learners/crossfit.py:999–1012`, “every label pointing at a different unit”.

**What is wrong.** A changed fingerprint establishes a mismatch. The explanation goes further and says that reordering, replacing a column or adding a covariate changes the unit at every position. Here 80 positions stayed fixed, and every person kept the same grouped fold.

**Why it is wrong.** The [plan contract](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/methods-learners.md#L1213-L1215) binds by position. The [check](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/learners/crossfit.py#L999-L1012) compares two fingerprints. It cannot identify which positions changed.

**Reproduction.** Use the seeded [public-fit helpers](probes/C/crossings_state.py#L83-L161) from the audit directory.

```python
import numpy as np
from probes.C.crossings_state import inputs, fit
frame, _ = inputs()
anchor = fit("anchor", frame)
bound = anchor[0].split_plan
fit("repeat-bound", frame, anchor, bound=bound)
order = np.arange(1200).reshape(-1, 15)[:, ::-1].ravel()
fit("stale-bound", frame.iloc[order].reset_index(drop=True), anchor, bound=bound)
```

[Unchanged replay](runs/C/crossings-state.jsonl#L5) succeeds. The [reordered call](runs/C/crossings-state.jsonl#L14) reports zero generator mismatches and a `DataError` at estimation identifying different fingerprints. Reversing 15 positions preserves the middle position in each of 80 clinics. Expected refusal with a warning that correspondence can no longer be assumed.

**Impact.** A reader could conclude that every validation assignment changed despite unchanged clinic membership. The binding safeguard and advice to verify row identity before deliberate reuse remain appropriate.

**Suggested fix.** Say the fingerprint changed and positional labels may no longer refer to the intended units.

**Related.** [X148-F3](../library-audit-2026-12-06/findings/X148-F3.md) concerns provenance collisions. X161-F5 concerns frozen learned-rule replay. Neither describes this explanation.

---

## Coverage

### Data and panel controls

The [data replay](runs/C/crossings-data.jsonl) contains 28 point and 18 panel cases. All input frames compared equal after acceptance or refusal. The deliberately changed frame failed equality. Of 29 ingestion refusals, 26 identified the affected column or columns, including generated panel names such as `therapy@1`. C-105 and C-106 account for the other three. C-104 is within the 26.

- All clean point designs were accepted. Single gaps in therapy, outcome, adjustment, weight, numeric cluster, region, intermediate, both known probabilities, both recordedness flags, the two values flagged recorded, the phase flag, sampling probability, phase-one adjustment and sampled phase-two adjustment were refused. Region is both a stratum and adjustment. The message calls it a stratum, but this case cannot isolate that validation from adjustment handling. The phase control allowed the correct off-sample omissions. The broken row was selected.
- Declared missingness preserved all 1,200 rows with 150 missing outcomes and 134 missing treatments. The supported in-sample fit reported ATE 0.1114762, plugin SE 0.0317198 and interval [0.0488745, 0.1728910]. Only the two duplicate/constant cases warned in the entire data replay. Each `DataWarning` named the dropped `extra_z`. Both, and the retained linear combination, exactly matched the supported GLM reference ATE 0.0952821, spread 0.0280295, interval [0.0399170, 0.1498516] and influence values. The distinct predictor survived and changed the ATE by −0.00294994 and the maximum absolute influence difference to 1.43878. This checks span preservation in the fitted GLM. It does not test the specialized treatment-adjustment selection in X147-F1/F13.
- The weighted two-visit panel returned 720 sorted people at visits 10 and 20 from 1,440 rows. Equal trajectory lengths justify comparing the mean-one weights on that scale. The shuffled frame, final-only outcome and composite ID control each reproduced every checked column, fold, influence value, point, spread and interval. All three and the reference reported experimental `ate_regimen[always vs never]` 0.2735467, plugin SE 0.0523768 and interval [0.1708901, 0.3762034]. The altered control moved only the expected symptom column, kept folds fixed, moved the point by 0.0144098 and gave maximum influence difference 1.66135.
- Panel gaps in person, visit, therapy, symptom, observation status, baseline, site, weight and the entire outcome for an observed person were refused. The baseline, site and weight cases each test a missing first value with a later value. The clean event design permits absent events at loss to observation. A gap at an observed final visit was refused. The site and repeated-ID controls are in C-106. These fits use an explicit linear pseudo-outcome learner, so they do not clear other learner choices from X163-F7.

### Execution and caller controls

The [state replay](runs/C/crossings-state.jsonl) has 13 fit attempts, summary, three plot calls, no-op and detector. All 13 frames remained equal. The 12 successful fits had one finite `ate` result each, `experimental` support, `influence_curve` inference, four 300-row folds, zero split clinics and zero discrepancies between requested and realized labels. Generator discrepancies were zero even for the stale plan. The anchor gave 0.2156116324, plugin and reported SE 0.0267357618, p = 4.43252 × 10⁻¹⁴ and interval [0.1629255, 0.2682978].

| Comparison with anchor | Observed result |
| --- | --- |
| Same seed, unchanged bound replay, physical columns reversed, two workers, kept learners, caller BLAS limit two | Identical recorded numbers and keyed folds. Learners present exactly on the two calls requesting them, including the joint shuffle and worker case. |
| Reversed adjustment order | Unchanged point and p-value. Absolute SE differences ≤ 3.47 × 10⁻¹⁸, interval endpoint differences ≤ 5.56 × 10⁻¹⁷ and maximum influence difference 1.34 × 10⁻¹⁵ or less. |
| Shuffled rows alone and together with workers and retention | Zero changed keyed folds. Both SEs unchanged, point and endpoints within 5.56 × 10⁻¹⁷ and p-value within 8.46 × 10⁻²⁸. Positional influence difference 9.10604 fell to 1.78 × 10⁻¹⁵ or less after aligning by person. |
| Draw 528 replacing 527 | 900 rows changed folds, ATE moved by 0.00565267 and maximum keyed influence difference reached 2.34039. |
| Complemented outcome | No changed folds, ATE −0.2156116324, reflected interval and maximum keyed influence difference 15.9454. |
| Reversed within clinics with bound plan | Expected binding refusal at estimation, as described in C-107. |

No comparison intended to agree crossed the brief's 1e−10 or 1e−7 review flags. These comparisons extend the [in-sample backend cases](runs/C/backends.txt) and [CV checks](runs/C/continuation_cv.txt). They do not change EFA-019 on screened or nested pipelines, EFA-062 on auxiliary forest labels or EFA-063 on adjustment summaries.

The no-op was clean. All 19 operations ended with unchanged caller snapshots, empty recorded warning lists and no added or removed pools. Both BLAS pools actually read two before the restoration fit, with OpenMP at one, and the fit left those settings intact. All three ended at one after leaving the caller context. During deliberate mutations the detector saw NumPy and Python RNG changes, a warning filter, `lines.linewidth`, figure 2 and both BLAS pools plus OpenMP moving from one to two. It saw no residual changes afterward.

The summary produced 1,751 characters. The drawn single-axis forest added figure 2 alongside 1 and returned to 1 after the caller closed it. Invalid item labels (two for one item) and axis labels (17 for one labelled panel) each raised the intended `ValueError`. Both left only figure 1 before probe cleanup. This late refusal does not reproduce X180-F2 here. The caller still owns the successful figure as in X180-F3.

These measurements cover residual parent state inside the warning recorder. They cannot establish figure identity or contents, default warning behavior, temporary changes, the display hook's independent detectability, worker internals or live thread ceilings. The detector challenged filters but left the display hook untouched. Seeded fits do not resolve X146-F7 or X148-F6 on unseeded paths, or X146-F4 on other libraries. Constrained memory and chunking are separate F checks. This report covers the sampled roles and estimator configurations only. It preserves the earlier findings through EFA-064 and assigns no stable EFA IDs.
