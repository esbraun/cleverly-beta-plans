# Independent adjudication · Learned-density point shifts

**Extend the evidence for EFA-033. Keep one S1 and its original T21 witness.**
The learned-density row has the same gap in the policy check. It discloses
the positive shifts tested, but omits the cap value and never flags a
departure from the tested interventions. The negative and +3 fits did
warn about extrapolation. The +0.5 fit capped at 1.5 returned the same
support assurance without a warning. I would record all three as
additional examples of the shared scope problem, with these differences
visible. I would neither count a separate S1 nor extend EFA-035.

Reviewed the [protocol](../../external-follow-up-audit.md), [replay](../R-historical-a-results.md#x156-f8--learned-density-and-shift-magnitude)
through plans `299b8879b49accabcea598bc4da7c9fe0985fc7f`,
[original X156-F8](../../library-audit-2026-12-06/findings/X156-F8.md),
[D reconciliation](../D-reconciliation.md#L53), [D2 review](D2.md),
[EFA-033](https://github.com/esbraun/cleverly-beta-plans/blob/299b8879b49accabcea598bc4da7c9fe0985fc7f/external-review/external-follow-up-audit-findings.md#L506-L545) and
[EFA-035](https://github.com/esbraun/cleverly-beta-plans/blob/299b8879b49accabcea598bc4da7c9fe0985fc7f/external-review/external-follow-up-audit-findings.md#L587-L626).
All library references are at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.
This was a static review of pinned sources, committed studies and existing
output. I made no new fits or statistical checks.

## What was actually checked

The [declaration][decl] requires all seven cross-fitted primary verdicts
and the three contrast calibrations with their controls. The [policy list][policies]
has the natural course, +0.5 capped at **5**, +0.5 uncapped and +1
uncapped, fitted together. The [study fit][law] used 3,000 observations,
a normal dose, quadratic outcome regression, a regularized histogram
booster on 40 core bins, three folds and bounds (−7.89, 35.91) fixed
from the law.

The [primary records][primary] and [verdicts][verdicts] include the
four policy means as well as the three contrasts. For example, the
+0.5 mean capped at 5 had coverage 0.95417 with Monte Carlo SE 0.00604
over 1,200 draws. The [19,600-draw calibration checks][props] concern
the three contrasts only. Their noise and shrunken-SE controls add no
other policy. A claim that this row never tested policy means would
therefore be wrong. None of the primary or calibration cells tested a
negative shift, +3 or a cap of 1.5.

## What the user sees

[Worker A](../runs/wave-historical-a.txt) ran the [seeded script](../probes/R/primary_policy.py#L77-L112)
at plans `67c7414a7e3162917920186228e28b691654cf0f`. See the
[recorded commands](../R-historical-a-results.md#L11-L33). The
[shift output](../runs/R-fixed/shift.jsonl#L1-L5) and
[map output](../runs/R-fixed/map.jsonl#L1-L8) are text records. Each
case requests a single policy mean. Every row below returned
`supported` on `T-point-shift-learned-density`.

| Shift | Folds | Mean / SE | Captured positivity warning |
| --- | ---: | ---: | --- |
| +0.5 capped at 1.5 | 10 | 0.22087368 / 0.03244234 | None |
| +0.5 uncapped | 10 and 3 | 0.28366331 / 0.03359667 | 0.1% above observed maximum |
| +1 uncapped | 10 | 0.53823197 / 0.03463746 | 0.2% above |
| −0.5 uncapped | 10 and 3 | −0.11297400 / 0.03163985 | 0.4% below observed minimum |
| +3 uncapped | 3 | 1.92503578 / 0.03881543 | 13.5% above |

The [driver](../probes/R/primary_policy.py#L33-L52) recorded the reason
“Row T-point-shift-learned-density covers this configuration.” followed
by a learner convergence caveat and advice to use `result.assess()`.
That caveat is meaningful. It does not identify an untested intervention.
The [support constructor][status] appends that sentence about rates for
an interval kind and omits it for point-only support. The records give
finite SEs but do not print interval endpoints, status or limits. I
infer the interval claim from the code and reason. I do not claim to
have seen the intervals.

The warnings are substantive. The driver saves 80-character excerpts.
The [full warning code][warn] describes outcome extrapolation and the
conditional support needed for identification. It compares assigned
doses to the observed extremes. It never looks up the study grid. Even
the two measured uncapped magnitudes trigger it on this sample, and the
[registered fit][law] suppresses this expected warning. The warning
therefore cannot tell users whether their shift was studied. It would
be inaccurate to describe +3 or −0.5 as warning-free.

## Does the stated limit settle it?

The strongest defense is the [output guide][guide]. It describes a
setup *like* the user's, with information on the models measured.
The [row][row] names +0.5 capped and uncapped, +1, three folds, the
study law, learner settings, a serious SE caveat for another booster
and the exclusion of in-sample fits. [The appended limit][append] and
[technical reference][maps] expressly allow a Shift with any cap.
A reader inspecting `support.limits` can see that −0.5 and +3 are
outside the listed magnitudes. The [export code][export] also includes
`support_limits` in the data record. The ordinary [summary][where]
only calls out experimental estimates. The [study page][page] does
give the numeric cap 5. This is a deliberate generalization. The
[unit tests][unit] even require that adding a [negative shift][negative]
to the study's classifier input leave it supported.

I agree with D and the replay author on avoiding a duplicate finding.
I would retain these cases in the scope verdict for three reasons.

1. Protocol §§3, 6 and 9 explicitly include the intervention parameter
   range in the validation claim. The label says the row covers this
   configuration, and its generic map limit grants any cap. Listing
   the original magnitudes gives context without identifying a
   particular departure as unvalidated. No scale-aware extension was
   tested. The [design test][limits] pins exactly the declared note
   and the common map sentence as the limits. Neither gives cap 5.
2. The [policy guide][policyguide] makes the cap part of the policy.
   At +0.5, the [assignment][assignment] holds back doses above 1.0
   under cap 1.5 and above 4.5 under cap 5. Even at fixed dose units,
   every dose in (1.0, 4.5] receives a different assignment. The
   [density correction][ratio] reads `density(a - shift.delta)` and
   two cap indicators. Neither the common unit Jacobian nor the same
   learner class makes the interventions interchangeable. A negative
   shift can have symmetric ratio behavior on a normal law. That
   alone establishes no interval evidence for the opposite direction.
3. The limitation is real even if every estimate is correct. The
   [shared map classifier][kind] returns `"shift"` for any Shift.
   The [point check][check] compares only that kind with the [same
   registry entry][shared] used by T21. There is no comparison of
   numeric delta or fixed cap with the row's grid. The [option
   key][key] distinguishes tuned caps and explicitly reads the bin
   count for this cross-fitted route. The 20-bin, classifier and
   in-sample controls lose the row. Scale, Piecewise and doubling
   keep the row but lose support for the map reason. X156-F8's
   original non-shift failure remains fixed.

## Weight of the evidence and disposition

The warning-free cap example is useful for the missing numeric limit.
It does **not** isolate a change from 5 to 1.5 on the study law. The
ten-fold reference here is uncapped. The three-fold comparisons hold
the map form and fitting settings fixed across +0.5, −0.5 and +3 but
use a different law from the study. All these replays use a single
policy and sample-padded bounds, contrary to the [guide's advice][policyguide]
to declare outcome bounds from known support. Restarting the seed-8
noise stream also duplicates W1, placing the outcome in the fitted
polynomial span. No comparison estimates bias, undercoverage, risk of
a positivity violation or the effect of the density learner. The
code establishes the missing selector independently of those choices.

Keep T21's same-scale, fixed-cap evidence as the primary S1 demonstration.
Under §2.3 the common classifier and registry check make this an
extension of EFA-033. Record the learned row's actual positive grid,
its warnings and the omitted numeric cap in the scope table. EFA-035
arises from the distinct in-sample bin option. The stale policy-kind
sentence [already identified by D][stale] does not change these
decisions. An independent study-law check of the numerical cap would
hold the bounds, three folds and full policy list fixed, replacing
only 5 with 1.5 and reading both support records and intervals. No such
paired result is claimed here.

[decl]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/point_shift_learned_density.py#L15-L52
[policies]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/_point_shift_learned_density_law.py#L68-L123
[law]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/_point_shift_learned_density_law.py#L157-L194
[primary]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/point_shift_learned_density/summary.csv#L2-L8
[verdicts]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/point_shift_learned_density/performance-tests.csv#L2-L8
[props]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/point_shift_learned_density/properties.csv#L2-L10
[status]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support.py#L3439-L3511
[warn]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/interventions/policy.py#L5907-L5941
[guide]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#L228-L260
[row]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L719-L747
[append]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L3457-L3470
[maps]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/point-treatment-tmle.md#L3062-L3070
[export]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/inference/influence.py#L2718-L2725
[where]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#L263-L282
[page]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/point-shift-learned-density.md#L17-L30
[unit]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/unit/test_policy_map_label.py#L227-L257
[negative]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/unit/test_policy_map_label.py#L109-L115
[limits]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/unit/test_point_shift_learned_density_design.py#L328-L343
[policyguide]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/policies.md#L25-L51
[assignment]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/interventions/policy.py#L344-L350
[ratio]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/interventions/policy.py#L1961-L1981
[kind]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support.py#L4319-L4320
[check]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support.py#L4449-L4466
[shared]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L3268-L3323
[key]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support.py#L2251-L2285
[stale]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/point-treatment-tmle.md#L3204-L3212
