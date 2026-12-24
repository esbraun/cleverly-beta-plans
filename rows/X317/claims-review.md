# X317 independent statistical claims review

Base b8da26d12e79 through 951d63e3cd1. Revise for one major documentation finding. The saved notebook output awaits execution.

C1 (major). The model-based-over-time tutorial selects GLMs without telling the reader who chooses and validates those learners or pointing to the validation tools (guide/science.md point 4). Both technical pages meet this requirement.

All seven declarations agree with the setups and passing calibration cells. The three studies in plan order have 61/29/24 passing primary rows and 61/58/25 passing positive calibration checks. The three-node difference qualifies independently of both means. Clustered spread1 gates the contrast and treated mean. Width checks add no support. No learner addition, tracking, certification, inference or remainder change. No fits or studies run.

## Remediation

| Finding | Action | Commit |
| --- | --- | --- |
| C1 | Adopted. Teach learner choice and validation and link the tools in the tutorial. | ffa3ade96d6 |
| D1, D2 (docs impact) | Adopted. Replace setup-only claims in reading-output and longitudinal-estimators. | ffa3ade96d6 |

