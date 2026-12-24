**Verdict — implement.** 0 blockers, 0 majors, 0 minors, 0 nits.

# X316 independent repeat plan review, rev 4

Plans `b6013f76d2e3b0bfe681f35f6c76fcb3e1d276fc..42aa01f199d24385c6735b48b203126ecf80d06a`.
Library `4332c5dfc7721a44a5da9f863219f77b1f2d248a`. Static review of the
[responses](rev3-remediation.md) to [sizing](rev3-sizing-review.md) and
[coverage](rev3-coverage-review.md), limited to the fixes and affected contracts.
S denotes tests/studies and L denotes src/cleverly/longitudinal.

| Revised claim | Verdict |
| --- | --- |
| Sizing 1, saturated donors | Resolved. All three require full independent verdicts. Their hazard designs can answer the matching companion on paired draws. |
| Sizing 1, paired data and retention | Pass. No diagnostic contribution to eligibility, construction or pruning. Mandatory failures remain binding. |
| Sizing 1, sizing and costs | Pass for planning. Pilot sensitivity and measured cost remain prerequisites. |
| Sizing 2, validation tails | Resolved. Both example bounds and the look schedule agree. |
| Coverage 1, G51 | Resolved. Correct specification applies before clipping. |

## Basis for closure

**1. Wave A.** S/point_survival_curve_properties.py:168–185,304–327 and
S/point_survival_hazard_properties.py:121–178 distinguish the S3 law without L,
the two weighted targeting walks and the additive owner. Replacing just the
hazard with S/point_survival_common.py:587–666 gives a weighted proportion
in each of 8K cells. Positive limiting weighted mass and bounded summands give
root-n ratio error simultaneously over finitely many cells. Pairing does
not require independent errors to multiply two root-n rates. This argument
concerns initial fits under the stated conditions. Keep the additive score
witness, unseen-cell fallback and targeting audit.

The declaration in src/cleverly/_design_width.py:605–624 counts 8K−1 overall
and 7 within level, with treatment products. L/hazard.py:1661–1720 and
L/_node_widths.py:241–272,421–500 use observed masks, plans, weights and
events. Thus the paired calls agree even on the zero-event skip. The ordinary
risk and minority requirements are 50d and 12.5d for d=23 or 15, and the
within-level requirement is 350. An exact answer for a successful saturated
draw covers the corresponding successful adaptive draw under the same
frozen table. No additive-width substitution is needed.

L/sequential.py:4138–4189 and L/_node_widths.py:211–240 instead use the
actual next outcome for G14 and G15, with a constant-path bypass. Recompute
earlier fractional counts and skips separately. G17 has no single-fold log
(L/estimator.py:8454–8463). On each in-sample target the companion miss count
is M−C+B by set subtraction, including losses and event deficits once. At
R=1,000, M=5 and B=1 the counts are 6 or 5 as C changes from 0 to 1.
The [width rule](width-plan.md) retains the original tail budget, event
floor, ranking, rounding and exact rematch. Deleting diagnostics must leave
required designs unchanged. Fresh phase-length sensitivity batches address
duplicated pilot extremes. Failure to resolve tails or satisfy a mandatory
share keeps the hold.

S/curve_levels.py:85–204 gives eight data keys per stage and replicate,
including the replacement G17 calibration root. Distinct slugs are essential
because the owner and saturated calibration suffixes coincide. Preserve the
separate failure ledgers and derived edges in S/curve_levels_properties.py:95–145,
225–264 and S/curve_levels_displaced.py:28–65. A sibling loss leaves the
other fits observable. Resample the full linked vector once per requested ID.

The roster gives 2×8+3 fits, 2×57+29 in-sample and 2×6 split positives.
The provisional allowance is 15×10+4×40 = 310 hours. At 8,400 draws per
configuration, 67,200 data draws yield 159,600 calls. The illustrative
155 seconds per vector across configurations gives 361.7 core-hours and
another 344.4 for 8,000 additional vectors. Full replay at the stated rate
costs 3×8,192×155×5×10,000×6,400 / (20,000,000×3,600) ≈ 16,930 hours.
None of these scenarios establishes feasibility.

**2. Validation.** Sixty bounds per look at .01/(60×2^j) give 1/12,000
and 1/24,000, spending .01 in total. With the skip charge subtracted,
16,384×(.00625−.0001) = 100.7616 is the smallest Nb. The two exponential
exponents in magnitude exceed 10.9 and 7.1 respectively, sufficient for
the displayed inequalities. The exact cutoff is the largest x with
Pr[Bin(N,b) ≤ x] ≤ α, recomputed at each fixed look. Preserve the attempt
index through pilot changes.

**3. G51.** S/survival_dr_tmle_law.py:56–98 and S/survival_dr_tmle.py:206–223
give linear logits with Gaussian covariates for the estimated arm.
L/drift.py:223–240,775–814 bounds estimated probabilities. Even a true
nonconstant logit crosses fixed interior limits with positive probability.
The revised §2 correctly leaves consistency conditional. All G51 holds,
visit-five referrals and the pending interpretation decision remain.

No new findings. The historical census and its release dependencies remain
separate. This verdict grants no pilot, run, spending or support clearance.
