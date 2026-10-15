# RM42a progress and deviation record

Branch `claude/project-thread-3qebl2` in cleverly-tmle. Plan: RM42-plan.md rev 2.1. Reviews:
RM42-plan-review.md, RM42-plan-review-rev2.md, RM42a-impl-review.md (implementation, Opus high).

## Deviations from the code table (RM42-refusal-codes.md)

| site | table code | shipped code | why |
| --- | --- | --- | --- |
| `longitudinal/data.py` censoring return, recurrent event | different_estimand | invalid_declaration | nothing is requested there: the data contradict the declared monotone censoring or absorbing event, a fact about the sample |
| arm targets on a continuous dose (`study.py`, `estimators/tmle.py`) | inference_gap / api_redirection | different_estimand at both | no estimate exists; Shift and MSM alternatives answer different questions (review M3) |
| non-pathwise continuous-dose targets (`policy.py` ties and non-monotone maps, `regimen.py` fixed dose, `study.py` fixed regime) | inference_gap | different_estimand | the requested parameter is not pathwise differentiable; no estimate exists (review M4) |
| estimated declarations (density, rule, Intervention, policy, MSM weights and design) | inference_gap | implementation_gap | the whole fit is refused (review M4) |
| stacked `repeats > 1` | inference_gap | implementation_gap (X53) | the whole fit is refused (review M4) |
| CTMLE `policies=`, `incremental=` | different_estimand | implementation_gap (F5) | the policy mean is fixed; collaborative consistency is the gap (review M5) |
| learned-rule refit in refute | different_estimand | implementation_gap (X11) | X11 (o) tracks a refutation that freezes the fold rules |
| `KNOWN_CTMLE_REFUSAL` | different_estimand | api_redirection | the question is unchanged; TMLE or DRTMLE answers it |
| `methods.py` unknown tmle option | api_redirection | invalid_declaration | a malformed declaration |
| SDR no-fluctuation settings | api_redirection | invalid_declaration | one code with IPSI for the same request family |
| `inference/multiplier.py` second-moment band | built-in ValueError | CapabilityError inference_gap | user-reachable refusal |
| `interventions/base.py` mixed intervention kinds | api_redirection (one site) | split: a mixed set is implementation_gap (X57); a set of only the other kind is api_redirection | a mixed set is a joint request |
| `TimeToEvent(time_varying=)`, `_nuisance.py` continuous-dose companion and nested stops | built-in ValueError | CapabilityError | found by the widened vocabulary scan |

## Roadmap ids after the RM43 merge

RM43 (#298) moved claims to X47-X57. The stale F21 and F5 ids were re-pointed to X53, X50 and X51
(review M1, M2). The derived risk-ratio CDE stop lost F25 (removed by RM43) and F17 became X57.

## Q4 (implementation gaps with no roadmap item)

Proceeding on the recommended option of the 2026-10-14 card ("open grouped items") while Eric's
answer is pending: 87 sites, grouped into X60-X67 (reserved in TRACKER). RM42a does not merge
before Eric answers. Under "amend the rule", the eight items are removed and the gate test changes
to the fixed sentence.
