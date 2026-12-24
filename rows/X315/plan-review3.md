Implement

Plans `e7acfdec7d20cca7660b105a6d577507f0180bf4`, library
`b48e618c1af2d6b93ce76ad6f8439815528b93b1`. Zero blockers, zero
majors, zero minors, zero nits. Repeat limited to the findings and
remediation from plan-review2 and pilot-feasibility-review, the plan
diff from c8af43684c55 and safety-pilot diff from 4a90053a2a03. This
clears implementation of the sizing rule only. No study, simulation,
seed inspection or launch clearance.

## Verified claims

S denotes tests/studies/sparse_arm_support.py on the pinned library.

| Claim | Verdict |
| --- | --- |
| Prior inventory minors | No finding. study-impact.md now requires the a1b K1 coverage projection and lists the slope and inverse-weight routes with three and ten folds respectively, consistent with the prior source checks. |
| Undefined pair rank | No finding. In estimators/_propensity_calibration.py 327–345,398–412,584–595,677–696 a nonnegative pair sum vanishes on the pair precisely when the observed column and another are zero. The fit-wide veto includes zero-weight sorting rows. Off-pair zeros alone cannot trigger it. The bounded share fills exactly the missing ranks and preserves a defined zero against a positive other. This handles the ordering convention on fixed 20 paths without claiming identification of a raw conditional probability at zero mass. The separate implementation review owns route tests. |
| Calibration uncertainty | No finding. S 1439–1458,1619–1630,1739–1753 and guide/studies.md 295–317 support separating the original-scale predictive, fixed-center diagnosis and at-target design. The family switch compares centered predictions with identical support and dispersion. The illustrative log power cannot clear the original-scale gate. The lower of the bracketing order statistics for index .005×1999 is the tenth, hence Beta(10,1991) under the continuous model. Preserve the finite-resample check and review invalid resamples. |
| Controls and learners | No finding. S 2338–2355 and d20a01a1bec S 2398–2416 support respectively the common-key finite width ratio and shipped-width weighted derived ratio. The pilot uses paired ratio influence dispersion on actual prefixes with no centering. The inherited logistic g and interaction Q, rigid Q and noise sensitivity, and weighted main-effect logistic fits on 22 remain fitted study nuisances. No new learner, estimand or linear remainder claim. |
| Paired sensitivity | No finding. The four-cell law gives .95 on each margin. Given D discordances the loss numerator is 2L−D, so the strict integer cutoff retains equality. The four changed sets have eight coverage clauses plus four signed stops. Seven full readings require fourteen additional covers. Count costs are charged once per set. Conditional beta-binomial splits of the Dirichlet forecast preserve both covers and signed loss. High uncertainty alone can defeat that forecast. The mandatory departure checks and independent extension rule prevent silently substituting nominal centers for adverse evidence. |
| Execution and feasibility | No finding. The original zero-event obstacle remains visible in empirical sensitivity. Design explicitly charges joint draws, extra prefixes and reporting-law execution. The fixture conservatively clears both families by summing misses even across independent laws. Its assumed residual rate and discordance are conditional inputs. Neither is established by that calculation. |
| Search | No finding. The family and whole-study bounds must hold on the same vector. Preserve both constraints and the declared cost tie-break in pruning. No fallback to a failing cap or switching vectors after a plug-in flag. |

## Findings

None. Before a run, retain the separate design review and executable
counterexamples, benchmark and intervention checks on the actual X313
disposition. Before acceptance, require the hazard-by-hazard justification
including separation, actual support and changed shares, measured control
and bootstrap dispersion and resolution of all departure flags. Failure
to justify the rate or to establish joint power still stops progression.

## Arithmetic check

Deterministic Python via PowerShell here-string piped to `python -`.
In order, support tails, changed-count tail, order-statistic and normal
tails, coverage KL bounds, signed Bernstein bound, whole-design lower
bound and the centered predictive family ceiling. Rounded output below.

```python
from scipy.stats import betabinom as bb, binom, norm
from math import exp, log, sqrt
for r in (5200,6000):
 print(bb.cdf(r-r//20-1,r,398.5,2.5))
print(bb.cdf(3599,16000,120.5,280.5))
print(binom.sf(9,2000,.001),norm.cdf(3.091-.08*sqrt(4940)/.9))
for p in (.08,.05):
 print(exp(-3600*(.065*log(.065/p)+.935*log(.935/(1-p)))))
print(exp(-3600*.005**2/(2*(.004+.005/3))))
print(.969-.0181-22*.000402-4*(.000296+.00036)-7e-10)
print(norm.cdf(.08*sqrt(398)/.9)**5)
```

```text
1.72559441e-7
1.60091048e-7
0.000295084583
0.000045833073 0.000798189868
0.00287922862
0.000400893270
0.000355787658
0.9394319993
0.823528260
```
