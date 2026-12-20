# Learned-density shifts · independent evidence-scope review

**Confirmed S1 for the intervention scope of the label. Expand EFA-033 to
cover both point rows.** The warning-free example is a +0.5 shift capped
at 1.5. The row names +0.5 capped, omits the tested cap of 5 and expressly
keeps support for any cap. At the study's three folds, changing only the
uncapped shift from +0.5 to −0.5 or +3 also preserves the affirmative
support reason. The warnings concern extrapolation. None tells the user
that the intervention is outside the calibration grid.

I disagree with the recommendation in [D-reconciliation](../D-reconciliation.md#L53)
and the [historical reading](../R-historical-a-results.md#L410) to leave
this as background. It is a separate affected row with its own licensing
study and an overlooked fixed-cap mismatch in the original p08. The point map check is shared with
[EFA-033](../../external-follow-up-audit-findings.md#efa-033-t21-presents-a-larger-capped-dose-shift-as-checked-by-the-smaller-shift-study).
Under [§2.3](../../external-follow-up-audit.md#23-fan-out-procedure) count
the common cause once. Include the learned row in the finding, scope table
and X156-F8 close-variant entry. Keep EFA-035 separate.

## What was measured

I read the pinned library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`
and the existing A/B records run from plans `67c7414a7e3162917920186228e28b691654cf0f`.
No additional fit or simulation. The [archived law declaration](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/_point_shift_learned_density_law.py#L68-L99)
and lines 111–125, 159–174 specify one normal-dose law at n = 3,000,
three folds, 40 core bins, a regularized booster density, quadratic least
squares and declared bounds (−7.89, 35.91). Natural course and three
interventions were measured.

| Registered policy mean | Primary coverage | Reported Monte Carlo SE |
| --- | ---: | ---: |
| +0.5 capped at 5 | 0.9542 | 0.0060 |
| +0.5 uncapped | 0.9533 | 0.0061 |
| +1 uncapped | 0.9517 | 0.0062 |
| Natural course | 0.9450 | 0.0066 |

Each mean has 1,200 draws in
[`summary.csv:5–8`](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/point_shift_learned_density/summary.csv#L5-L8).
The three 19,600-draw positive cells and six controls in
[`properties.csv:2–10`](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/point_shift_learned_density/properties.csv#L2-L10)
test **contrasts** against natural course. The replay asks for single
policy **means**. The original study did measure means, so the gap concerns
which policy was tested. Exact shift arithmetic at two boundaries
(`tests/discrete_law_shift.py:64–80`) cannot supply interval calibration for
a learned density on an unmeasured intervention.

## What the analyst saw

The [driver](../probes/R/primary_policy.py#L75-L107) uses a single
`ModifiedTreatmentPolicy([pol])`, n = 3,000, data seed 8, fit seed 4 and
the same learner specifications. The following [shift](../runs/R-fixed/shift.jsonl)
and [map](../runs/R-fixed/map.jsonl) requests all returned **supported** on
`T-point-shift-learned-density` with ratio density, 40 bins and cross-fitting.

| Shift | Fixed cap | Folds | Mean / SE | Recorded warning |
| ---: | ---: | ---: | --- | --- |
| +0.5 | 1.5 | 10 | 0.220874 / 0.032442 | none |
| +0.5 | none | 10 and 3 | 0.283663 / 0.033597 | 0.1% above observed maximum |
| +1 | none | 10 | 0.538232 / 0.034637 | 0.2% above |
| −0.5 | none | 10 and 3 | −0.112974 / 0.031640 | 0.4% below observed minimum |
| +3 | none | 3 | 1.925036 / 0.038815 | 13.5% above |

The recorded reason begins “Row T-point-shift-learned-density covers
this configuration.” It then conditions the interval on learner convergence
and directs the analyst to `result.assess()`. The driver records distinct
80-character warning excerpts, up to four, and the reason, row and label
(lines 34–51). The `PositivityWarning` template
(`src/cleverly/interventions/policy.py:5907–5940`) explains outcome-model
extrapolation and conditional support, including why an upper cap cannot
prevent a lower excursion. This is material advice for +3 and −0.5. The
measured +0.5 also triggers it. It makes no statement about which shifts
received coverage checks. The empty warning list at cap 1.5 gives a direct
case without this caveat.

I checked the [actual registered limits](../runs/D/grid_rows.jsonl#L33)
separately. The A/B probe did not print limits, summary, CI or inference
status. The following surface details come from the pinned implementation.

* `_support_rows.py:719–747,3316–3323,3466–3467` names the positive
  magnitudes, capped and uncapped +0.5, three folds, law and learner caveats.
  It adds “a Shift with any cap or the natural course keeps the label”.
  This helps a careful reader detect the missing sign or magnitude. Even
  that reader cannot recover the measured cap from the limits.
* `_support.py:3503–3511` attaches those limits to the affirmative record.
  `inference/influence.py:2718–2724` and `estimators/base.py:1516` carry
  `support_limits` to the frame. The default summary adds the support
  column and reasons for experimental results
  (`_summary/_estimates.py:282–284,351–355`,
  `estimators/_point_summary.py:1119–1120`). Do not claim an explicit
  “supported” heading in an all-supported summary.

## Adjudication and counterevidence

[The user guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#L230-L241)
describes a setup like the user's and tells readers to inspect limits.
The [study page](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/point-shift-learned-density.md#L19-L25)
gives cap 5. The documented map rule also accurately describes the
implementation. Those are real qualifications under §4. They do not
resolve the omitted cap at use or flag an unsupported intervention in
the label. [The point reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/point-treatment-tmle.md#L3015-L3041)
expressly treats a fixed cap as part of the policy. At dose 2 the +0.5
rule leaves 2 unchanged under cap 1.5 and assigns 2.5 under cap 5.
Similarly, changing the sign or size changes the prediction and density
evaluation points even though all shifts have unit Jacobian.

[Sections 3, 6 and 9](../../external-follow-up-audit.md) expressly cover
the intervention and its range. They make an unmeasured supported label
an S1 without requiring a numerical error. The learned and known point
rows share `_support.py:4319–4320,4449–4466` and
`_support_rows.py:3281–3288`. The selector compares policies by map type
only. Require a row-specific validated range that accounts for dose scale
and cap or downgrade unsupported departures and state the tested grid at
use. A universal cutoff in raw dose units would be unjustified.

Three versus ten folds changes training fractions and the row does not
gate that count. Retain this as a scope-table dimension. The row states
three and `docs/technical-reference/cv-tmle.md:180` disclaims a general
fold-count key. The three-fold comparisons already isolate the shift
change. The cap comparison at ten folds is against uncapped +0.5 on the
same frame, without a paired cap-5 fit. It establishes reachability.
The probe uses a different law and sample-padded bounds. Reusing seed 8
makes the added noise exactly W1, putting the outcome in the learner's
span. Agreement across estimators cannot show calibration. No bias,
undercoverage, wrong estimate or causal identification failure follows.

[X156-F8](../../library-audit-2026-12-06/findings/X156-F8.md) already
mentioned −0.5. Its three non-shift maps now correctly lose support.
The additional +3 witness and missing fixed cap concern variation within
the accepted class. Across [20 bins](../runs/R-fixed/bins20.jsonl),
[in-sample](../runs/R-fixed/insample.jsonl) and
[classifier](../runs/R-fixed/classifier.jsonl), all 18 supplemental
and three corresponding map controls read experimental. The out-of-fold
key explicitly checks bin count (`_support.py:2254–2275`). EFA-035's
in-sample known-density bin defect does not extend to these observations.
