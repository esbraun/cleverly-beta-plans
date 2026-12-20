# R · Native warnings from learner diagnostics

### R-116 / EFA-108: Drift and swap checks repeat the same dose warning throughout a single call

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DIAG
- **Component:** `result.diagnostics.learners()` on a modified treatment policy
- **Location:** `src/cleverly/validation/_learner_assessment.py:694–708,1529–1541,1994–2005,3223–3226`, `src/cleverly/interventions/policy.py:5906–5941`, `src/cleverly/_warnings.py:146–155,271–286` at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

**What is wrong.** The original fit correctly warns once that shifting
two of 500 doses by +0.5 puts them above the observed maximum of 3.53.
One subsequent drift call prints the same PositivityWarning **20 times**.
One swap call prints it **six times**. Each header points at
`estimators/tmle.py:7799`. Nothing in those messages distinguishes a
check, a training share or a replicate.

**Why it is wrong.** [Run the learner checks](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/methods-learners.md#L658-L683)
lists drift and swaps among the default checks and describes the repeated
fits behind each reading. The [shared refitter](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/validation/_learner_assessment.py#L694-L708)
calls `refitted = estimator.refit(` on `result.data` directly. Both
[drift](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/validation/_learner_assessment.py#L1529-L1541)
and [swaps](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/validation/_learner_assessment.py#L1994-L2005)
invoke it in loops. The [dose check](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/interventions/policy.py#L5906-L5941)
detects the same out-of-range assignments each time. Recording a fit
warning still calls `warnings.warn` unless muted. The package's
[`muted()` contract](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_warnings.py#L271-L286)
specifically addresses repeated work whose warnings the user has already
seen. These loops lack that collection and display control.

The [audit severity rule](../external-follow-up-audit.md#9-severity-and-confidence)
lists warning spam as S3. This also fails the [earlier C4 criterion](../library-audit-2026-12-06/README.md#L121-L122)
for a single useful warning. The guide's separate once-only promise for
long-running checks concerns cost. It does not promise deduplication of
positivity warnings. The evidence establishes a repeated-output defect
without any demonstrated error in the estimate, support label or interval.

**Reproduction.** The [full seeded probe](probes/R/swap_warnings.py)
uses ordinary Python warnings and the public API. The essential calls
are below. Run one arm per fresh process, with `cap=None` then `cap=1.0`.

```python
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, ModifiedTreatmentPolicy, PointTreatment
from cleverly.interventions import Shift
from cleverly.learners import GLM

cap = None
rng = np.random.default_rng(21)
w1, w2 = rng.standard_normal(500), rng.standard_normal(500)
a = 0.5*w1 - 0.3*w2 + rng.standard_normal(500)
eta = -0.2 + 0.4*a + 0.5*w1 - 0.4*w2
y = (rng.uniform(size=500) < 1 / (1 + np.exp(-eta))).astype(float)
study = CausalStudy(pd.DataFrame(dict(W1=w1, W2=w2, A=a, Y=y)),
    design=PointTreatment(outcome="Y", treatment="A", adjustment=["W1", "W2"],
                          treatment_kind="continuous"))
r = study.estimate(
    ModifiedTreatmentPolicy([Shift(0.5, cap=cap), Shift(0.5, cap=1.5, name="capped")]),
    outcome_learner=LogisticRegression(C=1e6, max_iter=2000),
    treatment_learner=LogisticRegression(C=1e6, max_iter=2000), random_state=2)
alt = {"glm": {"outcome": GLM(), "treatment": LogisticRegression(max_iter=1000)}}
check = r.diagnostics.learners
check(checks=("drift", "swaps"), alternatives=alt, plan_only=True, random_state=0)
check(checks=("calibration",), random_state=0)
check(checks=("drift",), random_state=0)
check(checks=("swaps",), alternatives=alt, random_state=0)
```

The preserved invocations from the audit directory used the pinned
environment's Python with the following arguments. The full probe adds
stage markers and records the returned checks. It changes no warning
filter, handler, learner or refitter.

```bash
python -u -B -I probes/R/swap_warnings.py uncapped
python -u -B -I probes/R/swap_warnings.py capped
```

The [declared rule](briefs/R-swap-warning.md#witness-and-decision-rule)
requires multiple identical warning headers **within the same successful
check**. One message on the original fit and at most one summary for each
check would avoid repetition. The two native logs contain no other warning
classes. Counts exclude echoed code lines and the copy stored on the fit.

| Stage | Uncapped warnings | Capped warnings | Evidence of execution |
| --- | ---: | ---: | --- |
| Original fit | 1 | 0 | Attached warning count 1 versus empty |
| Preview | 0 | 0 | Both planned 10–80 drift and 6 swap refits |
| Calibration | 0 | 0 | Both ran with zero refits, outcome slope 1.003 |
| [Drift](runs/R-swap-warning/uncapped.stderr#L6-L46) | 20 | 0 | 20 versus 10 refits, 10 versus 5 draws per share |
| [Swaps](runs/R-swap-warning/uncapped.stderr#L47-L60) | 6 | 0 | Six refits each, GLM shifts −0.001 versus −0.007 SE |

The [uncapped](runs/R-swap-warning/uncapped.jsonl) and
[capped](runs/R-swap-warning/capped.jsonl) checks all returned `ran`.
Drift detail shows no failures. Both swaps reported a GLM comparison
on the classifier route. Both uncapped counts equal the respective
reported refit attempts. The stage markers cannot assign each warning
to one particular attempt or establish that every swap attempt succeeded.
[Capped stderr](runs/R-swap-warning/capped.stderr) contains only the six
markers. Changing the first cap changes the intervention and may change
drift stopping. Silence here addresses only the observed-range trigger.
It cannot establish conditional support.

**Impact.** A user running these diagnostics sees 26 additional copies of
one true policy warning. Repetition can obscure another caution and suggest
new support problems where the message reports the same two rows. This
fixed case exercises drift and one explicit alternative separately. It
does not measure the full default call, other policy classes, refutation,
statistical performance or timing.

**Suggested fix.** Keep the original fit warning. Collect and mute package
warnings during internal refits, retain each distinct message and its count
on the check, and surface one summary per category with the check name and
first message. Preserve warnings that first appear on a refit.

**Related.** [X172-F9](../library-audit-2026-12-06/findings/X172-F9.md)
covered `refute()`. Its [current implementation](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/validation/refute.py#L6664-L6724)
uses `with collected() as caught, recording(), muted():` and summarizes by
category as [documented](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/refutation.md#L373-L376).
The learner checks use a different refitter. The [X179-F1 pilot](R-res-late-pilot-results.md#x179-f1--learner-swaps-and-repeated-warnings)
first exposed the repetition during a cost check. EFA-108 concerns only
the warning behavior observed without pilot instrumentation.

## Evidence and recovery

The [original review](reviews/R-swap-warning.md) and [recovery review](reviews/R-warnings-recovery.md)
preserved one observation per arm. The uncapped process completed at plans
`107d54050cc1800a008ee54d758221a7ad0e40ea`, deposited at
`a3957a6817c967443a6508fa85d7f11e1d3374f0`. After upload the supervisor
read a misnamed status path and exited before the capped process started.
The recovery ran only that unstarted control at plans
`7c80c675205b22181127bc3906c55bc72f07fcdb`, deposited at
`a7dd00f0e056d31379ae23a03abe830197f22158`. Both probe statuses and
GNU time exits are zero. Both stdout records have all six stages and
`warnoptions=[]`. Both stderr logs end at the final marker.

The [initial worker](runs/wave-res-late-warnings.txt) and
[recovery worker](runs/wave-res-late-warnings-capped.txt) agree on library,
OS, CPU count, Python, package versions and six single-thread settings.
Both reported Debian 12 x86-64, eight CPUs, 31 GiB RAM, no swap,
Python 3.13.18, cleverly source 0.2.11, NumPy 2.5.4, SciPy 1.18.1,
pandas 3.1.1 and scikit-learn 1.9.1. This is a deterministic output check.
No new execution or Monte Carlo inference was used for this readout.
