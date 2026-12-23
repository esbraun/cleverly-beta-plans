Verdict — merge after fixes.

Blocker 0 · Major 0 · Minor 3 · Nit 0

X273 implementation review against [scope](scope.md), [plan rev 2](plan.md) and
[claims review](claims-review.md). Reviewed library
`bdeda5662418857d758475b5b8d540aefb53ce54...da05d3937faca9986e0d4a026b1702b0092a5f55`.
Static review on Windows. The row owner runs the checks and deliberate mutations on GCP.
No local tests, studies or artifact changes. See the PR body for execution results.

## Verified, no finding

- **Cells and estimand.** The five C10 rows in _support_rows.py:2583–2646
  match the ATE requests in canonical_ctmle_derivative.py:109–113,278–296
  and the single scored difference in ctmle_derivative_properties.py:179–220,346–356.
  Confirmed against the evidence page lines 139 and 142–145 and recorded-before.md:112.
  The binary R check cannot license three-arm contrasts. Multi-arm calibration
  scores 1 minus 0. The treatment-correct check requires bias and SE scale only.
  No new coverage numbers, study, comparator or rerun needed.
- **Mixed reports.** _support.py:5410–5425,5485–5504 applies the binary
  projection only after a miss, with native ATE in the restricted stem set.
  It keeps the other axes, conditions and learner mapping and restores P1/P2
  before evaluating bounds. A binary RR alone stays unmatched. The three-arm
  envelope retains P2 but loses automatic derived support. No other engine changes.
  CausalStudy.identify takes one typed request (study.py:7225), so mixed tests
  belong at CTMLE.fit. Both APIs exercise each singleton on all five designs.
- **Identity.** After cache lookup the actual reference and axis determine the
  forward alias. A reversed binary ATE still renders as ate but loses its license.
  Duplicate or missing labels, absent or repeated ATE, an alternate reference,
  a label containing ' vs ' and an unmeasured arm rendering like study arm 1
  cannot obtain credit by spelling. No parsing of labels in the new logic.
- **Completion.** _support.py:3800–3840,3962–3981 and _arm_leverage.py:926–980
  separate withheld points from intervals. A forced point kind cannot license
  a shown interval. Dense finalization requires a single corrected draw, signed
  arm blocks, the correct scale, alpha and reference plus matching components.
  influence.py:2248–2278,3515–3535 preserves both the correlated MOVER rule
  and its native identity fallback. No averaging or change to the curve, sign,
  observation mask, fold, cluster or variance calculation. The difference still
  subtracts arm curves and their product remainders. No estimated-index term.
  Two private inconsistent-input cases are listed below.
- **Propagation.** tmle.py:1392–1417,5167–5180,8951–8979,9584–9609 leaves raw
  retargets, draws and score restamps provisional. CTMLE refuses cv_evaluation
  (ctmle.py:2644) and pooled targeting has no separate fold report. The generic
  CV reports receive provisional stamps only. Components are raw means, never
  finalized as differences. Arm support survives before_target_check unchanged.
  Band and combined derived checks require kinds that no C10 row grants.
  The tests exercise a renamed contrast, summaries, frame, plot notes,
  persistence and re-sweep. No new plot, assessment, refusal or exemption.
- **F44 and sweeps.** _arm_leverage.py:331–344,491–519 uses both operands
  even at reference zero. Seeds 78021 and 420613 isolate arms 2 and 1,
  and the 100/1450/1450 control isolates arm 0. Independent counts, minima,
  F44 citation, note, target reason and dense sibling are discriminating.
  Both _retarget_leverage callers pass their actual requests. The bound grid
  reuses each draw's fluctuation and stored conditions. The sensitivity ratio
  passes only rr. Controls cover fitted endpoints, narrower bounds, sparse and
  unsolved sweeps and missing provenance.
- **Shared tests.** test_support_rows.py:1077 replaces a now false blanket grant
  with cell-specific named positives and target, kind and provisional negatives.
  The old alpha and limits checks remain. tests/tiers.py:441 is required because
  the new behavior tests import study helpers. They stay on every interpreter.
  No threshold, floor, red-cell acceptance, exemption, time budget or artifact
  changed. The unrestricted test double exposes the prior false positive and
  checks numerical invariance with tolerances. No version-specific API added.
- **Documentation and nuisances.** The two updated pages distinguish targets,
  historical interval evidence and F44. Checked all seven draft waivers against
  pull-requests.md:122–134, testing-strategy.md:136–150, index.md:64,
  inference.md:506,791, point-treatment-tmle.md:870, assessment.md:769–808
  and sensitivity.md:434–508. No CI rule, inference construction, option,
  diagnostic availability or sensitivity calculation changes. No map narrowing.
  The only new learner classes are regression fixtures. Reclassification forwards
  the existing mapping. No new learner, tracking, certification or recommendation.

## Findings

1. **Minor, repaired.** _support.py:3456 and estimators/tmle.py:2760,7745
   corrupted the Díaz citations in unrelated docstrings. Restore the original
   characters. Verified all three restorations at `2a3fe705f046b78aa50f2c3c3104cc860f7e6783`.
2. **Minor.** _support.py:3800. A completed estimate copied with
   `rule_widened=True` still passes under the original classification even
   though influence.py:2535,2845 changes its interval margin. The public
   stopping option is already keyed apart. Reject this inconsistent private
   input and pin it beside the alpha mutation.
3. **Minor.** estimators/tmle.py:5265. A malformed private draw
   `{"mean": None}` passes the membership check despite _targeted_outcome
   returning None and _residuals falling back to nuisance predictions.
   Require a non-null mean fluctuation with targeted outcome and include this
   case beside the empty-map negative. Both ordinary public callers supply
   typed fluctuations.

## Remediation

| Finding | Decision | Commit and check |
| --- | --- | --- |
| 1 | Adopted | 2a3fe705f04 restores the three citations. The production diff has no remaining changes to non-ASCII text. |
| 2 | Adopted | e33c2dac632 rejects widened intervals on the contrast and its component arms. The procedure test mutates each. |
| 3 | Adopted | 2c7ec2eab7c requires a mean fluctuation with a targeted outcome. The completion test checks both missing inputs. |

Merge 7e728dbbc71 retains X302's count explanations and the independent C10 completion check. The second review covers the resolution and the three fixes.
