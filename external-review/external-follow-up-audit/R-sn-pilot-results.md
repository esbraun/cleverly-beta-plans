# Independent correct-GLM SNMM pilot review

2026-12-19 · [Declaration](R-sn-correct.md) · [Excluded pilot](briefs/R-sn-pilot.md)
· [Deposit](runs/R-sn-pilot/pilot.jsonl) at `ab4c9c808ae6e73e42c27bab30af779324ea5f8f`.
Library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, plans
`97078bd7fa8a7ff34dea9854fade22b388ddc5b1`. Review of deposited GCP
records and frozen source only. The coordinator verified the 84 records.
No pilot observation enters the study. No other study results were used.

**The design, wiring and serial capacity gates passed.** This justifies
independent review of the [proposed first look](briefs/R-sn-main.md).
The pilot cannot establish empirical coverage or a library defect.

## Exact checks

The joint table and independent conditional enumeration give the same
population regressions as the six weighted GLM fits to numerical precision.
The largest displayed discrepancy is below 4e−15. The contrasts from
potential outcomes are 2, .7, .5 and 3.2 in declaration order.
Omitting L2 shifts a conditional mean by 1 in each law. Replacing E[AB|W]
by E[A|W]E[B|W] misses by .093557 on the rare law and agrees on the
independent dense control. Omitting the future product adjustment
leaves a first score .131115 and .065625 respectively. The analytic
time-two product mean uses the known A times the B prediction.
The other controls in [the driver](probes/R/sn_correct.py) also passed.

The rare-event tail mass is .000682492276. The conditional probability
at six is .8563893691. Conditional clumping is .00027379913415 from both
the binomial and hypergeometric calculations. Additional cell-count or
training exclusions are bounded by 1.35e−171. Further learner or status
losses remain possible. The full-sample stuck mutation is rejected
(the displayed p-value underflows). The empirical sampler checks require
the full new sample, including refusals.

The following are **design probabilities** from exact binomial sums with
reported omitted mass below 4e−14. They assume the integrity checks pass.
They include the single fresh look for a near result and account for a
random number of eligible intervals.

| Issuance scenario | Expected m of 16,000 | Nominal MCSE | Final alarm at .95 | Power at .945 | Power at .94 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Clumping loss alone | 15995.62 | .001723 | .000003844 | .58853 | .99837 |
| .99 | 15840 | .001732 | .000003767 | .58366 | .99824 |
| .90 | 14400 | .001816 | .000003640 | .52800 | .99622 |

All false alarm probabilities meet the .0004 per-target bound. Both
required .94 scenarios exceed .95 power. A shortfall of half a percentage
point can be missed. Zeroes displayed for extreme lower-tail probabilities
do not imply impossibility.

## Fixtures and resources

The 64 attempts comprised eight ordered groups of eight. The ordinary
rare samples gave four missing-level and four floor errors. Forced zero
and five cases gave the corresponding errors. At six, spreading the
identifying rows across folds returned supported inference and clumping
them in fold index zero gave a named training refusal. All eight warning
fixtures at margin .15 gave a PositivityWarning and issued inference.
Tail and dense samples returned the four requested estimates. All returns
matched the independent fold assignment, fitted residual ratios, public
frame and plug-in triples, with G42.two_nodes, influence_curve, skew_t.
The score and influence reconstruction and off-diagonal mutation passed.
The reconstruction shares the pinned time-two logit fitter. The analytic
checks establish the nuisance classes, independent of that fitter.

[Environment](runs/wave-long-sn-pilot.txt) was GCP Debian 12 x86_64,
8 vCPU, 31 GiB reported RAM, Python 3.13.18, cleverly 0.2.11, NumPy 2.5.4,
SciPy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1, native pools at one.
[GNU time](runs/R-sn-pilot/pilot.time) recorded 10.18 s wall, 307,388 KiB
peak RSS, exit 0 and empty stderr. Internal time was 4.625 s, leaving
about 5.56 s for interpreter, imports and shutdown. Slowest observed
total seconds per ordinary production case, rounded up, were .484105
conditional and .116445 dense. Retain the first cold fit. At seven
workers and ×1.5 reserve this projects 436 s per 4,000-attempt tail
window and 53 s for dense by whole waves of 50. Seven pilot peaks
times 1.5 are about 3.08 GiB before supervisor and OS. These are
extrapolations. The serial pilot did not measure parallel startup,
publication or backup costs. Measure these during collection.
