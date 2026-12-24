# X299 matched warm timings

On one GCP worker the 465-df Wald test fell from 13.566 to 0.129 seconds. Fitting took 4.828 and 4.893 seconds respectively. For this workload, the test went from 2.81 times the fit to about 2.6% of it. Dense covariance, rank checks and solves remain. These fixed-input clocks do not predict timings on other machines or fit configurations.

[Receipts](receipts/summary.json) at aedd5fb45f13. [Protocol](plan.md) section 5 and [runner commands](runner-brief.md) at plans 89922917fd93. Baseline 8eb4dc1501c8, candidate 06d43aef940. Each process used one cold and three warm fit/report pairs on the same 10,000-row input with one job. The table gives warm medians in seconds. The last two columns are separate single-call controls on the last fit. Forward invokes the getter at each read. Reuse forwards only the first read.

| Basis | Revision | Full fit | Learner union | Fit remainder | Test | Curve | Interval | Report | Forward | Reuse |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Interactions | Baseline | 4.82800 | 0.10635 | 4.72216 | 13.56613 | 0.16865 | 0.02920 | 13.86887 | 13.45243 | 0.12739 |
| Interactions | Candidate | 4.89267 | 0.11041 | 4.78234 | 0.12892 | 0.17327 | 0.02963 | 0.43272 | 0.12771 | 0.12933 |
| Linear | Baseline | 1.12076 | 0.10781 | 1.01303 | 0.26021 | 0.06679 | 0.00525 | 0.36883 | 0.26601 | 0.01073 |
| Linear | Candidate | 1.15540 | 0.10922 | 1.04618 | 0.01160 | 0.06902 | 0.00533 | 0.12077 | 0.01190 | 0.01028 |

| Basis | Revision | Median paired test/fit | Ratio of medians | Including build and plan in denominator | Reads with forwarding |
| --- | --- | ---: | ---: | ---: | ---: |
| Interactions | Baseline | 2.80988 | 2.80988 | 2.53621 | 467 |
| Interactions | Candidate | 0.02629 | 0.02635 | 0.02382 | 1 |
| Linear | Baseline | 0.23218 | 0.23218 | 0.20018 | 72 |
| Linear | Candidate | 0.01006 | 0.01004 | 0.00865 | 1 |

Every control returned the full native Wald result. Both revisions matched on ordered term digest, scale, reference df, stopping margin, statistic, df and p-value. Each fit made 30 learner fits and 30 probability calls. No extra calls arose in planning, reporting or the controls. No warnings or direction reversals occurred. Each candidate control scanned once. The baseline reuse control also scanned once.

The two registered studies that call this method, conditional-projection and projection-compositions, are unaffected. They read the same statistic and p-value in hetero_trial. No study result or calibration changes. The focused unit tests cover one and three draws, including covariance selection, refusals and withheld inference.
