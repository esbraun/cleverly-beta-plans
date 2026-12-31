# X393 check of the independent review of plan rev 1

Read: [independent-plan-review.md](independent-plan-review.md), 2 blockers, 5 majors, 1 minor. Run again on cleverly-tmle `2e70534f` and the trial patch: `check.py` on both trees, `law.py`, `mixed.py`, `bounds.py`. All numbers agree. The other findings were read against the plan and the code.

| finding | verdict |
| --- | --- |
| Blocker: the variance of another statistic | confirmed. Reported estimate SD .0353, main's RMS SE .0379, the plan's .0776. Section 2 of the plan took a limited estimate for the solved one. That holds only when the leftover is small |
| Blocker: the plan's own stop | confirmed on 5 of 5 seeds, .55% at most. Settled hazard walks with other step sizes end at other points |
| Major: the score is not an estimate error | confirmed by reading |
| Major: a node bound takes an unrelated interval | confirmed, 7 of 12 |
| Majors: the centre, derived ratios, the sampling gate | confirmed by reading |
| Minor: memory estimates | confirmed by reading, moot |

**The rule of rev 1 is dropped.** The first blocker also changes what this row measures. [evidence.md](evidence.md) and D2 compared main's standard error with that of a *solved* fit. The right measure is the sampling spread of the *reported* estimate. By that measure main's 4.3% and 11.1% are no errors of a jackknife: the witness of section 4 has the standard error of its own limited procedure.

## The smaller rule

Refits keep the user's controls and centre. A refit that is open (not converged, and no separated score) withholds the interval. Laws and decision were [declared](probes/declared-small.md) before the draws: 4,800 fits ([output](probes/output-small.txt)).

- *Default controls.* It takes none: 0 of 2,630 intervals in D1.
- *Other controls.* It takes 1,826 intervals in judged groups. 224 of them (12%) are in an unsound group. The declared bar was more than half. **It fails**, as it takes sound intervals.
- *A capped walk* (step bound .1, 5 steps): it takes 364 of 400. They cover .964 with ratio 1.06, and the default fit covers .964 on the same samples.

Two gaps were filled afterwards, not declared (2,000 fits, [output](probes/output-small2.txt)). Law C had no open refit, so it was run at 1.5% events. A capped `LTMLE` jackknife was missing. The rule then takes 1,508 more, 308 in an unsound group.

| intervals with at least one open refit, judged groups | number | RMS SE over RMS deviation | coverage |
| --- | ---: | --- | --- |
| the full fit converged: **the silent case of this row** | 742 | 1.02 to 1.90 | .954 to 1 |
| the full fit is open, by a cap on steps | 2,087 | 1.0 to 1.1 | .95 to .97 |
| the full fit is open, a node bound of .03, the risk of .05 it holds | 89 | .34 | .393 |
| the full fit is open, `submodel_alpha=.99`, 1.5% events | 205 | .76 | .868 |

The other 211: 178 are the two unrelated estimates of the node-bound samples (ratios .93 and 1.00, coverage .944 and .955), 33 are in groups too small to judge.

So a refit that a step cap stops short does not make the standard error wrong.

**A first reading of this table was wrong.** It said that no silent case fails, and that the row closes with a documented limit. The review of cleverly-tmle PR 1375 showed the error: at a true risk of .05 the node-bound samples sit just above the bound, so they cover whatever the standard error is. At a risk of .08 they cover .733, and the standard error is a third too short.

## Verdict

[Plan rev 2](plan-rev2.md): a refit whose data a declared node bound excludes counts as failed. All other refits that stop early count, and the docs say so.

**For [X369](https://github.com/esbraun/cleverly-beta-plans/blob/ed5371ff/rows/X369/plan.md), rev 5.** Its item 3.5 and test T7 withhold on any flag. In these laws that takes every interval the smaller rule takes, sound ones included, and in its own design 16 of 26 fixed-arm intervals. Advice: drop both. X393 covers the case that does harm, for `LTMLE` too.

**Limits of this check.** Single laws at 8 to 20 clusters, fixed plans only. No BRR or Fay design was drawn.
