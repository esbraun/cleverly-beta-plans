# X182-F5 p13 historical replay

**The old supported label did not reproduce.** Each of the three commands
reported only `experimental` on the audit pin. Both fixed-bound commands
matched all the numerical fields printed by the earlier smoke. With automatic
bounds, coverage changed from 184/200 to 192/200. That is eight more hits
in total. The historical script does not identify which intervals changed.
Under the [prospective brief](briefs/R-bounds-prospective.md) this is a
descriptive replay with no alarm, calibration verdict or 4R trigger.

## Original commands and saved results

The [earlier finding](../library-audit-2026-12-06/findings/X182-F5.md)
used library `7fec4e78f7dbe462b574ffaaaa5c13f096584676`. The replay used
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` and plans
`079cee0bfbed8764e76a25c87eb3ca2b9b3052aa`. The [history driver](probes/R/bounds_main.py)
ran the [unaltered p13 script](../library-audit-2026-12-06/evidence/X182/probes/p13_g_bounds_smoke.py)
with Git blob `80348dbc7579d442a16c58d0630cafefea75c810` in the library
directory. With P the absolute script path and py the locked interpreter,
the three calls were

~~~bash
PYTHONPATH=. "$py" "$P" 0.3 correct
PYTHONPATH=. "$py" "$P" 0.3 wrong
PYTHONPATH=. "$py" "$P" auto correct
~~~

Each call used n=2,000 and the same 200 data seeds 1000–1199 and fit
seeds 0–199. The script constructs (.3,.7) from the first argument 0.3.
Both nuisance learners were in-sample logistic regressions. The wrong
setting omitted W² from both feature lists, leaving the treatment logit
correctly specified. The script used the same simulated ATE truth from
two million standard normal draws at seed 7, printed as .0931. The
independent quadrature check gave .09311139471849311 and estimated the
original truth's MCSE at .00002552. The replay retained the script's
truth for every hit and bias calculation.

Numbers in parentheses are the script's MCSEs. The bias, its MCSE and
the population SD of estimates matched at the displayed precision in
each pair. Coverage MCSE is √(p̂(1−p̂)/200). Bias MCSE is the population
SD divided by √200, conditional on the script's fixed simulated truth.

| Arguments and archived output | Current summary | Archived coverage | Replay coverage | Bias in both | SD in both |
| --- | --- | ---: | ---: | ---: | ---: |
| [0.3 correct](../library-audit-2026-12-06/evidence/X182/probes/p13_0.3_correct.txt) | [tight](runs/R-bounds-next-history/logs/rmain-boundsnext-history-a/tight-summary.jsonl) | .885 (.023) | .885 (.023) | −.0008 (.0017) | .0237 |
| [0.3 wrong](../library-audit-2026-12-06/evidence/X182/probes/p13_0.3_wrong.txt) | [omit](runs/R-bounds-next-history/logs/rmain-boundsnext-history-a/omit-summary.jsonl) | .840 (.026) | .840 (.026) | .0083 (.0018) | .0257 |
| [auto correct](../library-audit-2026-12-06/evidence/X182/probes/p13_auto_correct.txt) | [auto](runs/R-bounds-next-history/logs/rmain-boundsnext-history-a/auto-summary.jsonl) | .920 (.019) | .960 (.014) | −.0026 (.0022) | .0311 |

## Why the automatic result can change

Two mechanisms matter. The fixed (.3,.7) pair is narrower than both
the T01.binary study limit and the default at n=2,000. It triggers the
X182-F5 truncation condition at `src/cleverly/_support.py:3637–3661,3952–3998`.
The automatic choice does not trigger that condition.

Separately, X151-F5 introduced the arm leverage correction and sparse-arm
label in commit `a2cd3861550ada564d52777c7a5232a5f098c24a`. On the earlier
pin, `ParameterEstimate._mover_interval` used normal logit limits for
the two component risks. On the audit pin, the unclustered binary ATE
uses the smaller arm variance-share count c, computed from inverse
bounded propensities. The correction multiplies the variance by
1 + 2/max(c,1.01) and uses a count-dependent Student t reference in
the component limits, leaving the point estimate unchanged. Separately,
an in-sample count below 160 keeps the interval visible under
`sparse_arm_plugin` with experimental support. See
`src/cleverly/estimators/_arm_leverage.py:281–321,399–420`,
`src/cleverly/inference/influence.py:1465–1474,1900–1910,2032–2078,3082–3098`
and [the documented F44 limit](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/roadmap.md#f44-inverse-propensity-arm-intervals-below-the-support-floor).

This is consistent with the automatic result. In the separate
[excluded pilot](R-bounds-next-pilot-results.md), all 40 auto-correct
counts were below 160, whereas all 40 tight-correct counts were above
it. Those observations cannot establish the reason for any specific
historical fit. The archived command suppressed warnings and saved only
aggregate output and a set of labels. It did not save individual intervals,
counts, statuses or reasons. Neither the contribution of each code change
to the eight net hits nor a paired MCSE for the change is identified by
these summaries. No supported-interval coverage can be read from the replay.

## Integrity and scope

Results commit `c0303ef0d54b4195daab9f910e628c768108272b` contains one
compressed checkpoint each for [tight](runs/R-bounds-next-history/main/tight/00000.json.gz),
[omit](runs/R-bounds-next-history/main/omit/00000.json.gz) and
[auto](runs/R-bounds-next-history/main/auto/00000.json.gz). All three
SHA-256 digests agreed with both published and verified log entries.
Each record held the expected arguments, 200 attempts, exit zero, empty
stderr and the stdout reproduced in the corresponding summary. All nine
fit, verification and summary exits were zero. The [worker](runs/wave-rmain-boundsnext-history-a.txt)
used Debian 12 x86_64, 8 vCPU, 31 GiB reported, Python 3.13.18,
cleverly 0.2.11, NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1 and
scikit-learn 1.9.1, with one native thread per runtime.

This review covers history only. The original pilot gate remains failed.
No fresh main or confirmation record was read or combined with history.
