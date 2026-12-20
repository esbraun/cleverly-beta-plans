# Correct-GLM SNMM signals · independent findings review

**Keep one S1, EFA-048.** Both signals survive a review of the law,
estimator, selection and committed readout. They supply separate evidence
of residual [X165-F10](../../library-audit-2026-12-06/findings/X165-F10.md)
undercoverage among supported pointwise intervals. The GLM conditional
means are correctly specified here. A user can still receive either
interval without a weak-identification warning. Under this extreme parent
law a supported interval issues on only about **0.0682%** of samples.
The exposure is rare and the conditional shortfall is about 1.7 to 1.8
percentage points. Keep both facts next to the severity.

The [audit](../../external-follow-up-audit.md) §§4, 6, 9 calls for S1 on
supported undercoverage and for deduplication of an incomplete fix.
Attach this new experiment to the [existing finding](../R-long-X165-results.md)
with its own denominators and verdict. It addresses the nuisance
specification objection on a different law. It cannot confirm, invalidate
or alter any r04b decision. Avoid pooling, counting a second root cause,
or implying that the old 68% result persists. Keep the two-fold issue,
the identification bypass and the separate assessment prompt out of
these tests.

## Reproduction status

Library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, collection worker
`cfe7b784d25767c2b1d0fadeb103c307d7453608`, completed collection
`8930989cf6dc1cdca012b52daedde753d970ce64`, [GCP readout](../runs/R-sn-main/read.jsonl)
at `f520f184bff08cfcb7f12914fdc068520dfb40e5`. The [declaration](../R-sn-correct.md)
and [assignment](../briefs/R-sn-main.md) fix the two commands, streams
and decisions. The worker dispatcher blob `0d433120d142aeff1ff13f2baa0c9f7337209f7a`
matches the stamp. The readout has status zero, empty stderr, a 360-chunk
manifest, no holds and a complete terminal record. The [environment](../runs/wave-long-sn-read.txt)
records Debian 12 x86_64, Python 3.13.18 and cleverly 0.2.11.

I reviewed the committed readout and code without running any probes.
The coordinator ran the [independent recount](SN-glm-recount.py) on
[GCP](../briefs/R-sn-glm-recount.md) at 1f99fa71f55. All four
[records](../runs/R-sn-main/recount.jsonl) at 92c024f95d8 agreed.
Both hit counts, the five split refusals, h and b matched. The command
finished with zero status, empty stderr and two verified packets.
It authenticates the readout, ordered compressed ledger and both sets
of chunk logs, verifies all IDs, counts, split refusals and issuance,
then counts only the two full tail endpoints from public limits.
The exact cutoff uses integer weights $\binom mj 19^j$ on denominator
$20^m$. No reader imports, refits, replay of random numbers, resampling
or additional performance analyses. The sampler, wiring and bootstrap
checks below are from the first reader.

## Could the law or truth be wrong?

The eight probabilities in [sn_correct.py](../probes/R/sn_correct.py#L43-L58)
factor as a fair binary W, A=A1 with probability p=.25+.5W and B=A2 with
probability .5 when A=0 and r=1−2d when A=1, d=.0005141505829491666.
The dense control sets r=.5. Independent treatment innovations and
independent standard normal U,V give L2=W+A+U and
Y=W+L2+A+(.5+.7A)B+V. Thus Y(a,b)=2W+U+V+2a+.5b+.7ab.
With future treatment set to reference zero the first effect includes
the change in L2, giving 2. At time two the effect at A=1 minus that at
A=0 is .7. The second intercept is .5 and the always versus never
contrast is 3.2. These identities hold per person for fixed innovations
and survive sample selection. The parent law has sequentially independent
assignment given history and strictly interior probabilities.

I checked all fitted means against `src/cleverly/longitudinal/structural.py:517–610`,
`src/cleverly/learners/glm.py:75–144` and the
[fit call](../probes/R/sn_main.py#L35-L75). At node one the means of
A, B and AB given W are p, .5(1−p)+rp and rp. The mean of Y is
2W+2p+.25(1−p)+1.2rp. Binary W plus an intercept spans each mean on
its fitted link. In particular AB gets its own fit. At node two the
logit of B is A logit(r) and the mean of Y given W,L2,A is
W+L2+A+.25+(1.2r−.25)A. The code multiplies the fitted B mean by the
known A for AB. All are in the stated main-effect classes. Correct
Gaussian regression refers to the conditional mean. The marginalization
over treatments can leave mixture errors.

U prevents linear aliasing at node two. The own treatment residual
second moments are .1875 for A and a sum of outer products on (1,0)
and (1,1) weighted by .125 and .5r(1−r) for B. Both weights are positive
on this fixed law. This supports the population identification argument.
It gives no finite-sample guarantee for a logit estimated from very few
exceptions. The correct means refer to the iid parent law. Conditioning
on admission can induce dependence within a sample and changes the
distribution of fitted nuisances. No rate claim for selected samples
is needed to count coverage conditional on issuance.

## Could selection explain away the comparison?

For the second-node feature vectors the two A strata parameterize
separate contrasts. With counts u,v, each contributes uv/(u+v) in
its own contrast coordinate. The enforced `CELL_INFORMATION_FLOOR = 5`
is checked after missing levels and before fitting
(`structural.py:197–210,1657–1659,3032–3109`). Hence K=count(A=1,B=0)
must exceed five. One split also checks level presence in each training
complement (`structural.py:2127,3363–3392`). The full-sample information
threshold does not apply separately to every training fold.

Under iid sampling P(A=1,B=0)=d. Conditional on K, all hit locations are
equiprobable, and states inside each group are independent draws from
its normalized masses. The [generator](../probes/R/sn_correct.py#L189-L220)
draws K from the truncated binomial, samples both groups with replacement,
permutes, then appends independent noises. The split uses a separate
seed. This is the parent distribution restricted to K≥6. As every
issuance I implies K≥6, P(cover | I,K≥6)=P(cover | I). Across independent
attempts the hit count conditional on m issued has the binomial law for
this last probability. No coverage weighting is missing.

The [reader](../probes/R/sn_main_read.py) reconstructs the discrete draws
and split counts and checks the control mutations. Two-sided sampler
p-values were .464 for 13,670 sixes, .633 for five clumped samples and
.168 for 74,195 W=1 among 98,676 rare rows. All three broken controls
rejected. The only losses were training `DataError`s with all six hits
held out together. Fold 0 had data seeds 73166541 and 73170721, fold 4
had 73167949 and 73173193, and fold 2 had 73180257. Retain all five
in flow and exclude them from m. There were no crashes, withholdings
or experimental issues. Conditional issuance was 15,995/16,000.
Multiplying by P(K≥6)=.000682492276 gives population issuance
.0006822790, MCSE .0000000954, exact scaled 95% limits
[.000681995,.000682423]. This says little about issuance in other populations.

## Could the reported decisions reflect the wrong interval or test?

`structural.py:1476–1483` defaults to one split and alpha .05. The
[collector](../probes/R/sn_main.py#L22-L74) stores `e.std_error` and
`e.ci` separately from diagnostics and the frame. The reader requires
agreement and counts inclusive hits from unrounded public limits.
`src/cleverly/inference/influence.py:1934–1944,2554–2574` and
`docs/technical-reference/inference.md:97–119` describe the skew-widened
t. Its containment guarantee for SNMM coefficients is distinct from
exact finite-sample calibration. The test concerns the shipped pointwise
interval, with no simultaneous-band or per-tail claim.

| Primary endpoint | Hits / issued | Coverage | MCSE | Exact marginal 95% limits | Half-width hits |
| --- | ---: | ---: | ---: | ---: | ---: |
| A1 intercept, truth 2 | 14922 / 15995 | .93292 | .00198 | .92893–.93675 | 11188 |
| A2 modifier on A1, truth .7 | 14908 / 15995 | .93204 | .00199 | .92803–.93589 | 11228 |

The prespecified one-sided Binomial(m,.95) cutoff at .0002 is h=15,095.
The near region extends 27 hits either way. Both counts are strictly
below 15,068, so both signal directly. No 4R look is triggered. The
.0008 family bound allows two targets and at most two tests each,
without independence of the endpoints. It applies to this family only.

Bias was −.00174 and .00089 with MCSEs .00328 and .00327. Mean SE/SD
was .87126 and .87181 with 99% bootstrap limits [.85769,.88528] and
[.85798,.88585]. These ratios alone cannot establish undercoverage.
The stored 10,000 whole-attempt resamples per law reapply masks. Both
half-SE upper limits are below .443. Both shifted standardized bias
lower limits exceed .47 and shifted RMSE rises. The paired controls
passed throughout. The [score reconstruction](../probes/R/sn_correct.py#L223-L266)
checks the upper triangular system and propagated influence curves
against `structural.py:655–760`. Omitting the later block changes the
first curve. It shares the node-two logit learner and cannot independently
validate that solver or diagnose the cause of the coverage loss.

Dense hits were 1894, 1902, 1877 and 1904 out of 2000 in declaration
order. The two secondary rare-law totals were 15186 and 15103 of 15995.
These are descriptive, as are the K strata. In particular the dense
second intercept and rare regimen results argue against claiming all
other intervals are calibrated. No warned subset had a denominator.

## Could this just be a documented limit?

The key in `src/cleverly/_support.py:2824–2863` has no thin-cell option.
`src/cleverly/_support_rows.py:6804–6822,6867–6899,6906–6914` licenses
`G42.two_nodes`. All issued rows show `supported`, `influence_curve`
and the generic rate caveat. No captured fit warning occurred.
`structural.py:3444–3486` warns if `value < margin` for a fitted
residual ratio, default .01. That ratio divides a residual second
moment by the feature second moment times marginal coding variance.
A few unexpected outcomes can clear it in a cell with little information.
The reader verified the ratios and warning correspondence. Other
diagnostics may still be informative.

I checked the §4 limits pages, including both structural method evidence
pages. The material qualifications are in
`docs/technical-reference/structural-dynamic-effects.md:221–226,302–324,340–371,499–512`.
They explicitly require nuisance rates and average positivity, report
five-fold coverage .934–.954 and explain the weak-identification warning.
They also say the fit “refuses cells too thin for that asymptotic reading”
and that each row licenses the Wald interval. The method evidence
(`structural-nested-mean.md:479–483,568–579`) treats SP as diagnostic.
The five-fold companion (`structural-nested-mean-repeated.md:11–31`)
measures the finite calibration laws. Neither the point-of-use reason
nor the ratio warning alerts this user to the residual shortfall in
admitted discrete cells or the risk to the earlier blip.

The decision study's G1 requires an exact 99% interval inside [.92,.98]
without an SE gate (`tests/studies/snmm_few_folds.py:100–107`). Its
r04 five-fold GLM row at n=2000, band [5,10), already reports 6756/7200
=.93833, SE/SD .89258 and a pass
(`tests/canonical/snmm_few_folds/primary/cells_final.csv:723`).
The shift is −5.8 (`tests/canonical/snmm_cell_floor/tune/tuning.csv:68`).
That grid makes treated rare on A=1, while the positive complement
grid makes untreated rare on A=0 and measures the intercept
(`tests/studies/snmm_cell_floor.py:477–510,557–565`). Neither measures
this parent law. A nominal alarm can coexist with passing that tolerance.

**Recommendation.** Flag limited calibration near the discrete floor
on the affected interval and earlier coefficients that depend on it.
Reassess the support boundary against correct-mean sparse-cell evidence.
The study selects no new cutoff and establishes no particular variance
implementation error, failure of an asymptotic theorem or general
undercoverage for five folds.
