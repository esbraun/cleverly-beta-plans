# R1 plan review 4 (plan rev 4)

**Verdict: amend then implement.**

Plans commit read: `7af9ed1c` (`rows/R1/plan.md` rev 4, `plan-review-3.md` with its remediation
table, `proto/rev4/kink.py`). Diff read: `git diff 7fd653e0..7af9ed1c -- rows/R1/`. Code read at
cleverly-tmle `305c37c` (`interventions/policy.py` 428-800 and 2395-2420, `data/causal_data.py`
1680-1775, `_support_rows.py` 595-620). Scope: the review-3 fixes and the text they touched.
Unchanged sections and the fixes that reviews 1-3 confirmed were not reopened.

Counts: **0 blockers, 1 major, 2 minor, 2 nits.**

Reviewer scripts are in `rows/R1/proto/review4/`. Each runs from any directory with
`/home/user/cleverly-tmle/.venv/bin/python <script> [args]` and loads `proto/rev4/kink.py`'s
helpers (and through them `proto/rev3/common.py`):

- `check.py R`: truths by three independent quadratures and by 4e7 Monte Carlo draws; `FLEX`'s
  limit error at three quadrature rules; the same rate check on DL-mar; and the outcome-limit
  statistic and the rev-2 witness at the pilot size on DL-point and DL-mar. Output at R = 200:
  `check200.out`, a few minutes single-threaded.
- `mut.py R`: six `FLEX` mutations against both clauses of the outcome-limit check. Output at
  R = 60: `mut60.out`.
- `frozen.py`: the rate check with the knot rule frozen, printed to eight digits. About 10 s.

**Re-runs.** `kink.py 40` reproduces every rev-4 number in 5.1, 5.3, 2.7 and the remediation
table exactly (`proto/review4/kink40.out`). That covers part 1's limit errors for the three
candidate terms, and part 2's limit errors, `||Q-hat - Q_0||` of 0.074, 0.068, 0.058 and the
remainder of +0.06, -0.04, -0.03 SD. It also covers the outcome-limit statistic of +0.0022,
+0.0113, +0.0029 SD with its caps of 0.158, 0.117, 0.067, the rev-2 witness, and part 3's C-fixed
reading (-0.0008, +0.0031, +0.0018 SD; 1.030, 1.033, 1.033). On this container it took well under
the 15 minutes the remediation states.

## Review-3 findings

| finding | fix holds? | note |
| --- | --- | --- |
| M-1 outcome fit never approximates | **partly; see new M-1** | The law change works. The kink `1.6 max(0, W1 - 0.2)` sits at `u = 0.6`, off the knots at `k = 1` (0.5) and `k = 2` (1/3, 2/3). `FLEX`'s limit error is nonzero and falls, and the threshold and `sin` rejections reproduce. The truths are right. `check.py` gives ATE 0.153333 and efficient variance 1.09892 with a 400+400 split by 400-point rule and with the plan's 32+32 by 64-point rule; 4e7 Monte Carlo draws give 0.15333 (MC SE 0.00001). An unsplit 64-point rule is off by only 3e-6 in the ATE (2e-4 SD at n = 4,000) and 1e-5 in the variance, so the split is good practice and not load-bearing. The C-fixed reading reproduces. The rate check that replaced the 0.005 bound cannot fail by Monte Carlo noise, because it reads a quadrature limit and no draws. Quadrature moves it by at most 4e-5 against step drops of at least 2.2e-4. It also holds on DL-mar (below). But it passes a frozen knot rule and an inconsistent basis (new M-1). The scope text in 5.1, 6.4 and 7.1 is in place |
| m1 inert implied-remainder clause | **holds** | The fitted-representer statistic can now fail. At the pilot size (`check.py 200`, 0.9 n training fold), the declared law gives +0.0033 SD (MC SE 0.0010) at n = 1,000 and +0.0106 (0.0004) at 2,000 on DL-point, and +0.0019 (0.0003) and +0.0086 (0.0003) on DL-mar. That is more than 80 MC SE below 0.10. The largest single draw is 0.19 SD, from a heavy-tailed representer draw at n = 1,000 with `||alpha-hat - alpha_0||` of 23.6, so a mean over 200 draws absorbs it. The rev-2 witness fails at both pilot rungs: +0.23 (MC SE 0.05; probability above 0.10 about 0.99) at 1,000 and +0.29 (0.02) at 2,000 on DL-point, and +0.30 and +0.37 (0.02) on DL-mar. At n = 1,000 the plan's R = 40 figure (+0.13, MC SE 0.14) understates it. The rule needs only one failing rung, and n = 2,000 fails by more than 9 MC SE. The pilot's cost is right: 4 laws x 2 members x (2.1 + 3.4) s = 44 s per draw, so 200 draws take 8,800 s, about 2.4 CPU-h. The per-fit figures are the rev-2 upper bounds with 10 folds, and `cost6.py` measures 0.34 and 0.39 s, so the budget is generous. The draw count is enough |
| m2 identity pieces and the undecidable label | **holds for routing; see new m1** | The second MTP row matches `Piece` (`policy.py:446-505`). `map=None` with `to_atom=None` is `is_identity`, an identity piece needs no inverse or derivative, and a mapped piece must declare both (`policy.py:497-502`). The `policy.py:705-712` example now ships. R-G6's list (line 165) still names every remaining form: longitudinal, `to_atom`, tuned cap, vector, randomizer, categorical `apply=`, and `pieces` on a numeric categorical node. Every field the predicate reads is on the object: `pieces` is a tuple once `randomizer` is `None` (`_check_pieces`), and `lower` and `upper` are floats or callables after `__post_init__`. So the predicate is computable. Its edges and its home are not specified (new m1, m2) |
| m3 evidenced dimension | holds | `p <= 51`, with two columns at two levels or one column at four levels, appears in the summary, 2.4, 6.4 and 7.1 |
| N1, N2 | hold | |

**Budget.** The figures check. Pilots are 15.5 + 15.5 + 7.3 + 1.2 = 39.5 CPU-h ("about 40"). With
286 CPU-h of runs that gives 325.5, stated as 326. The budgets are 85 + 20 + 178 + 20 + 75 + 9 +
25 + 2 = 414, plus the 48 CPU-h contingency, 462 at most. The `riesz-direct` pilot budget is
15.5 x 1.25 = 19.4, rounded to 20. The Freeze-1 pilots are 15.5 + 15.5 + 1.2 = 32.2 estimated
(32) and 20 + 20 + 2 = 42 budgeted.

## New findings

### M-1 (major). The rate check passes a frozen knot rule and an inconsistent `FLEX`, so it does not show that the sieve's growth does the work

**Evidence.** 5.1 (`plan.md:1033-1034`) requires, on DL-point and DL-mar, that `||Q-bar - Q_0||`
is "positive at every rung and falls strictly across the three rungs, per arm". The check has no
magnitude bound and no minimum fall, so it passes the following defects:

- **Knot rule frozen at `k = 0`.** This is the failure review 3's M-1 named: knot growth doing no
  work. The vanishing penalty alone makes the error fall strictly: 0.00580415, 0.00578447,
  0.00577484 (treated) and 0.00473139, 0.00470856, 0.00469806 (control). Freezing at `k = 1`
  behaves the same way. The rung-3 to rung-1 ratio is 0.99, against 0.44 and 0.45 for the declared
  rule (`frozen.py`).
- **`W3` dropped from the basis** (no categorical crossing). This `FLEX` is inconsistent, with a
  limit error of 0.026-0.029 per arm, five times the declared one and flat (0.0263, 0.0261,
  0.0257). It still falls strictly, so clause 1 passes. Clause 2 also passes: +0.020, +0.043,
  +0.034 SD (MC SE about 0.012), all below 0.10 (`mut.py 60`). The rev-3 0.005 bound caught this
  defect; rev 4 does not.
- **Total penalty times 1,000.** The limit error is 0.056, 0.049, 0.039 and falls, so clause 1
  passes. Clause 2 catches it (+0.23, +0.25, +0.20 SD). Times 100 passes both clauses, with a limit
  error of 0.012-0.014, which is still a consistent fit.

The declared mutation witness, the rev-2 penalty, fails only because its error rises with `k`. No
witness exercises the knot-growth component that the new law was chosen to exercise. That is the
case CLAUDE.md's "add a nonzero witness or a deliberate-mutation control that fails when that
component is wrong" covers. The 6.4 condition text ("limit error nonzero and falling") would then
be true of a `FLEX` that is not a sieve.

**Remediation.** Replace clause 1 on DL-point and DL-mar with a bounded rate check, per arm:

1. `||Q-bar - Q_0|| <= 0.01` at every rung. The declared maximum is 0.0058, and 0.0058 on DL-mar
   in the arm norm.
2. The error at rung 3 is at most 0.6 times the error at rung 1. The declared ratios are 0.44 and
   0.45 on DL-point, and 0.44 and 0.45 on DL-mar in either norm (`check.py`). A stepwise factor
   would be too tight: the control arm falls only from 0.0047 to 0.0044 between `k = 0` and
   `k = 1`.

Then declare two more mutation witnesses in the design test: the knot rule frozen at `k = 0`,
which fails part 2 at a ratio of 0.99, and `W3` dropped, which fails part 1 at 0.026. Have the
design test build `Q-bar` with the driver's own `k(m)` and basis builder, fitted by Newton on the
quadrature weights. The check then reads the declared learner's code, not a parallel
reimplementation of it, and a knot or crossing defect in the driver shows.

### m1 (minor). The supported-MTP predicate admits an infinite `Support`, and it does not say what happens when no `Support` is declared

**Evidence.** 6.4 (`plan.md:1414-1418`) requires "numeric `lower` and `upper` such that
`lower <= Support.lower` and `upper >= Support.upper` (both `Support` bounds numeric)". `Support`
stores `float(value)` and rejects only NaN (`policy.py:543-551`), so `Support(-inf, inf)` is
numeric. The same holds for `Piece`'s bounds (`policy.py:476-485`). Under that `Support`, a
one-piece `ModifiedPolicy` carrying a shift, `Piece(-inf, inf, a + delta, ...)`, satisfies the
predicate and is labelled supported. Its ratio `g(a - delta | w) / g(a | w)` is unbounded on a
Gaussian-type law, which 5.3 dropped as "outside Remark 2 (i) and CNS Assumption 9". The same
policy written as `Shift(delta)` is experimental, so two spellings of one policy get two labels.
Declaring a `Support` is optional: `check_continuous_policy(..., support: Support | None = None)`
at `policy.py:2406`, set through `treatment_support=` (`causal_data.py:1688`). With no `Support`,
the predicate's comparison is undefined.

Also, 6.4's reason for the other policies ("can jump in its ratio at a breakpoint or a cap:
`Shift` and `Scale`, capped or not") is wrong for an uncapped `Shift` or `Scale`. Its ratio has no
jump. Its reason is that no bounded `Support` is mapped into itself, so the ratio bound of Remark
2 (i) is not established.

**Remediation.** Require a declared `Support` with finite numeric bounds, and make every other
case, including no `Support`, experimental under direct. Give uncapped `Shift` and `Scale` their
own reason: "the ratio is not shown bounded (Remark 2 (i), CNS Assumption 9)". Also say in the
condition text that the label assumes the declared map is smooth and maps the `Support` onto
itself, since smoothness of a callable is not decidable.

### m2 (minor). The predicate has no home in the support key and no test pins the label

**Evidence.** 6.4 says the engine evaluates the predicate. 3's support entries list the axes
`representer`, `submodel`, `dictionary` and `tuning` (`plan.md:757-759`), and the shipped MTP
rows key on `options` and `treatment` (`_support_rows.py:595-615`). No axis or option carries the
policy's form, so the plan does not say where the predicate's value enters the `SupportKey`.
T-REF-ALL's new fixtures (one mapped piece; identity plus mapped) assert availability records
(ship or refuse), not the support label. No test asserts that P-smooth's form reads supported and
the others read experimental.

**Remediation.** Name the key: for example an option `policy_form` in `{"single_covering_piece",
"other"}` on the direct MTP rows, computed at fit, with the supported row requiring the first.
Add a test, a T-MTP-LABEL or a T-REF-ALL clause, that asserts the label on these fixtures. One
covering mapped piece reads supported. Each of the following reads experimental, with its reason:
identity plus mapped, one mapped piece narrower than `Support`, `Support(-inf, inf)`, no
`Support`, callable bounds, an uncapped `Shift`, and `Piecewise`.

### N1 (nit). 5.1's shared truth rule still says unsplit 64-point quadrature

`plan.md:988-990`: "Truths are exact (finite enumeration times 64-point Gauss-Legendre quadrature
in each continuous coordinate, two independent routes in the design test)". 5.3 splits `W1` at the
kink. Add the exception to 5.1, and have both routes split. The split is not load-bearing: unsplit,
the ATE is off by 3e-6 and the limit errors by at most 4e-5, so no verdict changes. But "exact"
should describe what the design test does.

### N2 (nit). "Falling on one law" and the DL-mar norm

6.4 (`plan.md:1395-1396`) says `FLEX`'s limit error is "nonzero and falling on one law". 5.1 names
two laws, DL-point and DL-mar, which share the outcome regression. Say "on DL-point and DL-mar".
On DL-mar the fit is weighted by `P(C = 1 | A, W)`, so the fit norm and the arm norm differ: 0.0047,
0.0039, 0.0021 against 0.0058, 0.0049, 0.0026 on the treated arm. Both pass, but the rate check
should name its norm. The fit's own weight `E[1(A = a) C (.)^2]` is the natural choice.

## Checks with no finding

- **The rate check cannot fail by design.** It reads `FLEX`'s population limit, computed by
  quadrature, and no draws, so it carries no Monte Carlo noise at any pilot size. The smallest step
  is 3.2e-4 (DL-mar, control, `k = 0` to `1`), and changing the quadrature moves an error by at
  most 4e-5.
- **DL-mar.** The new law's kink holds there as well: in the fit norm 0.00472, 0.00392, 0.00209
  (treated) and 0.00415, 0.00383, 0.00186 (control). The efficient variance is 1.534, which the
  design test computes. The plan states none, as in rev 3.
- **Finite-sample remainder.** +0.06, -0.04, -0.03 SD reproduces, with the stated MC SE. The
  calibration pilot fixes it, as the remediation says.
- **Budget arithmetic** (above).
- **R-G6 text.** No shipped form now reaches R-G6 for a reason its text omits.
