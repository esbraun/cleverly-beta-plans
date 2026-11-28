# Review of rows/X11/plan-n2.md rev 3 (X11 part (n2)), repeat review

**Verdict: amend then implement.**

Counts: blocker 1, major 0, minor 1, nit 1.

This is a narrow repeat review of rev 3 (`git diff fb62216 fde7467`), with code read and run at
cleverly-tmle 415fca9 in a scratch worktree. Scripts are in `rows/X11/scripts/review-n2-r3/`.
`cap.py` and `cap_evalue.py` take the worktree root as their argument and run with
`PYTHONPATH=<wt>/src`. `fam26.py` and `ncbracket.py` are standalone. Unchanged sections were not
re-reviewed.

## Previous findings

| # | resolved? | evidence |
| --- | --- | --- |
| 1 (major) S8-S10 limit rows on experimental estimates | resolved for the study. S8-S10 are reporting cells with no registry row (`plan-n2.md:884-885`, `:1045-1050`, 3.4 `:694`), and the sentence at 5.1 is corrected (`:908-913`). 4.9 asserts every gated estimate's label on a pilot draw and moves cells that fail. S10 has its own fit and truth: `_learned_rule_law.rule_value` (`:443`), `fixed_rule_grid` (`:463`) and `fold_rule` (`:468`) exist at 415fca9, and the law's `non_exceptional` blip is at `:87`. The 26 + 6 = 32 rows match the diagnostic count. **The cap that comes with this fix is new finding 1** |
| 2 (minor) stacked fold-weight term | resolved: $n w_i(\hat\nu_{v(i)} - \hat{\bar\nu})/W$ is added (`:266-276`), per split under a stacked split mean, and W8 has the mutation. This is the term r2's `fd.py` verified (`3.59e-09`) |
| 3 (minor) `scale_ordering` | resolved: it is now a truth-harness self-check that raises, not a property family (`:977-983`, `:1077-1078`), and the bias rule alone carries the estimated-scale claim (`:968-976`) |
| 4 (minor) contrast root search and natural course | the predicate bisection $\lambda^\star = \inf\{F \le 0\}$ is right for the value and for a known-$K$ contrast, and the closed-form bracket holds for both: every $c_a \le 0$ gives $F \le 0$. The natural-course objective $F(\lambda) = E[\max_a c_a] + \lambda - 1$ is right, and it is nonincreasing. **Its bracket is wrong (new finding 2).** The narrowed class is right (see "The natural-course class" below) |
| 5 (minor) refusal 1 text | resolved (`:151-172`). With an intermediate, the alternative names its mechanism, and 2.7 confirms that no known-intermediate declaration exists |
| 6 (minor) budget rule | resolved: 5.3 steps 2-3 (`:1001-1013`) and 4.9 name the at-target rule, the pilot extension below 0.90, and diagnosis before the declaration, as `guide/studies.md` "Calibration budgets across arms" requires |
| 7 (nit) wording | resolved: 4.9 asserts 0.95, and the value is $S\sigma_0\bar\nu = 0.1816$ |
| sources-n2 edits | resolved. Every locator matches `sources-n2.md`: CCNSS v6 Assumption 2 p. 14, E.1 p. 25, Remark 8 p. 28, Sec 5.2.3 pp. 32-33, and E.5-E.6. JCI Theorem 6's condition is at p. 21, its proof in Appendix A p. 32, and the estimator in Appendix B. C3ν is the max-over-folds form with a limit $g$ (`:341-360`). C6ν is right: a value has $\nu_v^2 = E[1/g(d_v)] \ge 1$, the natural course $E[1/g(d_v)] - 1 > 0$, and a known $K$ needs the limit rule to differ from $K$. The boundedness bound $\lvert\varphi\rvert \le 2/\delta + 1/\delta^2$ checks, since $m(O, \alpha) \le 1/\delta$ and $\alpha^2 \le 1/\delta^2$. One leftover inconsistency is new finding 3 |

### Sizing, recomputed (no finding)

`fam26.py` (the r2 `fam.py` model with N = 26):

```
3200 0.996 0.9011 0.99223 0.8165
3600 0.99867 0.966 0.99711 0.9276
4000 0.99957 0.9889 0.99896 0.9734
bias .15 26 rows 0.9977
total 0.726 0.9889
total 0.756 0.9734
```

These reproduce the 5.3 table, 0.9977, and the product range of 0.973 to 0.989. R = 4,000 is the
smallest multiple of 400 at which both fits reach 0.95, because 3,600 gives 0.928 under the
pessimistic fit. The inflated control fails with probability about $10^{-114}$.

### The natural-course class (no finding)

At $\pi = g_s$ the short contrast representer $\pi/g_s - 1$ is 0, and the long one,
$g_s/g_L - 1$, is not. The long representer of $E[Y]$ is 1, so $\nu^2_{L,\pi} = E\sum_a\pi^2/g_L - 1$.
So $C_D(g_s) = 1$, and a uniform $c_D < 1$ over stochastic regimes is unsatisfiable. The narrowed
class still contains everything the target reads. The upper side reads $d_L$, the long-optimal
rule among $W$-measurable rules. A deterministic optimizer exists because $\Psi_\pi$ is linear in
$\pi$. The lower side reads $\Psi_{g^\star} \le \theta$, since $g^\star$ mixes $W$-measurable rules.
$\sup_d\nu^2_{s,d} - 1 = E[\max_a 1/g] - 1$ is the vertex value, so the bound's numbers do not
change. $C_D(g^\star)$ is the same share that the learned-rule natural-course bound already
needs, so including $g^\star$ adds no new degeneracy.

### Does the cap reach every path that prints a limit label?

Within its two instruments, yes. The OVB reading is built in `_limit_reading`
(`omitted_variable.py:1661`). Its two callers both have the estimate in scope: the bound
(`:3060`) and the robustness value (`:3867`, where `estimate = result[estimand]` comes just
before). The E-value reading is built in `evalue.py:1172-1197`. Summaries and plots read the
object's `limit_reading` (`_summaries.py:434`, `:956`, `:1097`; `plotting/_evalue.py:172`), so
they inherit the cap. The no-feature path returns `None` before `resolve` (`:1667`,
`evalue.py:1182`) and prints no label, so it is unaffected. Two other instruments print limit
labels and are not reached: `msm_bound_limit` (`marginal.py:1356-1392`) and
`missingness_tilt_interval` (`missingness.py:671`).

## New findings

### 1. blocker: the cap, applied to every shipped `ovb_limit` and `evalue_limit` row, withdraws five of the seven shipped licensed limit rows and prints a false sentence on the E-value rows

Evidence. 3.4 (`:701-703`) says every shipped `ovb_limit` and `evalue_limit` row passes through
`cap_by_estimate`, and it leaves the list of changed labels to the implementer's PR body. W17 (d)
(`:823-826`) sweeps every row with a synthetic experimental estimate. The shipped rows are O1-O5
(`_interpretation.py:1428-1508`) and E3 and E4 (`:1525-1580`). Each scope is restricted to its
own study configuration: in sample, the study's learners, n ≥ 2,000. `cap.py` fits each
`ovb-limit-coverage` cell at n = 2,000 (draw 0) and reads the estimate's `support.label` and the
shipped limit reading:

```
O1 ate ate estimate: supported | limit licensed: True
O1 ey1 ey1 estimate: supported | limit licensed: True
O2 cde_z0 ate estimate: experimental | limit licensed: True
O2 cde_z1 ate estimate: experimental | limit licensed: True
O3 coin ey_regime[coin] estimate: supported | limit licensed: True
O3 coin_vs_always ate_regime[coin vs always] estimate: supported | limit licensed: True
O4 w2 msm[W2] estimate: experimental | limit licensed: True
O4 a_w2 msm[a:W2] estimate: experimental | limit licensed: True
O5 plus1 ey_policy[+1] estimate: experimental | limit licensed: True
O5 plus1_vs_natural ate_policy[+1 vs natural course] estimate: experimental | limit licensed: True
```

`cap_evalue.py` does the same for `evalue-limit-coverage`:

```
E3 reason: No registered study covers this configuration. Nearest row: T01.binary (canonical-tmle), differing on qualifiers (strata).
E4 rr_t5 estimate experimental Row G30.survival licenses no derived estimate for this estimate.
```

E3's three stratum ratios all read experimental. So under the cap, the intermediate (O2), MSM (O4)
and shift (O5) limit rows and both E-value rows license nothing at the configurations they were
measured on. Only O1 and O3 survive.

The new sentence is also false for E3 and E4. It says "no study covers the estimate's own
interval here". But the E-value rows' own sentences say that the study measured exactly that
interval: "The risk-ratio interval behind this limit covered at the nominal level"
(`_interpretation.py:1539-1541`, `:1569-1572`).

The plan lists none of the consequences:

- `tests/unit/test_evalue_part_g.py:785-802` (`test_a_registered_row_licenses_exactly_its_configuration`)
  patches a covering row for each part G configuration and asserts licensed. Its CDE, stratum
  and survival fixtures are not run here, but they are the configurations that read experimental
  above.
- `docs/examples/msm-projections.ipynb:1215` tells readers the study checks the MSM bound's limits.
- The `ovb-limit-coverage` and `evalue-limit-coverage` method-evidence pages, the
  `validation-methods.md` limits paragraphs, and the 0.1.6 release notes (`:148`, `:165`)
  describe licensed rows that would then license nothing.

This is a shipped-behaviour change that nobody has reviewed, and it is set off by a fix scoped to
(n2).

Remediation. Scope `cap_by_estimate` to readings whose features include `learned_rule` or
`optimal_rule`, which are the rows this plan adds. Leave the shipped `ovb_limit` and
`evalue_limit` rows unchanged, and narrow W17 (d) to the new rows. Keep a deliberate-mutation
control showing that a shipped row (for example O2) still licenses, so the scoping is pinned.
Route the general question (open question 8) to X82 with the table above as its evidence. If X82
adopts a general rule, it must first decide whether a limit study that measured the estimate's
interval itself (the E-value rows) counts as evidence for that interval. The sentence must not
say that no study covers it.

### 2. minor: the natural-course benchmark's upper bracket is not a bracket

Evidence. 2.9 (`:531`, `:551-552`) reuses $\lambda_{\rm hi} = \max_{i,a}\hat r_a\hat g_s(a)$ and says
$F(\lambda_{\rm hi}) \le 0$ "when positivity bounds $\nu^2_{s,d} - 1$ away from 0". For the value
and for a known $K$, every $c_a \le 0$ gives $F \le 0$. For the natural course,
$F = E[\max_a c_a] + \lambda - 1$, and $\lambda_{\rm hi} - 1 \ge 0$ because $r_a g_s(a) \ge 1$ by Jensen.
So $F(\lambda_{\rm hi})$ is usually positive. Take one cell with $g_s = (0.5, 0.5)$ and
$r = (2.2, 2.2)$. Then $\lambda_{\rm hi} = 1.1$ and $\lambda^\star = 1.2/1 = 1.2$, so
$F(\lambda_{\rm hi}) = 0.1 > 0$. `ncbracket.py`:

```
laws 2000 F(lambda_hi) > 0 in 1941 | worst lambda*/lambda_hi 3.979
```

Bisection on $F > \epsilon$ would then return $\lambda_{\rm hi}$, understating $\text{gain}_D$. W13's
brute-force comparison would catch this. But W13's mutation (i) (`:804-806`) is identified by
the same symptom, "returns the upper bracket $\lambda_{\rm hi}$", so the two failures cannot be
told apart.

Remediation. For the natural course, use
$\lambda_{\rm hi}^{\rm nc} = (\lambda_{\rm hi}m - 1)/(m - 1)$ with $m = P_n[1/\max_a\hat g_s(a \mid W_{-j})] > 1$.
It is valid because $E r_d \le \lambda_{\rm hi}E[1/g_s(d)]$ and $(\lambda_{\rm hi}x - 1)/(x - 1)$
decreases in $x \ge m$. `ncbracket.py` gives `F(hi) > 0 in 0 of 2000`. Refuse the benchmark when
$m \le 1$. Restate mutation (i)'s symptom as a mismatch with the brute-force enumeration, not
the bracket value.

### 3. nit: the fold term's limit mechanism

`:375-376` ends with "means of the fixed function $\varphi(d_1, g_0)$", while C3ν (`:341-343`) now
allows a limit $g \ne g_0$. C4ν forces $\hat g_v \to g_0$ anyway, so the generality buys nothing
here. Write $\varphi(d_1, g)$ and add that C4ν makes $g = g_0$.

## Answer to open question 8 (should the cap reach other sensitivity limits?)

No, not in (n2), and not even for the shipped OVB and E-value rows (finding 1). The other limit
paths are `msm_bound_limit` (`marginal.py:1392`) and `missingness_tilt_interval`
(`missingness.py:671`). Before any general rule, the owner (X82) should measure, row by row,
whether each shipped limit row's estimate reads supported at its covered configuration, as the
tables above do. It should also decide how a limit study that measured the estimate's interval
counts. The general rule is sound as a principle: at zero strength the limits are the CI. But
applied blind, it withdraws direct evidence.
