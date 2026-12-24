# X315 independent development evidence review

**Proceed to implementation of the frozen guarded rule for testing.** No blocking
finding for this step. Keep all twelve owners and existing inference restrictions.
The block-size diagnostic does not establish calibration on this law.

I checked the [rev 2 design](diagnostic-design.md) and [plan](plan.md) against the
committed summaries at plans 1d003629c253, runner checkpoint pin 1e7e0346f0c8
and library fb2d39d7d9ed (analysis.py in tests/diagnostics/x315_block_noise).
Both summary and manifest payload hashes and their links check out. Phase 1
has two keys per law, smoke only. Phase 2 has all 160 keys per law, five laws,
seven routes, root 315202612. The three cohort routes share draws. This is a
summary-level review. I did no refits or checkpoint reaggregation.

## Two required effects

For design I J=1 EY0, use unrestricted 20 minus 160 on log reported SE.
Both one-sided 99% paired t lower bounds clear zero (159 df, critical 2.35003,
MCSE = SD / sqrt(160)). The intersection passes.

| Contrast | Mean | SD | MCSE | Lower | Negative draws | Range |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| D(I) | .045873 | .053682 | .004244 | .035899 | 29 | −.062937 to .249976 |
| D(I) − D(p) | .044914 | .053477 | .004228 | .034979 | 34 | −.063270 to .240062 |

Draw 26 contributes the largest absolute term to both means, .001562 and
.001500 respectively, under 3% of summed absolute moves each. The positive
tails matter but that single contribution cannot account for either sign.
The descriptive 20 minus 80 mean is .028983. No size was selected from it.

The fixed-partition means telescope as .042146 assignment residual plus
.002769 composition plus .000958 remaining grouping. The two-sided 99%
interval for composition is [.000780, .004758], for grouping [−.002431, .004348].
Observed frequency contributes, including composition. The order allocates
interactions and leaves selected levels in place. Neither pure binomial bias
nor zero grouping effect follows. The primary pre-multiplier log SE shift
is .045787, with .000085 from the multiplier. The separate log critical
shift .000122 does not enter the SE test.

## Selection on the population ranking

| H comparison | Transferred mean and two-sided 99% interval | Own minus transferred and paired 99% interval |
| --- | --- | --- |
| 20 | −.002733 [−.025773, .020307] | −.077626 [−.098343, −.056908] |
| 160 | −.002772 [−.036592, .031048] | −.000575 [−.027623, .026474] |
| 20 minus 160 | .000039 [−.024064, .024143] | −.077051 [−.100364, −.053739] |

All transfer checks include zero. No audit trigger. The negative differences
witness selection at 20 and in the change across sizes. Selection at 160
remains unresolved. H concerns centered assignment residual cross-products
with population scores. Its sign and magnitude cannot apportion the fitted
SE change or establish a direction of coverage error.

## Guarded relevance

Every row has 160 numeric pairs and 160 in the all-version intersection.
The thresholds are 160 for primary completeness, 144 elsewhere, at least
80 changed of 160 and strictly positive mean over all numeric pairs.
All pass independently of the verdict flag. Entries below give log SE(20)
minus log SE(Guarded), using log-scale ratio SEs and unscaled end-specific
ATC SEs. Signs are positive / negative / zero. The last column restricts
to supplied inference without a sparse label on either side.

| Owner | Changed | Signs | Mean | SD | MCSE | Joint n and mean |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| I J=1 EY0 | 160 | 131/29/0 | .045873 | .053682 | .004244 | 160, .045873 |
| I J=1 RR | 160 | 128/32/0 | .029643 | .035572 | .002812 | 160, .029643 |
| I J=3 EY0 | 160 | 117/43/0 | .012865 | .020759 | .001641 | 160, .012865 |
| Augmented declared ATE | 149 | 125/24/11 | .009952 | .012303 | .000973 | 0, empty |
| Augmented parametric ATE | 151 | 127/24/9 | .009965 | .012261 | .000969 | 0, empty |
| Augmented booster ATE | 147 | 118/29/13 | .010205 | .013166 | .001041 | 0, empty |
| Medium vs high ATE | 147 | 129/18/13 | .012238 | .011198 | .000885 | 158, .012393 |
| Medium vs high OR | 147 | 130/17/13 | .012310 | .011374 | .000899 | 158, .012466 |
| Medium vs high RR | 147 | 131/16/13 | .012115 | .011557 | .000914 | 158, .012269 |
| Low vs high RR | 147 | 128/19/13 | .009124 | .009878 | .000781 | 158, .009239 |
| Unbalanced ATC lower | 110 | 106/4/50 | .008715 | .011058 | .000874 | 22, .005905 |
| Unbalanced ATC upper | 110 | 105/5/50 | .008765 | .010521 | .000832 | 22, .005213 |

Each component separately reaches its row's changed count, including both
marginals for contrasts, arm 0 for EY0 and treated carrier pair 1:0 for
ATC. Each count equals the pooled branch count. Zeros equal the unchanged
fallback counts. Pre-factor and multiplier mean shifts reconcile in every
row. Keep MOVER component criticals separate and use neither base TMLE SE
nor one-sided bound limits to interpret ATC.

## Branches, errors and limits

Both design I routes always pool. Cohort fallbacks for declared, parametric
and booster respectively split into 10/8/10 marginal and 1/1/3 pair sparse
vetoes. Multi-arm has 2 marginal and 7 + 4 oriented pair vetoes.
Unbalanced has 2 insufficient-carrier, 7 marginal sparse and 41 pair sparse
fallbacks. These are fit-wide reasons, distinct from target status.

Across all 26 route-target combinations, every version was numeric, with
no recorded refusal, lost reading or status change from 20 to Guarded.
Estimate, truth and nuisance summaries agree between those versions.
Unrestricted 160 would move 41 sparse ATC readings per end to influence
curve and one the other way, seven sparse ATE bound readings per end to
influence curve and two sparse readings per multi-arm owner to influence
curve. Keep the veto in both directions.

All augmented owner readings remain sparse plugin numbers. There is no
supported-subset result there. Each ATC end retains 138 sparse readings,
so its numeric mean gives limited information about supported fits.
Relevance tests movement, with increases on some draws in every row.
It establishes neither improved error rates nor safety. Require the plan's
implementation checks, independently reviewed fresh sparse and changed-fit
safety studies and registered evidence before any release decision.
