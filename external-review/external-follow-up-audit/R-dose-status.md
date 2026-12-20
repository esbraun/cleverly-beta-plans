# Evidence for dose intervals below the floor

## Findings

### R-104: The dose interval’s support reason denies any measurement below the floor

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SUPPORT
- **Component:** DoseResponseTMLE, below-floor intervals
- **Location:** `src/cleverly/_inference_status.py:1604–1633` says “where no registered study measures the interval”. The estimate receives this reason via `src/cleverly/estimators/dose_response.py:1327–1340,2011–2039`.

**What is wrong.** The below-floor interval is shown, marked experimental and described as unmeasured. The registered study reports coverage separately for such intervals. Its subgroup results are descriptive.

**Why it is wrong.** [Dose-response, Support](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/dose-response.md#L319-L333) explains the effective size and window tests and the completed acceptance study at 60. The status record’s longer reason still calls the floor provisional pending that study. The [registered split](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/dose_response.py#L517-L544) groups observations by their actual below-floor flags and evaluates interval hits. The designed tail scenario need not fall below the floor in expectation for those observations to exist.

**Reproduction.** From the library root, this deterministic check reads the support constructor and recorded measurements. The matched above-floor call controls for unconditional labelling.

~~~python
import csv, random
from cleverly._support import Support
from cleverly.estimators.dose_response import _pair_support
random.seed(158)
base = Support("supported", "control", ("dose-response",))
for low in (False, True):
    value = _pair_support(base, low)
    print(low, value.label, value.reason)
with open("tests/canonical/dose_response/pair-support.csv") as f:
    for row in csv.DictReader(f):
        if row["scenario"] == "tail":
            print(row["below_floor"], row["replicates"], row["coverage"])
~~~

The false branch returns the supplied control unchanged. The true branch attaches the quoted reason and experimental label. [Lines 33–34](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/dose_response/pair-support.csv#L33-L34) show 2,354 above-floor fits and 1,646 below. Below-floor coverage was .93317 with a reported 99% interval [.91572, .94806]. The claim of no measurement would require zero recorded observations. This discrepancy follows directly from the code and artifacts. No fresh draws or calibration claim are involved.

**Impact.** Users investigating a warning can miss an empirical reading of interval performance. The subgroup supplies no general guarantee and the experimental label remains appropriate.

**Suggested fix.** Explain that the study reports some below-floor intervals descriptively and cannot establish reliable coverage there, and update the acceptance history in the same status record.

**Related.** R-103 concerns a different statement in the reference. X158-F6 and X158-F7 concern estimator behavior and eligibility.
