# External follow-up audit findings

- Auditor: Codex (GPT-6), B6 independent finding review
- Date: 2026-12-19
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: none in this replay. It used the pinned 0.2.11 source.
- Machine: [GCP worker](runs/wave-scale1.txt), Debian 12 x86_64, 8 vCPUs, 32 GiB provisioned, Python 3.13.18, NumPy 2.5.4, pandas 3.1.1, SciPy 1.18.1, scikit-learn 1.9.1 and Matplotlib 3.11.2. One thread per native library and `n_jobs=1`.
- Time spent: shared B6 review. The [replay](runs/review1/band.time) took 8.99 seconds and [exited successfully](runs/review1/band.status).

## Summary

The short summary flags the experimental simultaneous band even when all six pointwise intervals read `supported`. The plot notes and exported table lose that distinction. A separate issue affects the study citation for a supported band. All three concern how the result communicates its evidence. These fixed-data checks cannot establish undercoverage.

| id | severity | confidence | lens | area | title |
| --- | --- | --- | --- | --- | --- |
| B6-101 | S3 | confirmed | seam | PLOT | Dose plot notes omit the experimental band warning |
| B6-102 | S3 | confirmed | seam | RESULT | The dose table exports band bounds with only the pointwise support label |
| B6-103 | S3 | confirmed | seam | SUPPORT | The dose band credits a pointwise tail scenario with measuring simultaneous coverage |

## Findings

#### Shared reproduction for B6-101 through B6-103

Run `python -u -B reviews/B6-band.py` from `external-review/external-follow-up-audit/` with the pinned checkout installed. The [independent replay](reviews/B6-band.py) uses seed 61871. The [transcript](runs/review1/band.jsonl) records four fits and one comparison. The [original journey](runs/seams/dose.jsonl#L86-L105) used seed 61219 and a different binary outcome. To reproduce an individual finding, run this setup followed by its snippet.

```python
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
os.environ["MPLBACKEND"] = "Agg"
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
import cleverly as c
import cleverly.plotting as plots
from cleverly.dose_response import DoseResponse

seed = 61871
g = np.random.default_rng(seed)
w = g.integers(2, size=4000)
a = g.uniform(0, 5, len(w))
y = g.binomial(1, 1 / (1 + np.exp(1 - .3*a - .4*w)))
data = pd.DataFrame(dict(w=w, a=a, y=y))
design = c.PointTreatment(outcome="y", treatment="a", adjustment=("w",),
                          treatment_kind="continuous")

def fit(draws, kernel="epanechnikov", n=4000):
    curve = DoseResponse(doses=[1., 2.5, 4.], bandwidths=[.8, 1.2],
                         support=(.5, 4.5), kernel=kernel)
    question = c.CausalStudy(data.iloc[:n], design=design).identify(c.DoseResponseCurve(curve))
    return question.estimate(outcome_learner=LogisticRegression(max_iter=500),
                             treatment_learner=LogisticRegression(max_iter=500),
                             density_bins=10, n_folds=5, n_multiplier=draws,
                             random_state=seed, n_jobs=1)
```

### B6-101: Dose plot notes omit the experimental band warning

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** PLOT
- **Component:** `plotting.curve(DoseResponseResult)` and `plotting.notes`
- **Location:** `src/cleverly/plotting/_curves.py:1754,2066–2094,2111–2122` (`found += _support_notes(list(estimates), "estimate")`, then “The band holds for every drawn point at once”).

**What is wrong.** The dose plot takes support notes from the individual estimates and never checks `result.band.support`. It recommends the band for choosing a bandwidth after seeing the plot even when the band is experimental. It repeats the same advice when `band="none"` hides the band.

**Why it is wrong.** [Read the notes before you publish](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/plots.md#read-the-notes-before-you-publish) says the notes “also say when the estimate or its band is *experimental*.” The figure itself intentionally omits caveats. The [notes contract](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/plotting/_core.py#L864-L871) promises the same support statements as the summary.

**Reproduction.** Use the shared setup and compare [replay rows 1, 2 and 4](runs/review1/band.jsonl#L1-L4).

```python
for r in (fit(10_000), fit(2_000), fit(10_000, "triweight")):
    print(r.band.support.label, "experimental" in str(r.summary()).lower())
    for mode in (None, "none"):
        fig = plots.curve(r, band=mode)
        fig.canvas.draw()
        print(fig.axes[0].get_legend_handles_labels()[1], plots.notes(fig))
        plt.close(fig)
```

At 10,000 and 2,000 draws the band labels were respectively `supported` and `experimental`. Only the latter summary flagged experimental inference. Both default plots labelled a 95% simultaneous band and returned identical notes with no warning. Hiding the band removed its legend entry but left the notes unchanged. The triweight control printed “The estimate is experimental.” Expected a band-specific warning at 2,000 draws and a clear distinction between displayed intervals and any hidden band.

**Impact.** A reader who follows the guide and checks only the notes before sharing the plot can present a bandwidth chosen after inspecting the data without the caveat the summary supplies.

**Suggested fix.** Use the existing `_band_note` helper for the dose band and reserve the bandwidth-selection advice for a visible band with its status explained.

**Related.** X158-F4 fixed the short summary (`src/cleverly/estimators/_dose_response_summary.py:115–121`). X181-F2 covered diagnostic figures that display no estimates. Neither covered this dose plot.

---

### B6-102: The dose table exports band bounds with only the pointwise support label

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** RESULT
- **Component:** `DoseResponseResult.to_frame()`
- **Location:** `src/cleverly/estimators/dose_response.py:684–705` (`self.estimates[support.name].to_dict()`, followed by `columns["band_lower"]` and `columns["band_upper"]`).

**What is wrong.** Each row contains the pointwise label and both kinds of limits. An exported table alone cannot tell a recipient that the simultaneous band is experimental. The pointwise labels and numerical band bounds are correct.

**Why it is wrong.** [A curve over a continuous dose](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/policies.md#L341-L359) directs analysts to the exported bounds to “read the band when you compare bandwidths or pick one after seeing the results.” The [support table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/dose-response.md#support-label) distinguishes the two labels. The frame docstring accurately lists its columns. The defect is loss of that distinction when handing off the table.

**Reproduction.** Use the shared setup and compare [replay rows 1–4](runs/review1/band.jsonl#L1-L4).

```python
tables = []
for r in (fit(10_000), fit(2_000), fit(10_000, "triweight")):
    t = r.to_frame()
    tables.append(t)
    print(r.band.support.label, set(t.support), list(t))
    print(np.allclose(t[["band_lower", "band_upper"]],
                      [r.band.bands[k] for k in t.estimand]))
x, z = tables[:2]
cols = ["psi", "ci_lower", "ci_upper", "support"]
print(x[cols].equals(z[cols]), x.band_lower.equals(z.band_lower))
```

All three exports matched the stored bands. Changing only the draws gave `True, False` for the final comparison. Both tables showed only `supported`, with identical columns and zero low-support pairs, although the second band was experimental. Triweight changed the point labels to `experimental` and added their reasons. Expected a separate band label and its reason alongside the bounds.

**Impact.** A recipient filtering rows on `support == "supported"` keeps all six experimental band intervals and cannot recover the draw-count caveat from the file.

**Suggested fix.** Preserve the pointwise fields and add distinct band support, reason and limits columns drawn from `result.band.support`.

**Related.** X148-F2 added the missing pointwise support column. That fix holds. B6-101 concerns the independent plotting path.

---

### B6-103: The dose band credits a pointwise tail scenario with measuring simultaneous coverage

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SUPPORT
- **Component:** `dose_response_support()`, supported band reason and limits
- **Location:** `src/cleverly/estimators/dose_response.py:1150–1158,1274–1286,1299–1310` (`("binary", "logistic", False): "binary, tail"`, then `f"The registered {DOSE_RESPONSE_STUDY} study measures this band (scenario "`).

**What is wrong.** The band inherits the pointwise scenario names and study-wide sample-size range. Its reason explicitly credits both `binary` and `tail` with measuring the band. Only `binary` supplied the joint-coverage check.

**Why it is wrong.** The [band estimator in the study](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/dose_response_properties.py#L263-L265) calls `study.fit(frame, study.BINARY)`. The [committed band cell](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/dose_response/properties.csv#L9-L10) evaluated 15 pairs at n = 4,000 over 8,000 replicates. The [tail scenario](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/dose_response.py#L21-L26) measured one pointwise interval at n = 1,000 (`tests/canonical/dose_response/summary.csv:28`). The n = 8,000 scenario used strata, for which bands read experimental.

**Reproduction.** Use the shared setup and compare [replay rows 1 and 5](runs/review1/band.jsonl#L1-L5).

```python
for n in (4000, 800):
    s = fit(10_000, n=n).band.support
    print(n, s.label, s.reason, s.limits)
```

Both returned `supported`, “measures this band (scenario binary, tail)” and “Sample sizes 1,000 to 8,000.” Expected the band reason to name only `binary` and distinguish its n = 4,000 from the full study range. The [support rule](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/dose-response.md#L390-L397) explicitly omits sample size and pair count. The [evidence limits](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/dose-response.md#L265-L266) disclaim smaller sizes. The six-pair fit at n = 800 illustrates this disclosed extrapolation. The inaccurate citation persists at n = 4,000.

**Impact.** A reader checking the evidence for joint inference in a sparse tail can mistakenly cite the n = 1,000 tail check as validation of a simultaneous band.

**Suggested fix.** Give the band its own evidence description naming the binary 15-pair declaration at n = 4,000 and label any broader range as study-wide.

**Related.** X182-F2 addressed citations in `_support_rows.py`. Dose-response constructs its reasons separately. X158-F6 covered interval behavior and X158-F8 covered kernel eligibility. Neither reported this attribution.
