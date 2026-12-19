# External follow-up audit findings

- Auditor: Codex GPT-6, Windows fallback
- Date: 2026-12-19
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: none in G, see A
- Machine: 16 logical CPUs, 31.7 GiB RAM, Windows 11 build 26300, Python 3.13.18, NumPy 2.5.5, SciPy 1.18.1, pandas 3.1.2, scikit-learn 1.10.0. OMP, OPENBLAS and MKL threads 1.
- Time spent: approximately 0.1 hours, workstreams run: G

## Summary

A high-stakes analyst should distinguish the numerical size of a sensitivity bound from what the report says it rules out. A-003 covers the unequal-strength interpretation of the E-value and B5-001 covers risk selection for survival. The refutation guide explicitly cautions that a placebo cannot rule out missing confounders. Its negative-control example describes both residual bias and an invalid control as possible explanations. The checks below separate exact arithmetic and planted examples from repeated-sampling calibration.

| id | severity | confidence | lens | area | title |
| --- | --- | --- | --- | --- | --- |

## Confidence scorecard

| family or tool | high-stakes ready? (yes / with stated caveats / no) | validity | seams | scale envelope reached? | decisive findings |
| --- | --- | --- | --- | --- | --- |
| Sensitivity | with stated caveats | selected point calculations only | interpretation and survival selection | see H2 | A-003, B5-001 |
| Refutation | with stated caveats | no independent size or power study | read the test-specific scope | see H2 | pending |

## Findings

## Scale-envelope table

See H2.

## Support-label scope table

See D.

## Journey reports

See B1 and B5.

## Regression of earlier fixes

| earlier id | still reproduces? | close variant fails? | EFA id |
| --- | --- | --- | --- |

## Coverage

| workstream | covered in depth | skimmed | not covered (and why) |
| --- | --- | --- | --- |
| G | Exact binary point ATE checks in progress | refutation guide and point calibration study | No new Monte Carlo size or power estimates pending design review. No full replication of the 401(k) or catheterization empirical analyses. |

## Areas that look sound

Source checks use [Ding and VanderWeele, Illustration and equation 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC4820664/), the authors’ [EValue worked examples](https://cran.r-project.org/web/packages/EValue/vignettes/unmeasured-confounding.html), [Chernozhukov et al., Theorem 2 and Table 2](https://arxiv.org/pdf/2112.13398) and [Dorn, Guo and Kallus, section 4, equation 9](https://arxiv.org/pdf/2112.11449). The empirical papers require fitted nuisance quantities to reproduce their full tables. The binary calculations here use known cell probabilities.

## Open questions

Which refutation verdicts retain their measured operating characteristics beyond the published laws? A deterministic null/alternative pair alone cannot establish that.

