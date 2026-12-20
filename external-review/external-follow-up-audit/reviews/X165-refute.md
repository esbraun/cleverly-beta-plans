# X165-F10 independent confirmation review

2026-12-19 · Pinned library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` ·
Plans deposit `fd9fa9880b01805036c81e62356667c9dbd94f51`.
I reviewed the design, implementation and committed readouts independently
before consulting the earlier review. No local computation on draws, fit,
launch, new look or change to the deposits. The [first](../runs/wave-rmain-x165-a.txt)
and [fresh](../runs/wave-rmain-x165-confirm-a.txt) workers used Debian 12,
8 vCPU, 31 GiB, Python 3.13.18, cleverly 0.2.11, NumPy 2.5.4, SciPy 1.18.1,
pandas 3.1.1 and scikit-learn 1.9.1 with single-threaded pools.

**Decision.** Both prespecified conditional coverage signals survive my
attempts to refute them. The five flags have a specific training-split
explanation. Preserve every refusal in the flow. Under the audit's §6
criterion the two results warrant one S1 **if framed narrowly** as
undercoverage among supported intervals issued for this workflow, with
no fit-time warning specific to weak identification. Report this as
residual evidence on [X165-F10](../../library-audit-2026-12-06/findings/X165-F10.md).
I would reject claims that the historical sample still produces the old
failure, that the GLMs meet the documented inference assumptions, that
the floor study failed its own gate, or that the study identifies an
implementation error in the sandwich variance. The rate caveat is
material to severity. If a finding requires all those rates to hold,
keep that stronger question open.

## What is being sampled

The [historical probe](../../library-audit-2026-12-06/evidence/X165/probes/r04b_snmm_weak_warned.py),
[frozen law](../R-long-sampling.md) and [generator](../probes/R/long_sampling.py)
agree on the model, n = 2,000, a single five-fold split and c = +6.4.
The 200 historical attempts at data seeds 500–699 now all refuse, 73 for
a missing level and 127 below the information floor. Their largest K is
four. There is no current historical coverage denominator.

For fixed innovations the four potential outcomes satisfy
Y(a,b) = 2W + U + V + 2a + .5b + .7ab. Setting future treatment to
reference identifies 2 as the first blip. At the second node the difference
between the two blips is .7, the intercept is .5 and the regimen difference
is 3.2. These contrasts are constant across individuals. Selection does
not change the targets. Independent treatment innovations under the parent
law give sequential exchangeability. Both A1 strata have positive mass,
the feature vectors (1,0) and (1,1) span the two coefficients, and the
conditional treatment probabilities are strictly interior, even though
some are very close to one.

For K = count(A1 = 1, A2 = 0), the per-row probability is
E[expit(W) expit(−.5(W+1+U)−6.4)] ≈ .000514150583.
The two quadratures plus the reader's check give T = P(K≥6) ≈ .000682492276.
With these binary features the cell-specific contrasts are a full-rank
reparameterization. Each cell has information uv/(u+v) for its two counts.
It is strictly less than either positive count. Missing levels fail first.
The pin enforces five before fitting (`src/cleverly/longitudinal/structural.py:1657–1659,2846–2865,3032–3109`).
Thus supported issuance I implies K≥6. The converse fails.

The generator samples the truncated binomial count, takes the initial
required numbers of hits and misses from iid batches, permutes the
combined sample uniformly, then adds fresh outcome noise. Conditional
on the indicator sequence the two lists have their respective conditional
laws. Stopping depends only on the indicators. The procedure reproduces
the original sampling law conditional on K≥6 up to numerical accuracy.
It needs no claim that the 2,000 rows remain independent after selection.
Attempts and their fit seeds are the sampling units. Hence P(cover | I,K≥6)
equals P(cover | I). Multiply issuance by T only. Fresh population issuance
is about .00068236 (95% exact limits after scaling .00068212–.00068247).
The risk applies to roughly seven issued fits per ten thousand original attempts.

## Holds, declarations and evidence

Both the [first](../runs/R-long-x165/read165.jsonl) and
[fresh](../runs/R-long-confirm165/read165.jsonl) manifests report full
collection (204 and 320 chunks). The readers require both publication
and verification ledgers, ordered identifiers and canonical data. The
K = 6 shares were 3,432/4,000 and 13,628/16,000 against .85638937.
Exact two-sided p was .787 and .0953. Both stuck-at-six mutations
rejected at .001. The excluded [pilot](../R-long-sampling-results.md)
refused all eight fixed-five cases and returned all eight fixed-six cases.

The inventory's general classifier handles missing levels and sub-floor
refusals. For the remaining five it records an inspection flag. The
messages name the fold and state that no row with A1 nonzero takes A2
level zero in that training complement. This matches the precise branch
in `structural.py:3363–3392`, which checks the training rows before
learning. These are identifiable DataError refusals.

| Stage | Data seed(s) | Held-out fold containing all rare rows |
| --- | --- | --- |
| First | 30700406, 30701372 | 4 |
| Fresh | 35702990, 35711726 | 2 |
| Fresh | 35709027 | 1 |

The deposit does not retain row-level fold assignments. This diagnosis
relies on the error path and recorded message. Retain the flags in the
source records. Exclude these attempts only from coverage, with no
imputed hits or misses. Both stages have zero crashes, withheld returns,
experimental returns or recorded warnings. Every returned target reads
`supported`, `G42.two_nodes`, `influence_curve`. The generator records one
`skew_t` triple per estimate after asserting equality to public SE and CI
on issuance (`long_sampling.py:114–149`). A recount cannot reconstruct
public accessor calls from that single triple.

Under the [first](../briefs/R-long-read165.md) and
[fresh](../briefs/R-long-confirm165.md) rules the screen is the exact
one-sided Binomial(m,.95) lower tail at .0002, with inclusive unrounded
public limits. The first counts are within one nominal MCSE of h on
opposite sides. Both needed a separate 4R test. Only the fresh counts
decide. The two targets share attempts and need no independence from
each other for the stated union bound. The intervals below are marginal
Monte Carlo intervals.

| Stage, target | Hits / supported issued | Coverage | MCSE | Exact 95% limits | h | Half-width hits |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| First, A1 intercept | 3748 / 3998 | .93747 | .00383 | .92951–.94478 | 3747 | 2840 |
| First, A2 slope on A1 | 3743 / 3998 | .93622 | .00386 | .92819–.94360 | 3747 | 2828 |
| Fresh, A1 intercept | 14970 / 15997 | .93580 | .00194 | .93189–.93955 | 15097 | 11321 |
| Fresh, A2 slope on A1 | 14997 / 15997 | .93749 | .00191 | .93363–.94119 | 15097 | 11326 |

Fresh biases were −.00653 and .00295 (MCSE .00323 and .00325).
Mean SE divided by empirical SD was .88243 and .88205, with 99%
bootstrap limits [.86896,.89585] and [.86867,.89568]. The shipped
interval uses skew-t widening, so these ratios alone cannot decide
coverage. The controls shorten both CI distances, halve SE and apply
a fixed shift of half the original SD. All four shortened counts cross.
Every half-SE upper limit is below .47, shifted standardized bias has
99% lower limit above .45 and RMSE rises. The code resamples whole
attempts at the original size 10,000 times, reapplying selection using
mask-weighted sums, separately at seeds 32700000 and 37700000.

The other two first-stage tail targets had 3803 and 3792 hits out of
3998. Milder c = 4 had 136 floor refusals and 3864 issues, with 3669
and 3653 hits for the two coefficients against h = 3620. Dense c = 0
had 1895/2000 for each. These checks give no wider alarm and cannot
establish equivalence. There are no fresh performance claims for other
targets, no coverage claims on warned or otherwise insufficient subsets
and no pooling.

## What limits the conclusion

1. **Nuisance specification.** The target model holds. Both own-node
   treatment logits are linear. But the Gaussian GLM for Y given W,L2,A1
   would need the term (.5+.7 A1) expit(.5 L2 + 6.4 A1) in addition to
   W + L2 + A1. The second derivative in L2 is generally nonzero.
   At node one E[Y|W] minus 2W is a bounded, nonconstant function of W.
   Future A2 and A1 A2 means also involve integration over U.
   See `src/cleverly/longitudinal/structural.py:509–610` and
   `src/cleverly/learners/glm.py:75–144`. The documentation distinguishes
   point consistency from interval conditions in
   `docs/technical-reference/structural-dynamic-effects.md:121–175,221–226,366–371`.
   A correct own propensity alone does not meet the stated condition
   for all nuisances. A separately reviewed law with all nuisance means
   in the fitted classes would address the remaining objection. No
   further look at these data can supply that evidence.
2. **Warnings and support.** `src/cleverly/_support.py:2824–2863` and
   `src/cleverly/_support_rows.py:6772–6816,6867–6899,6906–6914` cover
   the single-split key without a thin-cell option. The reason explicitly
   cautions about learner rates. It points to `result.assess()`, whose
   structural support and nuisance reports redirect to stored diagnostics
   (`src/cleverly/assessment.py:680–716`). The fit warning uses a residual
   ratio below .01 (`structural.py:3444–3486`), a different check from
   cell information. No recorded warning here means no observed fit-time
   event. It cannot establish that every diagnostic was reassuring.
3. **Existing evidence.** The method page at lines 302–324 already reports
   five-fold coverage .934–.954 and a pass. Its decision study checked
   one node-two coefficient per law, with an exact 99% interval inside
   [.92,.98] and no SE gate (`tests/studies/snmm_few_folds.py:99–106`).
   The nearest `r04,2000,glm_k5,5-10` row in
   `tests/canonical/snmm_few_folds/primary/cells_final.csv:723` records
   6756/7200 = .93833, 99% [.93067,.94541], SE/SD .89258.
   It includes 1026 credited fits. Its band tuning is −5.8
   (`tests/canonical/snmm_cell_floor/tune/tuning.csv:68`), so the rare
   arm is reversed. The present positive-shift test adds evidence about
   the original X165-F10 mechanism and the upstream A1 coefficient.
   It tests nominal .95, a stricter question. The deterministic recoding
   problem R-101 and the single two-fold defect F10b are separate.

**Recommendation.** Expose the sparse-cell calibration limitation with
the supported interval, including earlier coefficients that depend on
the weak blip. Reconsider support in this region against evidence with
correctly specified nuisance models. The data do not choose a new cutoff.

## Separate assessment prompt

There is a likely S3 seam in the advice after the rate caveat.
`src/cleverly/_support.py:1550–1555` says “check them with result.assess()”.
`docs/technical-reference/nuisance-learners.md:653–658` repeats that advice.
The method page at `structural-dynamic-effects.md:562–570` explicitly
documents the redirect. The redirect itself is intentional and tested
in `tests/unit/test_structural_refutation.py:246–290`. It leads a GLM
user to a count of constant classifications and learner diagnostics
documented as empty outside Super Learner (`structural.py:967–971`).
Neither measures held-out fit or convergence rates. The questionable
part is the generic instruction on the supported result. A method-specific
sentence should explain the available checks and the user's responsibility
to assess nuisance adequacy separately.

A separate fixed interface check could confirm the mismatch on one
ordinary two-node GLM example, independent of the X165 samples. The pin's
`tests/unit/test_structural_support.py:68–96` supplies `fit()`, with the
fixture's frame and split both seeded at zero. Compare any returned
estimate's `.support.reason` and label to the status and refusal alternative
of `result.assess().validation["nuisance_models"]` and to the length of
`result.structural_diagnostics.learner_diagnostics` and the value of
`n_constant_fits`. If a useful held-out report is actually provided, drop
that objection. An explicit omission is no false pass. The coverage
deposits retain the support reason only. No such interface probe ran here.

## Independent verification boundary

[Recount](X165-recount.py) uses only the standard library and pins the
two ordered compressed SHA256 manifests above. It independently checks
tail identities, cells, refusal messages, issued labels and warnings.
It counts only the two triggered endpoints and computes h with integer
binomial weights on denominator 20^m. It also checks point and mutation
summaries. It draws no random numbers and does not reproduce bootstrap
limits, refit models or replay folds. The statistical values above
come from the committed readouts. The coordinator verified the [GCP recount](../runs/R-long-confirm165/recount.jsonl)
at commit `b87882b3357`. The command was
`bash briefs/short.sh long-recount165 4cba4dfbb686f4c9b00c61e55fb493faa19764ed`.
Both digests, all four supported counts, hits, shortened hits and cutoffs
match. The seventh record marks completion without pooling. Status and
exit were zero, stderr was empty, and both archived packets verified.
