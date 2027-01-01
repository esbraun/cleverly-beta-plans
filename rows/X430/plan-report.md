# X430 — stopped at step 4

**I recommend closing with X385’s existing explanation.** Both rules failed. Even knowing the true union cannot meet the requested lower bound and stay below today’s allowance for all fitted treatment chances. No plan, library change, or Google run.

## Rule in three sentences

Keep the full constant-level allowance and add earlier visits as BASE does. The first trial subtracted the shared mass estimated by weighting followers through the preceding visit. The second used the true union, raised it to at least the full allowance and the credited earlier allowance, then capped it at their sum.

## Price and user impact

Keep S3. In balanced binary designs comparing (S,1,…) with (0,1,…), I measured actual difference interval widths after a refit when the flat level and early group represented exactly the same half of the population. Both other follower cells had to vary. This isolates a saving we can price, leaving all other starts at zero saving, including withheld fits. With m = n/2^(visits+1) and f = p^m + (1−p)^m, the probability of this outcome pattern is f(1−f)^2 by independence. It precedes any fit checks.

| Visits | n | Risk | Pattern | Shown / restored / priced out of 40 | Mean width saved across starts |
|---|---:|---:|---:|---:|---:|
| 2 or 3 | 480 or 2400 | .30 | ≤.00226% | 40 / 0 / 0 each | 0% |
| 2 | 480 | .10 | .18% | 40 / 0 / 0 | 0% |
| 3 | 480 | .10 | 3.89% | 39 / 4 / 0 | 0% |
| 2 | 240 | .10 | 3.89% | 40 / 4 / 3 | 2.69% |
| 3 | 240 | .10 | 12.98% | 39 / 10 / 3 | 3.02% |
| 2 | 240 | .05 | 13.24% | 37 / 14 / 4 | 3.93% |
| 3 | 240 | .05 | 13.35% | 28 / 18 / 8 | 8.64% |

The maximum saving was 44.23%. These are small diagnostics for one design family. No user output changes. The 240-row X385 reproduction gave −0.045455 with interval [−0.462343, 0.317980], labelled experimental. The X mean lacked an interval. Warnings covered the constant node, concentrated influence and poor overlap. X413’s handoff is thin_data / few_events with count zero for a paid constant level (X413/plan.md:148). No label work.

## Feasibility and hardest inputs

In units of n times the difference, let E = s+d, L = 1/(ĝA ĝB), q = .975. The first trial pays q[E+L−min(E,L,1/ĝA)] because just one early follower takes the path into the flat level. The union is q(s+d+t). BASE pays qL plus sqrt((q max(E,L))² − (.1 L z)²), where z is the 95% normal critical value. The second term deducts the sole residual’s credit. Both policy orders matched this calculation within 1e−10.

For s,d,t = 1,2,2, five people can shift by .9 each, giving 4.5 with probability .1 of observing zero in the only follower. The union requires 4.875. True chances stay at 1/2 and 2/3.

| Chances used | First trial | BASE | Capped truth |
|---|---:|---:|---:|
| 1/2, 2/3 | 3.900 | 5.790291 | 4.875 |
| 3/4, 2/3 | 3.575 | 4.848615 | 4.848615 |
| 3/4, 8/9 | untested | 4.372688 | 4.372688 |

Even true chances estimate two shared people instead of one. In the last row the fitted path load drops from 3 to 1.5. Even before credit, 2.925 + 1.4625 = 4.3875 falls short of 4.5. These are supplied nuisance predictions in records, not frequencies of learner errors or evidence of marginal undercoverage.

Exact enumeration reproduced X385’s 218/384 maximum shortfalls. With true chances 1/2 and 2/(s+t), the first trial fell below the union 64 times and below the risk shift 17 times. With fitted first chance 3/4 those counts were 224 and 60. Capped truth passed all 384 original cases. Changing only the fitted first chance produced 92 union failures and five shift failures. Also setting the fitted second chance to 8/[3(s+t)] produced 264 and 36. Both trials stayed within the requested payment bounds wherever tested.

## Owner choice and limits

Keep the cap and close, retaining docs/technical-reference/inference.md:397–410. Reopening for a rule allowed to widen would require at least 0.502312 more than BASE in the last example. A narrower scope could require proven common membership and matched mass, leaving estimated overlap untouched. I would only pursue that for a demonstrated need in small samples.

The stop rule ended work before steps 5–7. No study proposed or rerun, 0 study CPU-hours. Width smoke took 19.19 CPU-seconds. No X385 pair coverage screen, ratio width check, route audit or registered movement count. Lean checkout omitted canonical replicate files, so I did not infer movements from summaries. The pinned plans tree lacked rows/X396/plan.md. No claim relies on it. No registered seeds drawn.

## Record

BASE ce2f794c437d5161e86fa11613e6a4a1d5b3ec0d. Plans 8a9c84e8418db2910b2d3d7acd14069433bd458d. Read the search and report in X385, tests/unit/test_level_bound.py:489–526, src/cleverly/inference/_hidden.py:523–574,673–697,776–809 and src/cleverly/inference/influence.py:3176,3373–3402,4389–4416. Rerun criteria are in docs/development/method-benchmarking.md:680–713.

- Start date -u was Fri Jan 1 22:43:55 UTC 2027.
- Sites used for clones and locked packages were github.com and the Python package index distribution host files.pythonhosted.org.
- git clone --filter=blob:none --no-checkout for cleverly-tmle and cleverly-beta-plans ended with “Cloning into 'tmle'...” and “Cloning into 'plans'...”. Sparse checkout and git rev-parse HEAD returned the revisions above.
- git log on the branch tips showed ce2f794c4 for X385, b825d47a0 for X396 and 4faa773c8 for X413 part 3.
- uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project installed 116 packages, ending with wcwidth==0.9.4. The import resolved to the BASE source.
- python probes/reproduce.py ended with the three warnings summarized above.
- python probes/price.py ended with CPU seconds 19.194985859.
- python probes/union.py ended with capped oracle below union 264 below shift 36.
- End date -u was Fri Jan  1 22:49:12 UTC 2027.

