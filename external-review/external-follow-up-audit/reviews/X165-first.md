# X165-F10 independent first-look review

2026-12-19 · Library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` ·
[Reader deposit](../runs/R-long-x165/read165.jsonl) at
`ed043ba98f4079fa1f14bca3a21772c5c33ab1c6`.
Source and deposited-record review only. No local processing, rerun or launch.
I rely on the deposited manifest for byte and attempt verification. This review
does not supply the independent rerun required for a serious finding.

**Decision.** Resolve both inspection flags as documented training-fold refusals.
Keep the first look unchanged. One independently reviewed 16,000-attempt
tail confirmation is required for two coefficients. No confirmed new S1/S2.
The historical example now refuses throughout. The new sampling result measures
the rare cases in which an interval is actually shown.

## Census and conditioning

I checked the [declaration](../R-long-sampling.md), [pilot](../R-long-sampling-results.md),
[worker brief](../briefs/R-long-sampling-x165.md), [reader brief](../briefs/R-long-read165.md),
their generators, transport, classification and readout against the
[original probe](../../library-audit-2026-12-06/evidence/X165/probes/r04b_snmm_weak_warned.py)
and pinned source. The [worker](../runs/wave-rmain-x165-a.txt) used plans
`89e12e53d3abb79a8ae1d79d8271e8552b6fa438`. The [reader](../runs/wave-long-read165.txt)
used `7ac06e1c508` with the approved reader unchanged. Both ran on Debian 12,
8 vCPU, 31 GiB, Python 3.13.18, cleverly 0.2.11, NumPy 2.5.4, SciPy 1.18.1,
pandas 3.1.1, sklearn 1.9.1, native pools at one.

The reader checked all 12 command logs, publication and verification digests,
metadata and exact ordered seeds before filtering. Its manifest and completion
agree on 204 chunks of 50 attempts. The [worker inventories](../runs/R-long-x165/logs/rmain-x165-a/)
agree with the reader on all four flows. No crash, withheld or experimental
return, or recorded warning. Each return gives four supported issued
`G42.two_nodes` estimates with `influence_curve` status and `skew_t` limits.
The stored triple is diagnostic. The worker asserts exact public accessor equality
on issuance (`probes/R/long_sampling.py:114–135`). The reader cannot repeat that
assertion or reconstruct individual fold assignments from the summaries.

| Stream | Attempts | Refusal | Issued per target |
| --- | ---: | --- | ---: |
| Historical 500–699 | 200 | 73 missing level, 127 information floor | 0 |
| Tail, c=6.4 | 4,000 | 2 training splits | 3,998 |
| Ordinary, c=4 | 4,000 | 136 information floor | 3,864 |
| Ordinary, c=0 | 2,000 | none | 2,000 |

Data seeds 30700406 and 30701372 both report that all identifying rows
fell in fold index 4. The training complement therefore lacks A2=0 on
A1=1. This matches `src/cleverly/longitudinal/structural.py:3363–3392`
and `docs/technical-reference/structural-dynamic-effects.md:499–500`.
The reader at lines 213–224 recognizes only full-frame missing/floor failures
automatically, hence the hold. Keep both attempts in flow and bootstrap,
outside issued denominators, with no replacements. Preserve the raw hold.

With binary A1 the two node-two feature vectors (1,0) and (1,1) span
both cells. Their cell-contrast informations reduce to uv/(u+v), as at
`structural.py:3032–3109`. For K=count(A1=1,A2=0) in 1…5 this is
strictly below five. Zero lacks identification. Every valid return thus
requires K≥6, even though a split can still fail. This is specific to the
original coding. The pilot exercised both boundary sides.

The generator draws the truncated binomial count, samples original histories
within each indicator class, randomizes placement and then adds independent
outcome noise. Stopping the history batches uses only the indicators.
The reader's separate quadrature gives p≈.000514150583, P(K≥6)≈.000682492276.
Before filtering, 3432/4000 had K=6 (.858, MCSE .00552), expected .856389,
two-sided p=.7868. The stuck control gives p≈6.8e−270. No below-six return.
With I denoting issuance, conditioning on K≥6 is redundant given I.
Only issuance is multiplied by the tail mass. The estimated population
issuance is .000682151 (MCSE .000000241, exact scaled 95% limits
.000681260–.000682451). The 99.95% conditional issuance should never be
described as the ordinary user's chance of obtaining inference.

## First look

Setting A1=a, A2=b gives Y=2W+U+V+2a+.5b+.7ab. The fixed-noise
differences establish all four original targets even under selection.
The reader uses inclusive public-equivalent endpoints and one denominator
per target. Counts below are hits with coverage and plug-in MCSE in parentheses.

| Target | Tail, m=3998 | Milder, m=3864 | Dense, m=2000, descriptive |
| --- | --- | --- | --- |
| A1 intercept 2 | 3748 (.93747 ± .00383) | 3669 (.94953 ± .00352) | 1895 (.9475 ± .00499) |
| A2 modifier .7 | 3743 (.93622 ± .00386) | 3653 (.94539 ± .00366) | 1895 (.9475 ± .00499) |
| A2 intercept .5 | 3803 (.95123 ± .00341) | 3673 (.95057 ± .00349) | 1907 (.9535 ± .00471) |
| Regimen difference 3.2 | 3792 (.94847 ± .00350) | 3655 (.94591 ± .00364) | 1889 (.9445 ± .00512) |

At the declared .0002 lower-tail cutoff, h=3747 and 3620 respectively
for tail and milder. The two tail deviations +1 and −4 are both inside
the near region of about 13.8 hits. Only the A2 modifier signals at first
look. No other primary is near. The nominal 95% Monte Carlo intervals for
the first two coverages are [.92951,.94478] and [.92819,.94360].
Their mean SE/SD ratios are .890 and .893 (99% bootstrap [.862,.919]
and [.865,.923]), with biases −.00010 and −.00139 against MCSEs .00639
and .00640. The interval widens beyond a Gaussian Wald calculation.
A low SE ratio alone therefore cannot establish a coverage defect. Neither
the other endpoints nor the ordinary streams establish uniform validity.

I found the resampled sufficient statistics equivalent to whole-attempt
resampling with fresh mask counts in each of 10,000 replicates. The
half-width and half-SE mutations and fixed half-SD shift meet the stated
tests for all eligible masks. For example, half widths reduce the two
tail hits to 2840 and 2828. Identical quiet and issued masks supply no
independent replication. The two blips also share the weak cell.

## What could refute a library interpretation

The [original X165-F10](../../library-audit-2026-12-06/findings/X165-F10.md)
47 pre-floor successes do not survive replay. This five-fold question is
distinct from F10b's few folds and [R-101](../R-continuation.md)'s recoding.
The pin already documents coverage .934–.954 on the five-fold grid
(`structural-dynamic-effects.md:303–309`). In
`tests/canonical/snmm_few_folds/primary/cells_final.csv:723`, r04,
n=2000, glm_k5, [5,10) gives 6756/7200=.93833, exact 99% [.93067,.94541],
SE ratio .89258 and passes the [.92,.98] rule
(`tests/studies/snmm_few_folds.py:100–107`). That band pools admitted
draws, including credits. Its r04 grid is nonpositive, making **treated**
rare (`tests/studies/snmm_cell_floor.py:477–483,499–503,557–560`).
Here the **untreated** level is rare on A1=1 at fixed positive c.
This is new evidence on the other tail. Rejection of exact .95 would
remain compatible with the published tolerance.

The stronger objection is nuisance specification. The support reason
mentions the rate condition. See `src/cleverly/_support_rows.py:6795–6823,6907–6914`,
`structural.py:554–610` and `structural-dynamic-effects.md:122–175,221–226,365–370`.
Both own treatment logits are correct. But the node-two Gaussian regression
targets W+L2+A1+(.5+.7A1)expit(.5L2+cA1), nonlinear in L2. Node one
also needs nonlinear conditional means of Y, A2 and A1 A2 given W.
The point-consistency provision for own-treatment regressions does not
establish the documented interval rate condition. A fresh signal would
establish an operational shortfall for this workflow. It cannot by itself
identify a variance-code error or a failure under correct nuisances.
No warning was emitted, but the positivity warning tests a fitted
residual ratio (`structural.py:3444–3483`), not the true rare propensity.

## Coordinator actions

1. Preserve this look and use one fresh reviewed tail sample, 16,000
   attempts starting data 35700000, fit 36700000 and bootstrap 37700000.
   Recheck census, sampler, split refusals, statuses and controls. Apply
   the same exact rule to the new supported issued m separately for the
   A1 intercept and A2 modifier only. Require the fresh test itself to
   signal for each. No pooling, third look or new endpoints. Independently
   reconcile hit counts and binomial cutoffs from the frozen GCP records
   before any serious finding. Check public limits against frame limits
   on prespecified independent wiring fixtures, without reusing study IDs.
2. For attribution, propose a **separate, independently reviewed GCP law**
   before any S1. Preserve n=2000, five folds, the same GLMs, blips, L2
   and Y. Draw W Bernoulli(.5), A1 with p=.25+.5W, then A2 with
   probability .5 for A1=0 and r=1−2×.0005141505829491666 for A1=1.
   This preserves the K distribution. Every node-one nuisance is saturated
   on binary W. In particular E[A2|W]=.5(1−p)+rp, E[A1 A2|W]=rp and
   E[Y|W]=2W+2p+.25(1−p)+1.2rp. Node two has logit(r)A1 and
   E[Y|H2]=W+L2+A1+.25+(1.2r−.25)A1. All GLM means now lie in model.
   Draw conditional histories directly from the eight joint masses
   of W,A1,A2 split by the rare indicator, then draw independent U,V.
   Verify the table, conditional K sampler, boundary controls, split
   losses and all nuisance identities independently. Propose 16,000
   tail attempts (nominal MCSE ≈.00172 at full issuance), 2,000 ordinary
   r=.5 dense controls and the same endpoint mutations. Freeze disjoint
   seeds, an excluded pilot, exact power and separate two-target error
   budget with near-line 4R reserve in a new brief before launch.
   This asks whether a comparable floor fails with correct nuisances.
   It cannot change the r04b decision or isolate a causal effect of
   learner choice. Report it separately even if it gives no alarm.
3. **X164 q05-a is eligible for coordinator release for transport only**
   at the original approved worker revision `89e12e53d3abb79a8ae1d79d8271e8552b6fa438`.
   Its [brief](../briefs/R-long-sampling-x164.md) and binding isolate
   chunks [0,200), seeds 220000–220199, two windows and 2,400 fits.
   No statistical dependency on the X165 confirmation. Verify the ledger,
   memory, time, digests, inspection flags, backups and shutdown before
   another range. No partial performance readout or automatic continuation.
