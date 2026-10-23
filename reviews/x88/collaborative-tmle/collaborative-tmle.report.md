# Mechanical report for collaborative-tmle.ipynb

Gated measures: PASS.

| measure | value | pass |
| --- | --- | --- |
| repeated bold openers | 0 | yes |
| step numbers | 0 | yes |
| main-path words | 2000 of 2000 | yes |
| dropdowns | 4 | reviewed |
| tables with fewer than three rows | 0 | needs a reason |
| "on this draw" | 0 | judged as a tell |
| "X, not Y" | 0 | judged as a tell |

## Bold openers

None.

## Step numbers

None.

## Dropdowns

| cell | title | words |
| --- | --- | --- |
| data-heading | Details: the equations of the simulated data | 45 |
| failure-reading | Details: why staffing still affects the collaborative interval | 80 |
| refutation-reading | Details: the placebo's standard errors, and a check these data cannot run | 71 |
| sensitivity-reading | Details: what the strengths mean, and how the benchmark reads them | 206 |

## First use of each library word

| term | cell | context |
| --- | --- | --- |
| ATE | plan | . This is the average treatment effect (ATE), here a difference in success rates. |
| protocol | protocol-heading | e analysis First, describe the study (`StudyProtocol`). This optional step does not change t |
| identify | identify-heading | o estimate (`ATE(reference=0)`). `study.identify(...)` then lists what must be true for |
| nuisance | identify-reading | `E_W` averages over patients. `required nuisances` names its two helper models. "Consiste |
| positivity | identify-reading | asured confounding" cannot be checked. "Positivity", called overlap on this page, means ev |
| overlap | identify-reading | cannot be checked. "Positivity", called overlap on this page, means every kind of patie |
| truncation | tmle-reading | of 0.095 to 0.231. The line `propensity truncated to [0.01765, 0.9823]` is a cap on the p |
| ATT | tmle-reading | record settings and the data's version. ATT and ATC are effects among offered and n |
| ATC | tmle-reading | ettings and the data's version. ATT and ATC are effects among offered and non-offer |
| design | collaborative-reading | draws. That cut-off holds only for this design, and a small gap does not prove the out |
| placebo | refutation-heading | way and refit each method 20 times: - `placebo` shuffles the offer, so the estimate sh |
| random_common_cause | refutation-heading | o the estimate should be about zero; - `random_common_cause` adds a column of noise, so the estimat |
| subset | refutation-heading | so the estimate should barely move; - `subset` refits on random 70% samples, so their |
| verdict | refutation-reading | (`refuted_sd` against `scatter`). The `verdict` column reads `descriptive`: `cleverly` |
| sensitivity analysis | sensitivity-heading | ## What if a confounder is missing? A sensitivity analysis asks how strong a missing confounder wo |
| robustness value | sensitivity-heading | he offer makes the weights larger. The robustness value is the equal strength on both sides tha |
| cf_y, cf_d | sensitivity-heading | hare from 0 to 1. On the success side (`cf_y`), it is the share of the remaining var |
| benchmark | sensitivity-heading | h recorded characteristic's strengths (`benchmark`), bounds the estimate for a confounder |
| cross-fitting | interpret | .)`, see the [grouped-patients example](cross-fitting.ipynb)); collaborative TMLE refuses a g |
| method evidence | method-evidence | LE (parametric)](../technical-reference/method-evidence/outcome-adaptive-per-arm-c-tmle-paramet |
| C-TMLE | method-evidence | lation study, [outcome-adaptive per-arm C-TMLE (parametric)](../technical-reference/me |
| L0, L1, L2 | generated-reading | Both methods pass: `level L2` means a simulation study backs a pass |
| E-value | evalue-intro | nfounder be on a risk-ratio scale? The E-value asks how strongly a missing confounder |

## Tables in prose

| cell | rows | columns |
| --- | --- | --- |
| method-evidence | 5 | 4 |
