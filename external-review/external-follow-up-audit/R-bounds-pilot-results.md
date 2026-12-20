# X182-F5 p13 excluded pilot review

**Eligibility gate failed. Keep the historical replay, no-fit worker smoke,
main and confirmations on hold.** All 30 pilot attempts issued intervals.
None was supported. The [pilot brief](briefs/R-bounds-pilot.md) requires
at least one supported issue in *each* auto cell. The
[additional control proposal](briefs/R-bounds-control.md) addresses the
missing positive witness separately. Its result cannot turn the original
gate into a pass.

## Evidence

- Library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, plans
  `0390efa74a0c731b1832f2aefd92ae5638c79467`, archived at `115fc9ba1ea`.
  [Environment](runs/wave-bounds-pilot.txt) and
  [events](runs/R-bounds/pilot.jsonl), with [time](runs/R-bounds/pilot.time),
  [status](runs/R-bounds/pilot.status) and [stderr](runs/R-bounds/pilot.stderr).
  The coordinator verified both packets. Both exit codes were zero and
  stderr was empty.
- Debian 12 x86_64, 8 vCPU, 31 GiB reported, no swap, six native limits at 1.
  Python 3.13.18, cleverly 0.2.11 editable, NumPy 2.5.4, pandas 3.1.1,
  SciPy 1.18.1 and scikit-learn 1.9.1. One serial process.
- All 33 events present in order. Start, controls, six distinct ordered
  records per cell, end with zero nonissues. Paired data seeds 18,261,000–5
  and fit seeds 18,361,000–5. Each returned T01.binary, supplied inference,
  positive SE, finite ordered 95% endpoints containing its estimate and
  positive time and peak RSS. The six draws are shared across cells.
  No pilot coverage, bias or statistical verdict was computed.
- The independent risk integrals were 0.40728008131403876 and
  0.5003914760325319. ATE 0.09311139471849311. Maximum quadrature change
  3.89×10⁻¹⁵ against 10⁻¹¹. The normalization check passed. The historical
  two-million-normal truth has theoretical MCSE 0.00002552. Neither the
  historical process nor a fresh main draw ran in this pilot.

## Status and warnings

Counts are eligibility checks on the fixed records. Ranges quote the
estimate's leverage label count and the share printed in the warning.
The fit and ATE inference statuses agreed on each record.

| cell | issued | supported | count range | status | support reason | captured Python warnings |
| --- | ---: | ---: | --- | --- | --- | --- |
| tight | 6 | 0 | 592.37–602.73 | influence_curve | (.3,.7) | 6 positivity, 64.3–69.5% |
| omit | 6 | 0 | 592.64–604.99 | influence_curve | (.3,.7) | 6 positivity, 64.3–69.5% |
| auto | 6 | 0 | 5.19–20.15 | sparse_arm_plugin | sparse arm | none |
| autoomit | 6 | 0 | 6.50–10.51 | sparse_arm_plugin | sparse arm | none |
| mild | 6 | 0 | 46.82–64.67 | sparse_arm_plugin | (.05,.95) and sparse arm | 6 positivity, 11.9–16.4% |

The in-sample floor is 160 at
`src/cleverly/_inference_status.py:224-229`. The ATE uses the smaller
arm count after bounding at `estimators/_arm_leverage.py:281-321,401-420`
under that package. Its variance-share count is (Σh²)²/Σh⁴ with h equal to
the inverse bounded fitted probability in that arm
(`inference/influence.py:1165-1212`). Heavy clipping can therefore raise the
count past 160. The independent truncation check still marks the fixed fit
experimental. Every fixed reason named its pair and warned about both the
omitted first-order remainder and lost double robustness. Every sparse reason
named F44 and the 160 floor. The default reasons had no fixed-bound condition.

The warning at `estimators/tmle.py:504,8341-8365` tests whether the fraction
outside the bounds exceeds 5%. That is a different check from the leverage
floor. The auto events contain no Python warning, with the sparse explanation
in support.reason. They lack raw propensity vectors, so we cannot reconstruct
their truncated share from the pilot. Retain all warnings and all labels.
Never select issued intervals by the presence of a warning.

The pilot reader flagged status and auto reason/label for all 12 auto
records and status alone for all six mild records. This matches the additional
floor. It performed live label-flip and reason-substitution checks only for
the 12 unflagged tight and omit fits. No such positive control ran on a
supported record or a dual-reason mild record. The proposed separate check
covers those omissions. The summary reader's raw flags and warning review
remain necessary even after a status has been explained.

## Prospective sensitivity

The synthetic reader controls passed at the 499/500 boundary, on supplied
mixed states and with and without a functioning near-line control. The
following are the pilot's exact binomial planning probabilities conditional on
m eligible intervals, before any control failure. Each pair is direct alarm
probability / near-line probability. Rounded entries are planning values.
No outcome estimates from the pilot enter them.

| m | direct hits ≤ | near hits | true .920 | true .930 | true .940 | true .950 |
| ---: | ---: | --- | --- | --- | --- | --- |
| 500 | 459 | 460–462 | .4580 / .1947 | .1669 / .1565 | .0281 / .0543 | .00155 / .00612 |
| 2,000 | 1,869 | 1,870–1,878 | .9937 / .0058 | .7964 / .1535 | .1613 / .2772 | .00131 / .01440 |
| 4,000 | 3,754 | 3,755–3,771 | .999997 / .000003 | .9851 / .0144 | .3540 / .4229 | .00068 / .02028 |
| 16,000 | 15,094 | 15,095–15,161 | ≈1 / ≈0 | ≈1 / ≈0 | .9661 / .0339 | .000086 / .08195 |

At .840 and .885 even m=500 gives direct probabilities above .99999 and
.993 respectively. At .950 the MCSEs for these m values are .00975, .00487,
.00345 and .00172. A support-conditional screen needs at least 500 eligible
issues, or 12.5% of the planned 4,000 attempts. The original auto pilot
offers no positive witness of this route. Six paired draws cannot determine
its actual incidence. An unobserved or underfilled group cannot support a
calibration claim or trigger a top-up. More draws on a different law cannot
fill it. A pooled screen would be viable if issuance continues, especially
for a .920 alternative, but may measure experimental intervals only. A .940
alternative remains hard to distinguish even at m=4,000. Keep the existing
single near-line 4R rule and never pool stages.

## Capacity

These are extrapolations using all 30 serial fit times. The slowest was
0.143233 s at cold start. Wrapper wall time 6.37 s bounds one observed
startup plus the pilot itself. Peak RSS 270,080 KiB gives about 2.06 GiB at
eight such processes before VM and transport overhead. Monitor the actual
group peak. The pilot did not measure concurrent throughput.

- Historical command forecast at 1.5 × 200 × 0.143233 is 43 s. Allow two
  7 s starts for parent and original subprocess, 4 s for the historical
  truth and file work, up to 56 s to drain one in-flight and one terminal
  upload plus 2 s polling margin. Total 119 s is close to the 120 s
  unsaved-work limit. Require a fresh capacity review before any historical
  release. Never split the command or infer success from a partial log.
- Fresh checkpoint forecast at 1.5 × 50 × 0.143233 is 10.75 s. Allow
  11 s per round, 14 s startup and 60 s snapshot allowance. A full
  80–84 chunk window takes at most 12 rounds on seven processes in this
  forecast, or 206 s including that allowance. Budget another 120 s for
  verification and 60 s for its uploads, then 300 + 60 s per full-cell
  summary. Five main cells project to 3,730 s. Four windows for one 4R
  cell project to at most 1,904 s. The draft 6,700 s wrapper reservations
  can cover these estimates plus preflight and admission margins. Each
  command remains under one hour. No run authorization follows.
- The proposed 12 serial controls project to under 3 s fitting plus one
  startup, validation and transfer. A 150 s command cap and one private
  worker hour allow setup and review.

## Paired eligibility checks

All [twelve fixed checks](runs/R-bounds/control.jsonl) passed at c0f36a849f1.
The [worker](runs/wave-bounds-control.txt) used the [reviewed design](briefs/R-bounds-control.md)
at d3163b6e94e86328f1248fd1da1f72c420abcbd8. Both outcome learners gave the
same pattern. Every fit issued an interval. Four low-count fits used
`sparse_arm_plugin` and eight used `influence_curve`. All seven
mutation checks separated in each case. Neither auto nor mild clipping
moved any fitted propensity. Tight clipping changed 1,000 rows per fit.

| Profile | Automatic bounds | Mild (.05, .95) | Tight (.30, .70) |
| --- | --- | --- | --- |
| k = 125 | Supported | Experimental, truncation | Experimental, truncation |
| k = 40 | Experimental, arm floor | Experimental, truncation and arm floor | Experimental, truncation |

Only the four tight fits emitted a positivity warning, each naming half
of the sample. The sparse case crossed above the effective-count floor
when tightly clipped. The remaining truncation reason still restricted
its label. Even mild bounds that did not change any prediction had a
truncation reason. A measurable support response to the floor therefore
exists independently of binding clipping.

These fixed inputs supply zero draws to the pilot. The original gate
failed and production remains on hold. Any prospective refinement must
preserve all historical observations, keep experimental and supported
denominators separate and enforce release in the worker.
