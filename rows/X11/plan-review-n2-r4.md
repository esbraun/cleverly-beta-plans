# Review of rows/X11/plan-n2.md rev 4 (X11 part (n2)), repeat review

**Verdict: implement, with the minor amendments below folded in (no blocker, no major).**

Counts: blocker 0, major 0, minor 3, nit 2.

Narrow repeat review of rev 4 (`git diff dc92a1c 0aac400`), with code read at cleverly-tmle
415fca9 (`git show`). Only the sections the diff touches were reviewed: 2.3 (one line), 2.9
(natural-course bracket and refusal), 3.2 and 3.4 (the cap), 4.5 W13, 4.6 W17, 6, 7 and open
question 8. The one new script is `rows/X11/scripts/review-n2-r4/lowhi.py` (standalone, run with
`python -I`).

## Previous findings

| # | resolved? | evidence |
| --- | --- | --- |
| r3-1 (blocker) the cap withdraws shipped limit rows | **resolved.** `cap_by_estimate` now acts only when `features` holds `learned_rule` or `optimal_rule` (`plan-n2.md:726-729`). **It covers every new row:** `bound_features` sets `learned_rule` when `parameter.stem in _RULE_VALUE_STEMS` (`omitted_variable.py:1648` at 415fca9), that set already holds `OPTIMAL_RULE_TARGET` (`:239`), and 3.2 adds `LEARNED_RULE_CONTRAST_STEM` and the optimal contrast stem to it (`plan-n2.md:633-635`). So every S1-S7 reading and the S8-S10 readings carry `learned_rule`, and `optimal_rule` is redundant as a trigger, though harmless. **It leaves every shipped label as at 415fca9:** the only `ovb_limit` rows are `_sg_rows()` (O1-O5, rules `response`, `intermediate`, `regime`, `msm`, `shift`, `_interpretation.py:1428-1497`). `resolve` matches `row.rule == rule` exactly (`:1895`), so no shipped row licenses a reading with `learned_rule` in its rule. The cap only demotes licensed readings, so it cannot change a shipped label. Shipped in-sample learned-rule limits, which do reach `resolve` today (`omitted_variable.py:1667-1670` returns early only for cross-fitted or optimal fits), read unlicensed now and still do. `evalue.py` is untouched, and it refuses every `parameter_axis == "learned_rule"` fit (`evalue.py:694-697`). The new sentence makes no claim about other studies. One side effect on printed text is nit 5 |
| r3-1, W17 (c) and its mutation controls | resolved in design. (c) pins O2, O4, O5 (and E3, E4) as licensed, and the scope-removed mutation must withdraw O2. (d) is narrowed to `_lr_rows`. The (c) control lacks a precondition assertion (new finding 2) |
| r3-1, open question 8 and section 7 | resolved: the question is answered "no" and recorded for X82 with the r3 table. The shipped paragraphs, evidence pages and the MSM notebook are left unchanged (`:1206-1209`). The rationale in 3.2 overstates what the shipped study measured (new finding 3) |
| r3-2 (minor) natural-course bracket | **resolved where $\hat\lambda_{\rm hi} \ge 1$.** The proof in 2.9 (`:565-569`) is right. By the definition of $\lambda_{\rm hi}$, $\hat r_{d(w)} \le \lambda_{\rm hi}/\hat g_s(d(w))$ row by row, so $P_n r_d \le \lambda_{\rm hi}x$. Then $x \ge m$ because $\hat g_s(d) \le \max_a\hat g_s(a)$, and $\partial_x(\lambda x - 1)/(x - 1) = (1 - \lambda)/(x - 1)^2 \le 0$ for $\lambda \ge 1$. W13's tight law agrees ($\lambda_{\rm hi} = 1.1$, $m = 2$, bracket $= 1.2 = \lambda^\star$, and $F$ evaluates to exactly `0.0` in floats). The premise $\lambda_{\rm hi} \ge 1$ holds for the truth (Jensen) but not for the estimate (new finding 1). **The $m \le 1$ refusal is right and refuses no well-posed request.** Since $1/\max_a\hat g_s \ge 1$, $m \le 1$ means $m = 1$, so one arm has short probability 1 at every row. The argmax rule then equals the natural course, and its contrast is identically 0, a 0/0 ratio. Every other deterministic rule picks an arm with short probability 0 at some row. In the population that forces $g(a \mid W) = 0$ there too, because $g_s = E[g \mid W_{-j}]$, so that rule's contrast is not identified. No rule has a defined gain, so refusing is correct. The wording is nit 4. W13's mutation (i) is now told apart by the brute-force mismatch (`:837-839`) |
| r3-3 (nit) fold-term limit | resolved (`:386`) |

## New findings

### 1. minor: the bracket proof assumes $\hat\lambda_{\rm hi} \ge 1$, which the estimate need not satisfy

Evidence. 2.9 (`:562-563`, `:567-568`) argues "$\lambda_{\rm hi} \ge 1$ (Jensen gives $r_a g_s(a) \ge 1$)".
That holds for the truth. But $\hat r_a$ is a cross-fitted regression of $1/\hat g$ on $W_{-j}$ through a
free `nu_regressor` (`:584-585`, for example `LinearRegression`), and $\hat g_s$ comes from a separate
refit. When $W_j$ barely moves treatment, the case a benchmark often meets, $\hat r_a\hat g_s$ sits near 1
on both sides. If $\hat\lambda_{\rm hi} < 1$, $(\lambda x - 1)/(x - 1)$ *increases* in $x$, and the bound fails.
`lowhi.py` uses two rows with $\hat r_a\hat g_s = 0.9$ everywhere:

```
lambda_hi 0.900 m 1.5556 bracket 0.7200 lambda* 0.8800 rule (1, 1)
F(bracket) 0.8000  F(bracket with max(lambda_hi,1)) -0.1556
```

Bisection then returns 0.72 in place of 0.88. Impact is small. With $\hat\lambda_{\rm hi} < 1$ every ratio is
below $\hat\lambda_{\rm hi} < 1$, so $\text{gain}_D < 0$ either way, and the reported `cf_d` is clipped to 0
(`omitted_variable.py:3709`). Only the unclipped `BenchmarkResult` gain (`:3354`) is wrong.

Remediation. Use $\lambda_{\rm hi}^{\rm nc} = (\max(\hat\lambda_{\rm hi}, 1)\,m - 1)/(m - 1)$. The proof then holds
as written, because $P_n r_d \le \hat\lambda_{\rm hi}x \le \max(\hat\lambda_{\rm hi}, 1)\,x$. Restate the Jensen
sentence as a fact about the truth. Add `lowhi.py`'s law to W13's bracket witness.

### 2. minor: W17 (c)'s scoping control can go vacuous

Evidence. (c) (`:857-859`) and the scope-removed mutation rely on O2's estimate reading
`"experimental"` at its covered configuration. That is true at 415fca9 (r3 `cap.py`), but it is
a registry fact that X82 or any estimate-row change can flip. If O2's CDE estimate later reads
supported, (c) still passes, and the mutation (the cap applied to every reading) no longer
withdraws O2. The scope would then be unpinned, and nothing would fail.

Remediation. In (c), assert `estimate.support.label == "experimental"` before asserting the limit
is licensed, so a flip fails loudly. Alternatively, also add a direct check that
`cap_by_estimate(licensed_reading, experimental_support, ("intermediate",))` returns the reading
unchanged, which does not depend on registry state.

### 3. minor: 3.2's rationale says the shipped studies measured the estimate's interval; the OVB study did not

Evidence. 3.2 (`:651-653`) says the O1-O5 studies "measured the limit at the covered
configuration, the estimate's interval included". `ovb-limit-coverage` fixes `cf_y = 0.3`,
`cf_d = 0.2`, `rho = 1` in every cell (`tests/canonical/ovb_limit_coverage/README.md:16`), and the
row sentence says so (`_interpretation.py:1510-1513`). At those strengths the limits are not the
estimate's CI, and no strength-0 cell exists. Only the E-value rows state that the interval
itself was measured. The conclusion, leave O1-O5 alone, still stands: those rows carry direct
coverage evidence for the limits they license. But the stated reason is unsupported, and an
implementer may copy it into a code comment or a docstring.

Remediation. Write: "Their own studies measured coverage of these limits at the covered
configuration (cf_y 0.3, cf_d 0.2), so capping them would withdraw direct evidence. Whether that
also speaks for the estimate's own interval is X82's question (section 9, question 8)."

### 4. nit: the $m \le 1$ refusal's wording and guard

"has no finite treatment gain" should read "has no defined treatment gain". For the rule equal
to the natural course the ratio is 0/0, not infinite. The guard is right but narrow. With
`g_bounds` lower 0, a short probability of exactly 0 at *some* rows gives $c_a = \infty - \infty$ in
$F$ even when $m > 1$. The short refit runs through `estimator.refit` with the fit's `g_bounds`
(`omitted_variable.py:3690`), so both cases arise only with an unbounded mechanism. Guarding
on $\min_{i,a}\hat g_s = 0$ covers both with the same message.

### 5. nit: "every shipped printed label is unchanged" (3.4 `:733-734`) holds for labels, not for text

An in-sample learned-rule limit has rule `learned_rule` and today finds no candidate row, so it
prints `PLAIN_NONE` (`_interpretation.py:1934`). Once S1's row (rule `learned_rule`,
`cross_fitting={"on"}`) exists, the same reading takes the nearest-row branch (`:1916-1932`) and
prints "Covered: ... This fit differs on cross fitting". That is the intended behaviour, but the
plan should say that this text changes, and name any summary fixture that pins it.
