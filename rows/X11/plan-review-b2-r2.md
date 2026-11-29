# X11 (b2)(1) plan review, repeat: learned rules at more than two nodes

**Verdict: amend then implement.**

Plan read: `rows/X11/plan-b2.md` rev 2 at plans commit `8a119564`. Prior review:
`rows/X11/plan-review-b2.md` (rev 1 at `c519c3ea`). Code read at cleverly-tmle `0950da67`. All
code was run from a clean `git archive 0950da67` export, because the cleverly-tmle working tree
has an uncommitted edit to `src/cleverly/longitudinal/learned.py` (it already defines
`LearnedRules(branch_blips=...)`).

This is a narrow repeat review. It checks each fix and the text the fix touched. Unchanged
sections were not re-reviewed.

Counts: blocker 1, major 0, minor 1, nit 3.

## Prior findings

| finding | fix holds | note |
| --- | --- | --- |
| M1 (n by criterion) | holds | the criterion picks 3,200: P = 0.105 at 2,800 and 0.003 at 3,200 (below) |
| M2 (limit rules) | holds, with new m1 | a 400,000-row sample with the declared parametric learners is a sound stand-in for the limit. The 2-SE premise is ill-defined (m1) |
| M3 (memory guard) | **does not hold** | the new count under-predicts the traced peak at K = 2 already, and its tests are tautological (B1) |
| M4 (ported study control) | holds | |
| M5 (`node_dependence` dropped) | holds | the design-test assertion replaces it |
| m1 (remainder) | holds | the display is exact (derivation below). "Up to the reindexing" is unneeded |
| m2 (`a1` at node 3) | holds | |
| m3 (`squared_w1` features) | holds | |
| m4 (locality pilot) | holds | |
| m5 (integrator check) | holds, nit N3 | |
| m6 (K-node evidence) | holds | `long-horizon-categorical-longitudinal-tmle.md:63-86` has covariate rules (`respond`) at three decisions |
| m7 (page list) | holds | the cited lines (`learned.py:376, 436-449, 494`) match |
| m8 (CI placement) | holds | |
| m9 (fit count) | holds, nit N1 | the recount double-counts the locality control |
| N1 to N4 | hold | the N2 mechanism works: `Plan` and `LearnedRegimen` are frozen dataclasses, and `checked` reaches only the preflights and the guard |

**Remainder (m1).** Write `w_k = prod_{j<=k} g_{0,j}/g_j` and `T_k` for the true regression on the
d-path. Then `Psi(P) - Psi_0 + P_0 D = sum_k E^d[(w_k - 1)(T_k Qbar_{k+1} - Qbar_k)]`. Split
`T_k Qbar_{k+1} - Qbar_k` as `(Qbar_{0,k} - Qbar_k) + T_k(Qbar_{k+1} - Qbar_{0,k+1})`. Reindex the
second sum (its `k = K` term is `Y - Y = 0`). The result is
`sum_k E^d[w_{k-1}(g_{0,k}/g_k - 1)(Qbar_{0,k} - Qbar_k)]`, which is the plan's display exactly.

## New findings

### Blocker

**B1. The memory guard's new count for a learned regimen predicts less than the traced peak, and
both of its tests pass whatever the count is.**

Section 3.2 replaces `plans=len(branch_plans)` with `plans=1` plus
`min(n_jobs, V) * 3 * 2^(K-1) * n * 8` bytes. W-K11 checks that the estimate "equals one recursion
plus the Q-learning term by hand". W-K2 checks that the two-node estimate "is at most its value at
`0950da67`". Neither test compares the prediction with a measured peak. The guard is a calibrated
model: `MARGIN * draw` must cover the `tracemalloc` peak (`_memory_guard.py:1-28`). At `0950da67`
the learned regimen is the guard's highest checked cell, at 3.26 and 3.31 times its traced peak
(`tests/diagnostics/x106_j2d_memory/part_d/fit.out:154-155`; `test_longitudinal_memory_guard.py:106`
asserts `high["est"] == "learned"`).

Evidence: a two-node fit on the unit panel (`panel()` of `test_longitudinal_learned_regimen.py`),
traced, with the captured `FitCounts` re-predicted at `plans=1` plus the plan's term (K = 2, one
job):

```text
$ cd .../review2/clean && .venv/bin/python -I .../review2/guard.py <n> <F>
learned: n=5000  F=3  plans=4 width=5 traced peak 3.6 MiB;  MARGIN*draw/peak = 2.42
  proposed plans=1 + Q term: MARGIN*draw/peak = 1.03; draw/peak = 0.76
learned: n=20000 F=3  plans=4 width=5 traced peak 10.8 MiB; MARGIN*draw/peak = 3.12
  proposed plans=1 + Q term: MARGIN*draw/peak = 1.26; draw/peak = 0.93
learned: n=20000 F=10 plans=4 width=5 traced peak 16.4 MiB; MARGIN*draw/peak = 2.40
  proposed plans=1 + Q term: MARGIN*draw/peak = 0.91; draw/peak = 0.68
```

Even with the margin, the proposed prediction falls below the peak at ten folds (0.91). The
documented floor is 1.35 over fitted cells and 1.22 over checked cells (`fit.out`, "min 1.22").
So at K = 2 the change would let through a fit whose peak exceeds its prediction, and the gap
grows with K. Two terms are missing:

- **The working set is not "released node by node".** Forward assignment (3.1 step 3) needs
  `d_1` first, and `d_1` is known only after node 1, the last node fitted. So every node k >= 2 must
  keep its per-prefix blips and rules until the end of the fold's Q-learning, whatever
  `keep_branch_blips` says. The shipped code does this already: it keeps `second` and
  `second_rules`, both `(n, 2)`, until `first_rule` is known (`learned.py`
  `_learn_in_fold`, 0950da67). The retained set is `2^K - 2` blip arrays (plus the rules) on top
  of the transient `3 * 2^(K-1)`. That is about `2.5 * 2^K` arrays, against the claimed
  `1.5 * 2^K`.
- **The retained fold results are uncounted.** `learn_fold_rules` returns `V` folds of `(n, K)`
  float blips and `(n, K)` int8 codes. The fit holds them until the record is built. That is
  `V * K` arrays, independent of `n_jobs`, which is 30 arrays at V = 10 and K = 3. The guard's
  `FRT` constant (0.506 per fold-node at `plans=1`) does not cover them. Before this change, the
  three extra plans of the four-plan count did.

Also, "At K = 2 this is 12 n bytes per job" is wrong: `3 * 2 * 8 = 48 n` bytes.

**Remediation:**
- Derive the learned-regimen count from traced peaks, as X106 J2d did: K = 2, 3 and 4, F = 3 and
  10, n = 5,000 and 20,000. For example, use `plans=1` plus `c * (V*K + 2^(K+1))` arrays, with
  `c` set so that every measured cell reads at least `MARGIN` times its peak.
- Replace W-K11's equality-to-itself with "the prediction is at least `MARGIN` times the
  `tracemalloc` peak of the K = 3 test fit". Keep the refusal just below and just above the
  prediction.
- Drop W-K2's "at most its value at `0950da67`", or replace it with the same peak bound at K = 2.
- Re-measure the learned `variants` cells and regenerate the accuracy phrases they feed:
  `part_d/fit.out:154-155`, `rev9/fit11c-sum.out:128-129`, `generate.py:653`,
  `test_longitudinal_memory_guard.py:106`, and the justification of `FACTOR = 3.5` ("largest
  margined ratio ... 3.31", `_memory_guard.py:79-82`). They describe the old count.
- Correct the 3.1 and 3.2 text ("released node by node", "12 n bytes").

### Minor

**m1. The `squared_w1` limit-bias gate (at least 2 SEs) names an unstated quantity and an SE the
design test cannot read.**

Section 5 measures the "untargeted estimator's limit" against the limit triple's value "in units
of the pilot's SE". There are three problems:

- **The pilot runs after the declaration commit** (8, step 3). A design-test gate that the
  declaration must pass cannot read the pilot. If the gate fails after the pilot, the outcome
  coefficients change and the pilot is void.
- **The two-node study used the efficiency bound.** It divides by
  `sqrt(Var D_{d_inf}) / sqrt(n)` at the declared n, computed by the integrator
  (`test_learned_regimen_ltmle_design.py:96`, `limit["bound"] / np.sqrt(study.PRIMARY_N)`). Since
  the bias is fixed and the SE scales as `n^{-1/2}`, the ratio is defined only at a stated n.
- **The quantity changed without a stated method.** The two-node study pinned the Q-learning
  plug-in's limit. It called the estimator's own untargeted control "another quantity ...
  measured, not pinned" (`_learned_regimen_law.py:578-582`; README line 23). Rev 2 names the
  estimator's untargeted limit, which needs the estimator's pooled followers regressions under the
  limit triple. The plan does not say how that is computed.

**Remediation:** take the SE as the bound at the declared n, from the integrator. Name the
quantity. Either pin the Q-learning plug-in's limit, as at two nodes, or compute the estimator's
untargeted recursion under the limit triple on the 400,000-row sample. Take the limit triple's
value from the integrator, not the sample mean.

### Nits

- **N1. Budget.** 1,200 + 9,200 + 2,400 + 2 x 1,200 + 1,200 is 16,400 draws. With the 1,200
  locality control fits that makes 17,600 fits, the same as the two-node study (README line 93).
  The plan's "about 17,600 draws and 18,800 fits" counts the control twice. The CPU-hours fall
  about 6%.
- **N2. Citation.** "the guard's calibrated 1-to-4 range (`_memory_guard.py:115`)": line 115 is
  `LEARNER_RANGE` (default library, plans 2 to 4). The LTMLE family's fitted range is
  `FITTED["ltmle"]["plans"] = (1, 4)` at `:517`.
- **N3. Integrator check.** To verify 1e-8, `scipy.integrate.quad`'s default `epsabs` (1.49e-8)
  must be tightened, for example `epsabs=1e-11, epsrel=1e-11`. State it.

## Checks run

- n criterion (`review2/strata2000.py`: the previous reviewer's script with 2,000 replicates):
  - n = 2,800: P(some fold-stratum < 150) = 0.105, smallest (1,0,0) at 0.068.
  - n = 3,200: P = 0.003, per-replicate minimum mean 187.3, 1% quantile 160.
  - The criterion gives 3,200, as declared.
- Limit stand-in: the declared learners are parametric (per-stratum logistic, least-squares
  cubic). The 400,000-row limit has about 1/12 of a training fold's sampling error. The
  second-sample check at 99.5% code agreement guards the rest. Sound.
- Scratch files: `/tmp/claude-0/-home-user/fa90fd02-10ae-540b-a09c-9e1520950fcf/scratchpad/review2/guard.py`,
  `/tmp/claude-0/-home-user/fa90fd02-10ae-540b-a09c-9e1520950fcf/scratchpad/review2/strata2000.py`,
  and the clean export in `/tmp/claude-0/-home-user/fa90fd02-10ae-540b-a09c-9e1520950fcf/scratchpad/review2/clean/`.

## Remediation (plan rev 3)

| finding | adopted | section changed | note |
| --- | --- | --- | --- |
| B1 | adopted | 3.2 (LearnedRules peak, Memory guard), 4 (W-K11) | count derived from traced peaks at K = 2, 3, 4 with a fitted coefficient meeting the 1.35 floor in every cell; held fold blips counted; W-K11 bounds against traced peaks; peak claim corrected; 48 n slip gone with the formula |
| m1 | adopted | 5 (Limit rules) | untargeted limit defined as the Q-learning plug-in at the limit learners; bias in units of sqrt(efficiency bound / declared n), fixed before the pilot |
| N1 | adopted | 5 (Budget) | 16,400 draws, 17,600 fits |
| N2 | adopted | 3.2 | `_memory_guard.py:517` |
| N3 | adopted | 5 (Truth integrator) | quad epsabs and epsrel 1e-11 |
