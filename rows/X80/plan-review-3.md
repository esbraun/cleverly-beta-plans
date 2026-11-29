# X80 plan review 3 (rev 3, narrow repeat)

**Verdict: amend then implement.** The amendments are text only, and no further review is
needed.

Read: plans `rows/X80/plan.md` rev 3 at **4e1e37ca**, with `rows/X80/plan-review-2.md` (its
seven findings and its remediation table), `git diff d638e65e 4e1e37ca -- rows/X80/plan.md`, and
`guide/studies.md` ("Red cells", "Sizing") at 4e1e37ca. Code at cleverly-tmle 197a7f5. This review
covers only the text the remediation touched. Earlier accepted decisions are not reopened.

Counts: **0 blocker, 0 major, 2 minor, 2 nit.**

## Review-2 findings

| # | finding | rev 3 | note |
| --- | --- | --- | --- |
| 1 | major: observed-slot identity contradicts the slot weight | **resolved** | The identity is now stated for the prefix-class sum, and the argument is right (see "Path-engine identity" below). Check 2 is restricted to the baseline design. Check 2's path-engine clause and 3b both say that `path_weight()` matches and a single slot does not, so the two checks no longer conflict. Wording nit on 3b, new finding 4 |
| 2 | major: D2 underpowered; suspect has no exit | **resolved** | 2,400 draws at $4n$ are recomputed below, and the exit is declared. It agrees with "Red cells": an unfixed defect never becomes an owner row, and the cell is not rerun to buy a pass, because the cell stays red. Two follow-ons, new findings 1 and 2 |
| 3 | minor: attachment must keep `node_ratio` | **resolved** | `replace(fit, ratio_trim=...)` at `_run_hazard`'s returns covers every caller. Check 1 asserts that `node_ratio` survives. Site check below |
| 4 | minor: policy cell cannot exercise the lower-only bound | **resolved** | The claim is right. On law LH, a touched cell's capped product includes the node-1 factor capped at $Q > 1$, and the censoring factors are $\min(1/c_s, Q) \ge 1$. So $\tilde c \le 0.7/Q < 1$, and the upper bound of one never binds. The branch's evidence moves to check 3 with (0.01, 0.9) |
| 5 | minor: Petersen et al. stretched | **resolved** | 2.3 and section 7 now rest the claim on the martingale argument for any bounded $w(k, a, W)$, and cite Petersen et al. only for the point-treatment statement |
| 6 | minor: mechanism learners not named | **resolved** | The sibling's `Logistic` (`tests/studies/_option_trim_law.py:281`, exact Newton, `:267`) is named and pinned in the design test and in `G65`'s learner key |
| 7 | nit: citations and raise site | **resolved**, one leftover | `longitudinal-tmle.md:2259-2263` is the remainder sentence, and `sequential.py:942-944` is the `ratio_trim` field and its comment. Section 1 raises at `estimator.py:7000`. Section 3's table still names `separable.py:324`, new finding 3 |

### Path-engine identity (finding 1)

The 2.2 argument holds, with one step it leaves implicit.

- `_enumerate_paths` branches only at a policy or tilt node, and there it writes
  `extended[:, time - 1] = float(code)` for every unit (`hazard.py:2372-2373`). A static or rule
  node extends a path without branching (`:2353-2357`). Two paths of one owner therefore differ at
  some policy node in a code that is the same for every unit. For each unit, the owner's slots
  that carry the observed prefix through $k$ are exactly one subtree of the enumeration, and
  $m_{r,k}$ and $\tilde c_{r,k}$ are constant on that subtree. Other owners' slots carry
  `q[r] = 0` (`:2416-2418`). This is the step the plan leaves out.
- Every policy row is a simplex: `counterfactual_policy_density` raises `DataError` otherwise
  (`regimen.py`, its Raises section). Over the subtree, the future products
  $\prod_{s>k} q_{r,s}$ therefore sum to one.
- The drop rule at `hazard.py:2369-2371` skips a branch only when `mass * at[:, code]` is zero for
  every unit. Take a unit with $m_{r,k} > 0$. A dropped descendant contributes zero to that unit's
  future sum, because some factor after $k$ is zero for it. For a unit with $m_{r,k} = 0$, both
  sides are zero ($\tilde w = 0$, and $\pi_{\mathrm{cum},k} = 0$). Dropping preserves the sum.
- So $\sum_{u:\,\bar u_k = \bar A_k} \tilde w_{r,k}(u) = \pi_{\mathrm{cum},k} / B_r(\tilde
  c_{r,k})$. Here $\tilde c$ is evaluated at the observed prefix, where $e_{r,s}$ are the observed
  `lmtp` entries, so $B_r(\tilde c) = \mathrm{bound}(\pi_{\mathrm{cum}}/\tilde R_k)$ under the
  same owner flag. `path_weight` computes exactly this sum (`hazard.py:763-771`: `observed_match`
  and `at_risk`, `einsum` over $u$).

Check 3b's contrast is right: at node $k = 1$ of that design, the observed slot's weight is
$\pi_{\mathrm{cum},1}/B_r(\tilde c_{r,1}) \cdot q_{r,2}(A_2)$, a factor of $q_{r,2}(A_2)$ away
from the iterated-mean weight. At $k = 2$ the two are equal (new finding 4).

### D2 numbers, recomputed

```text
$ cd /home/user/cleverly-tmle && .venv/bin/python /tmp/claude-0/-home-user/54870a4c-5759-5a57-bd6f-2f8a5fef02f3/scratchpad/review/x80_d2.py
smallest red |b| at R=1000: 0.1685
draws=400 b=0.17: P(finite-sample reading | 1/n bias)=0.186  P(finite-sample reading | nonzero limit)=1.14e-09
draws=1600 b=0.17: P(finite-sample reading | 1/n bias)=0.790  P(finite-sample reading | nonzero limit)=3.43e-21
draws=2400 b=0.17: P(finite-sample reading | 1/n bias)=0.939  P(finite-sample reading | nonzero limit)=5.51e-28
draws=2400 b=0.2: P(finite-sample reading | 1/n bias)=0.985  P(finite-sample reading | nonzero limit)=1.81e-35
```

These match the plan's 0.94, 0.79 and 0.19, and its bound below $10^{-27}$ (output trimmed to the
quoted rows). The script treats the run's value as exact and the red value as positive.

### Attachment and raise sites (findings 3, 7)

- `_run_hazard` (`estimator.py:4084`) returns at `:4230` (MTP branch, which merges the recursive
  shared call at `:4175`), `:4253` (separable, refused under a trim), `:4275` (`msm=`) and
  `:4298`. Its callers are `:4175`, `:8042` (block) and `:12189` (`_refit_bound`, which passes
  `draw.mechanism`, the mechanism that carries `ratio_trims` since `:7960-7966`). Attaching at the
  returns covers all three. A repeated `replace` on the merged shared fits is idempotent.
- The backward pass returns through `target_time_varying` (called at `estimator.py:7978`, with
  fits built at `hazard_backward.py:1645-1662` carrying `node_ratio=ratio` from `:1630`). The MTP
  and cell fits carry `node_ratio=node_ratio` (`hazard.py:4300`). `_with_node_ratio`
  (`estimator.py:4601-4606`) would overwrite these, so the plan's `replace` is the right call. The
  backward pass does not go through `_run_hazard`, so the plan's separate site for it is needed.
  Either the `walked` dict at `:8009-8012` or `target_time_varying`'s return works.
- `estimator.py:7000` is `separable = resolve_separable(prepared, separable_specs)`, preceded by
  `self._refuse_separable(prepared, learned)` at `:6999` (defined at `:6122`), before any learner.
  This is the right site. `separable.py:324` is `def resolve_separable(`, which does not take the
  trim.

## New findings

### 1. minor: the D2 reading is one-sided, but a red cell's bias can be negative

The D2 rule (unchanged text inside the rewritten bullet) says: "Finite-sample reading: the 99%
interval of the standardized bias at $4n$ lies below the run's value and contains half of it.
Defect suspect: that interval lies above the run's value." These directions assume a positive run
value. Take a positive cell that is red at $\hat b = -0.20$ SD from a pure $1/n$ bias. At $4n$ the
value is about $-0.10$, and at 2,400 draws the interval is about $[-0.15, -0.05]$. That interval
lies *above* the run's value, so the declared text reads it as a defect suspect. The row then goes
back to plan review, and the probabilities quoted from `x80_d2.py` are wrong for every negative red
cell. The sign is not hypothetical on law LH: the W-blind trimmed limits are negative ($-5.5$ and
$-0.96$ SD), so a red trimmed positive may well be negative too.

Remediation: state D2 in magnitude, written into `regenerate.py`. The finite-sample reading is that
the 99% interval of $\mathrm{sign}(\hat b)\cdot b_{4n}$ lies below $|\hat b|$ and contains
$|\hat b|/2$. Read a defect suspect when that interval lies above $|\hat b|$.

### 2. minor: "about 2 to 5 CPU-h for one red cell" holds only for an in-sample cell

The plan's own budget is 5 to 12 CPU-h for $R = 1{,}000$ replicates of 16 fits, 4 of them
cross-fitted over five folds. That is about $12 + 4 \cdot 5 = 32$ in-sample fit-equivalents per
replicate, so 0.56 to 1.35 s per in-sample fit at $n = 2{,}000$ (5 h and 12 h over 32,000 fits).
At $4n$ with linear scaling, a fit takes 2.2 to 5.4 s, and 2,400 draws cost 1.5 to 3.6 CPU-h. This
is the plan's figure for an in-sample cell. For a cross-fitted cell (two of the four gated
settings), the same arithmetic gives about 7.5 to 18 CPU-h. This is arithmetic on the plan's
numbers. No fit was timed.

Remediation: give D2's cost per setting (in sample about 2 to 5 CPU-h, cross-fitted about 8 to
18 CPU-h, from the pilot's per-fit time). Say that a cross-fitted D2 is placed per "Where a study
runs", like the main run.

### 3. nit: section 3 still names `separable.py:324` as the refusal's site

Section 3's table, row `src/cleverly/longitudinal/separable.py:324 (resolve_separable) | the
separable refusal of section 1` (plan line 256), contradicts section 1, which raises at
`estimator.py:7000` because `resolve_separable` does not take `ratio_trim`. Remediation: point the
row at `estimator.py:6999-7000` (beside `_refuse_separable`, `:6122`).

### 4. nit: 3b's "differs from it by $q_{r,2}(A_2)$" should say a factor, at node 1

The observed slot's weight is the iterated-mean weight *times* $q_{r,2}(A_2)$, and only at node 1.
At node 2 the future product is empty and the two are equal. Remediation: "at node 1, the observed
slot's own weight is the iterated-mean weight times $q_{r,2}(A_2)$ (equal at node 2), for units at
risk at node 2".

## Remediation (plan rev 4)

| finding | section | change |
| --- | --- | --- |
| 1 minor: D2 one-sided | 5 red-cell reading, D2 | state both readings in $|\hat b|$ with $\mathrm{sign}(\hat b)$ |
| 2 minor: D2 cost | 5 red-cell reading, D2; Budget | cost per setting; cross-fitted placement |
| 3 nit: separable site | 3 table | `estimator.py:6999-7000` |
| 4 nit: 3b wording | 4 check 3b | "times $q_{r,2}(A_2)$ at node 1, equal at node 2" |

## Remediation (plan rev 4)

| finding | verdict | section changed | reason for any rejection |
| --- | --- | --- | --- |
| minor 1: D2 readings assume a positive bias | adopted | 5 D2 (readings by magnitude with the run's sign) | none |
| minor 2: D2 cost holds only in sample | adopted | 5 D2 (cost per setting) | none |
| nit 3: stale refusal site in section 3 | adopted | 3 (`estimator.py:7000`) | none |
| nit 4: "differs by" for check 3b | adopted | 4 check 3b ("times", with the one-subtree step stated) | none |

Review 3 had no blocker or major finding, so the review loop ends with rev 4 (guide/process.md,
"Repeating a review").
