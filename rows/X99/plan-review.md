# X99 plan review (rev 1)

**Verdict: amend then implement.**

Read: plan rev 1, `rows/X99/plan.md` and `rows/X99/design_numbers.py` at plans `df87ebab` (the merge
of #1056; its tree is identical to `877b6608`, `git diff 877b6608 df87ebab` is empty). Code at
cleverly-tmle `0950da67`. Sources checked against `rows/X99/sources.md` and
`rows/X99/sources-local.md`.

Counts: **0 blockers, 5 majors, 12 minors, 4 nits.**

The estimand, the two-cell decoupling, the boxed influence curve, the remainder and the
linear-remainder verdict all hold. The majors are in the cross-fitted construction of the two
stages, the evidence for the pre-node part, `markov_order` in stage B, and one study cell that
cannot run.

## Verified plan claims

| claim | verdict |
| --- | --- |
| Design numbers: P $\beta_2 = (0.2144, -0.0247, 0.0631)$, at $w=1$ $(0.1912, -0.027, 0.0757)$, $\beta_1 = (0.0903, -0.0038)$ | reproduced (command 1) |
| SE ratio with the later-node terms dropped is 0.10-0.11 (P) | reproduced: 0.107, 0.104, 0.103 (P); 0.103, 0.104, 0.097 (Q) |
| Q complete-case bias $(-0.036, 0.004, 0.028)$, i.e. $(-0.64, 0.06, 0.44)$ SD at $n=4000$ | reproduced |
| Gateaux check of the boxed curve on law Q: 212 support points, largest gap $5.7\times10^{-14}$ | reproduced. The script runs in 2.6 s, not about two minutes |
| Two-cell decoupling (identity link, same $\varphi$, same $w$) gives $\beta_a = \mathrm{Proj}_w\gamma_t(\cdot,a)$ for any number of levels and any reference | holds. The $\alpha$ normal equation minus the sum of the $\beta_a$ equations gives the reference projection. It also holds for the empirical normal equations, because every cell is projected on the same rows with the same weights (`longitudinal/msm.py:960-978`, `solve_projection`) |
| The $\beta_a$ block of the shipped curve is $M^{-1}w\varphi(B_a - B_r)$ | holds: $c = [[2M, M],[M, M]]$, and $c^{-1}$'s $\beta$ row acting on $(\varphi(B_r+B_a), \varphi B_a)$ gives $M^{-1}\varphi(B_a - B_r)$ (`longitudinal/msm.py:1006-1057`) |
| The shipped outcome regressions leave out earlier treatments | verified: the outcome sequence uses `covariate_history` (`data.py:3210-3225`, `sequential.py:3416`); `history_design` says so in its docstring (`data.py:3507-3530`); the call site is pinned in `tests/unit/test_sequential_design.py:3-20` |
| The sub-panel regressions condition on all of $H_t$ | holds for stage A: the sub-panel baseline is $H_t$ and `covariate_history` always holds the baseline, with or without `markov_order` (`data.py:3223`). It does not hold for stage B under `markov_order` (M4) |
| The MSM design is evaluated once, on the frame of the baseline, and the cells share the rows | verified (`longitudinal/msm.py:351-417`) |
| Pooled pass: one stacked fluctuation per node, loss weight = observation weight × $h$ × cumulative inverse probability, design $\varphi$ | verified (`longitudinal/msm.py:655-735`) |
| `StructuralNestedMean` reference = first level; features read baseline, covariates through $t$, treatments before $t$ | verified (`structural.py:385-388`, `:411-443`, `:517-526`) |
| Pinned-cell refusal is `CapabilityError(INVALID_DECLARATION)` | verified (`longitudinal/msm.py:676-693`), but it fires inside the pass (m10) |
| `check_projection_rank` text | verified (`msm.py:188-216`); it raises `DataError` (m10) |
| `Mechanism` has out-of-fold censoring at the observed history | verified: `censoring_observed`, `competing_observed`, `censoring_factor_observed` (`sequential.py:329-422`) |
| `_frozen_folds`, the frozen-split integrity check, `_folds` | verified (`estimator.py:5756`, `:9811-9833`, `:9864-9884`) |
| Calling `LTMLE.fit` inside another estimator has a precedent | verified (`structural.py:2785-2806`; it overrides `_folds`, not `_frozen_folds`) |
| G66 is the next free support-row id | verified: G65 is the highest id in `_support_rows.py` |
| Every other cited anchor (`data.py:1-60`, `:153-196`, `:2515`, `:3055`, `:3162`, `:3457-3475`; `regimen.py:2060-2072`, `:2611-2624`; `msm.py:556-645`; `known_mechanism.py:884`; `iterative.py:558`; `estimator.py:1038-1044`, `:1074-1083`, `:1409`, `:2199`; `structural.py:462-503`, `:558-562`, `:1525-1538`, `:2305`, `:2821-2832`; `_support.py:1625`, `:2537`; `_support_rows.py:5954`; `assessment.py:350-363`, `:668-760`; `test_plotting_result_matrix.py:79-90`, `:1069`; `_capability_sweep_support.py:3790`; docs `roadmap.md:76`, `:103`, `:277`, `:282`, `:1454-1477`; `msm-projections.md:114`, `:140-160`; `evidence.md:517`; `structural-dynamic-effects.md:9-15`, `:391-425`) | verified |
| Source locators of section 0 ([VJ], [LS], [HA1] eqs. (6), (8), (9), (10), pp. 9-15, 29; [P14] 2.3, 3.4, 3.5, 3.7, App. B; [ZLV] 2.2, Lemmas 1-2, Section 4 range 0.896-0.986; [PD]; [RHR] unread) | match the sources files. The [vdLG] line is 898, not 899 (n1) |
| Linear-remainder verdict: not of that form | passes the `guide/linear-remainder-audit.md` test. Every regression takes a generated outcome on observed history; $\hat\lambda$ and $\hat{\bar\pi}$ enter as loss weights and in the curve only. No H1 or H2 cell is needed |
| Remainder display (2.6) | the one-node case reduces to $E[(g_0/g_n - 1)(\bar Q_0 - \bar Q_n)]$; the sign and index are right |
| Pre-node stage solves the right score | yes: per component, $P_n w^{obs}(\bar C_s/\hat{\bar\pi}_s)(R^*_{s+1} - R^*_s) = 0$, the $s$-th term of $D_{pre}$. The first term is solved by taking the mean of $R^*_1$. $D_{pre}$ is linear, so solving each component of $F_n$ solves $D_{pre}(F_\beta)$. This is the standard monotone-coarsening TMLE (censoring only, treatment natural) |
| Calibration pass probability 0.9996 per row and family 0.98 at $R=4000$; 3,600 gives 0.94 | reproduced from the 1,600 anchor; it depends on the anchor (m12) |
| 49 calibration rows | the count is right (6+6+8+9+8+6+6), but 7 of them are joint Wald rows (m12) |
| C-V can fail | yes: exact node-2 bias $(-0.044, 0.001, 0.020)$, $(-0.95, 0.01, 0.37)$ SD at $n=4000$ (command 3) |

## Commands

1. `cp rows/X99/design_numbers.py /tmp/claude-0/x99review1/ && cd /tmp/claude-0/x99review1 && time .venv/bin/python design_numbers.py`

   ```text
   P beta2 [ 0.2144 -0.0247  0.0631] beta2 at w=1 [ 0.1912 -0.027   0.0757] beta1 [ 0.0903 -0.0038]
     IC sd [2.897 3.38  3.38 ] SE ratio with later-node terms dropped [0.107 0.104 0.103]
   Q beta2 [ 0.2144 -0.0247  0.0631] beta2 at w=1 [ 0.1912 -0.027   0.0757] beta1 [ 0.0903 -0.0038]
     IC sd [3.499 3.996 4.012] SE ratio with later-node terms dropped [0.103 0.104 0.097]
     complete-case bias [-0.0355  0.0035  0.028 ] bias/SD n=4000 [-0.64  0.06  0.44]
   Gateaux check on law Q: 212 support points, max abs gap 5.684341886080802e-14
   real 0m2.582s
   ```

2. Pass probability, model $P = 2\Phi(0.07\sqrt R/s - z_{0.995}) - 1$ with $s$ fitted to one guide
   anchor (`python -c` with scipy):

   ```text
   anchor 0.80 at 1600 (s=0.726): R=3600 0.99867 family49 0.937 | R=4000 0.99957 family49 0.979
   anchor 0.95 at 2400 (s=0.756): R=3600 0.99711 family49 0.868 | R=4000 0.99896 family49 0.950 | R=4400 0.99964 family49 0.982
   ```

3. C-V exact bias. A script importing `design_numbers` computes the node-$s$ regressions on
   $(L_2, A_1)$ and later covariates without $W$, under law P's observed law, then the $w$-weighted
   projection:

   ```text
   C-V node2 bias [-0.0436  0.0007  0.0196] bias/SD at n=4000 [-0.95  0.01  0.37]
   ```

## Findings

### M1 (major). Stage A's observation weight carries the estimated $1/\hat{\bar\pi}_{t-1}$ into every learner, which breaks the cross-fitting argument

**Evidence.** Section 2.5 step 3 sets the sub-panel's observation weights to
$\omega = w^{obs}/\hat{\bar\pi}_{t-1}$, with $\hat{\bar\pi}$ out of fold. The shipped pass hands
`data.weights` to every nuisance learner, not only to the fluctuation: for example
`sequential.py:1899`, `:1938`, `:1965`, `:2710`, `:2737`, `:2772`, `:2800`, `:3051`, `:3091`.
Above one fold, the stage-A learners of fold $k$ are then trained with weights whose $\hat\pi$ was
fitted on data that include fold $k$'s held-out rows. Section 2.6 rests the
$(P_n - P_0)$ term on "each fold's initial fit is fixed given its training rows", and that no
longer holds. The weights are also unnecessary there: under (I2), $E[\cdot \mid H_s, \dots]$ among
$\bar C_{t-1} = 1$ needs no IPCW weight, so they only add variance. Replacing the observation
weights also changes what `weights_type` and `weight_spec` describe in the sub-panel.

**Remediation.** Keep the sub-panel's observation weights at $w^{obs}$. Carry
$1/\hat{\bar\pi}_{t-1}$ only where the EIF needs it: in the stage-A fluctuation loss weight, as a
fixed prefix factor on the cumulative mechanism of every cell (or as a known sub-node-0 retention
factor), and in the assembled curve. Add a fold-purity test: perturbing the outcomes of fold $k$'s
held-out rows leaves fold $k$'s stage-A initial predictions unchanged.

### M2 (major). Stage B's cross-fitted initial regressions are not the [DWHS] construction the plan cites

**Evidence.** Section 2.5, stage B, says to "regress $R^*_{s+1}$ ... (out of fold above one fold,
by the shipped `untargeted` pattern)". The shipped pattern (`longitudinal/msm.py:40-48`,
`:788-803`) runs each fold's untargeted recursion on its training rows from that fold's own
models. The stitched out-of-fold values only seed the pooled targeting pass; they are never the
outcome of a fold's training regression. If $R^*_{s+1}$ (for $s = t-1$, $F_n = w\varphi\hat\gamma^*$
from stage A's stitched, targeted fit) is used as the training outcome of fold $k$, then fold $k$'s
regression depends on fold $k$'s held-out data through the other folds' models. Neither
`PrefixFit` nor the `cell_terms` refactor (sections 3.2 and 3.4) exposes the per-fold untargeted
node-$t$ values that the DWHS form needs. No study cell runs stage B with learned nuisances: N has
no censoring, and Q-cf uses saturated GLMs. B13 checks only that stage B's pooled score is solved
on all rows.

**Remediation.** Specify stage B as an extension of the fold recursion. In each fold $k$, form
$F^{(k)} = (w\varphi(\bar Q^{(k)a}_t - \bar Q^{(k)r}_t), \mathrm{vech}(w\varphi\varphi^\top))$ from
fold $k$'s untargeted stage-A models on its training rows. Regress it down through $s = t-1..1$ on
those rows, predict the held-out rows, and stitch. Then run the pooled targeting from
$R^*_t = F_n$, the targeted stage-A value. Expose the per-fold node-$t$ values from the stage-A
recursion. Add a B13 fold-purity test for stage B, and give the learned-law cell pre-node
censoring (N with informative $C_1$, or a separate Q-sl cell) so that the cross-fitted stage B has
study evidence.

### M3 (major). Nothing can fail on the pre-node double robustness or on the loss weights of either stage when there is censoring before $t$

**Evidence.** On an exact law with oracle nuisances every fluctuation solves at $\varepsilon = 0$
whatever its loss weight, so B1, B2 and B8 cannot see a loss-weight error. Two examples: stage A
omitting the $1/\hat{\bar\pi}_{t-1}$ factor, and stage B using $\bar\pi_{s-1}$ in its loss rather
than in the curve. M11 mutates only the curve. Two places could see these errors, and neither
does:

- B11's single-wrong checks run on P, which has no censoring before the declared nodes (law table,
  section 5.2).
- The robustness cells D-Q and D-g are also on P.

Section 2.5 argues for stage B by its double robustness ("Why stage B rather than IPCW alone"),
and the docs will state it. Yet no test or cell has $\hat\pi_{<t}$ wrong with $R$ right, or $R$
wrong with $\hat\pi_{<t}$ right.

**Remediation.** Extend B11 on Q with both pre-node branches, each exact to 1e-9: (i) a wrong
pre-node censoring model (for example, main terms without $A_1$) with the stage-B regressions
saturated; (ii) wrong stage-B regressions with $\pi$ right. Add mutations that these must catch:
M14, stage A's loss weight without $1/\hat{\bar\pi}_{t-1}$, under a wrong initial $\bar Q$ on Q;
and M15, stage B's loss weight at $\bar\pi_{s-1}$. Add a study robustness cell D-$\pi$ on Q (wrong
$\hat\pi_{<t}$, saturated $\bar Q$ and $R$; bias within $\pm 0.10$ SD) beside D-Q and D-g.

### M4 (major). Under `markov_order`, stage B regresses on the windowed mechanism design, which drops columns its own target reads

**Evidence.** Stage B regresses on `history_design(s, include_current=True)` (section 2.5). Under
`markov_order` $k$ that design holds only $W, L_{s-k}..L_s$ and the windowed arms (`data.py:3537-3540`,
`:3541-3547`). The target $F(H_t)$ reads any covariate through $t$ and any treatment before $t$
(`structural.py:411-443`), so $E[F(H_t) \mid H_s, A_s]$ depends on early columns whatever the
Markov restriction says about the law. The regression is then misspecified by construction.
Stage B's double robustness keeps the point consistent when $\hat\pi$ is right, but efficiency is
lost, and the plug-in curve variance is no longer justified for a data-adaptive $\hat\pi$. The
shipped outcome sequence avoids this because it uses the unwindowed `covariate_history`
(`data.py:3223`, `sequential.py:3416`). Law Mk has $K = 3$, so at $t \le 3$ the window still holds
everything and B1 cannot see it.

**Remediation.** Make the stage-B design $W, L_1..L_s$ plus every treatment block $A_1..A_s$,
whatever `markov_order` says. That is `history_design` without the window, which `from_node`
builds already. Add a $K = 4$ Markov law, or a mutation on the existing one, in which a node-4
feature reads $L_1$ with censoring at nodes 1-3, and require B1 to fail under the windowed design.

### M5 (major). The SNM-P study cell and B10's law-P clause cannot run: `StructuralNestedMean` refuses censored data, and law P is censored

**Evidence.** `structural.py:1645-1646` raises the censoring refusal when
`data.censoring_names or data.has_censoring`. Law P censors at nodes 2 and 3 (plan table 5.2;
`design_numbers.make(cens=True)`, lines 17 and 21). SNM-P ("`StructuralNestedMean` on the P-cf
draws") and B10's "on P they differ by the law module's closed form" therefore fit a refused
configuration. The plan itself says "S ... no censoring (SNM refuses censoring)".

**Remediation.** Use a censoring-free twin P0 (`make(cens=False)`) for SNM-P and for B10's P
clause. Compute its truth and SNM limit in the law module. Draw SNM-P from its own seed stream with
a paired `BlipProjection` fit on the same P0 draws. At the last node, compare the B10
$w = g_K(1-g_K)$ identity against the law-module limit only, on P0.

### m6 (minor). B3's node-1 witness is below the plan's own floor

`design_numbers.py` gives $\beta_1 = (0.0903, -0.0038)$ (command 1). B3 requires every feature
coefficient to be at least 0.02 in magnitude and names "node 1 $W$". Strengthen the node-1 effect
modification by $W$ in law P (for example a $W A_1$ term in $Y$), or justify a lower floor with the
mutation size it must exceed.

### m7 (minor). The horizon structure of the design on a curve outcome is not stated

A longitudinal cell is (regimen, horizon), and the shipped design is pooled across horizons
(`longitudinal/msm.py:25-31`, "the horizon is inside the design"). Unless the design is $\varphi \otimes 1\{\text{horizon}\}$, with
$\alpha$ and $\beta$ blocks per horizon, the coefficients pool horizons, and the per-horizon names
of section 3.3 are wrong. Say this in sections 2.2 and 2.5, and run B1 on V at two horizons.

### m8 (minor). The frame the weight callable reads is unspecified

`history_frame(t)` omits earlier treatments (`data.py:3314-3327`); `policy_names(t)` adds them
(`:3332-3343`). Name the frame. $H_t$ is `policy_frame(t)` without $A_t$. Test that a weight
reading $A_1$ works, and that no column of $A_t$ or later is present. The "signature takes a level"
refusal is then redundant with the API and can be dropped or kept as a guard.

### m9 (minor). The complete-case control M9 / C-pre is ambiguous

The predicted bias of $-0.64$ SD is for the *unweighted* law of $H_2$ among $C_1 = 1$
(`design_numbers.beta2(cond_c1=True)`). A "sub-panel mean" taken with stage A's $\omega$ weights is
the IPCW estimate. With saturated $\hat\pi$ it is consistent, so the must-fail control would pass.
State that M9 uses $w^{obs}$ only, without $1/\hat\pi$, for both $b_n$ and $M_n$.

### m10 (minor). Two refusal claims do not match the code

Section 1.2 says every refusal is a `CapabilityError` that fires before any learner, and B16 pins
that. Two do not:

- The rank refusal is a `DataError` (`msm.py:203-216`).
- The pinned-cell refusal is raised inside the backward pass after later-node learners have run
  (`longitudinal/msm.py:665-693`).

Either wrap the rank error into `CapabilityError(INVALID_DECLARATION)` with the shipped text, or
state its type. Exempt the pinned-cell refusal from "before any learner" in B16.

### m11 (minor). The "bit for bit" equalities in B8 and B9 will not hold

`BlipProjection` computes $M_n^{-1}b_n$ ($p \times p$). The shipped fit solves the
$2p$-dimensional system (`solve_projection`, `longitudinal/msm.py:971-978`). They agree
algebraically but not in floating point. Use a named tolerance, per `guide/studies.md` Design rules
("never use atol=0"). Alternatively, read node 1 from the shipped `MSMRegimenFit` if bitwise
identity is wanted.

### m12 (minor). The family pass probability depends on the anchor, and the joint Wald rows have no SE ratio

From the 2,400 anchor the per-row figure is 0.99896 and the 49-row family is 0.950 at
$R = 4000$, not 0.98 (command 2). Seven of the 49 rows are joint Wald rows, which are read by size,
not by an SE-ratio interval. State the joint-Wald rule and its pass probability at $R = 4000$. The
design-test gate (raise $R$ if the pilot family is below 0.95) stays; quote the range rather than
0.98.

### m13 (minor). The support key leaves out the `missing` axis

`structural_key` sets `missing=("complete",)` (`_support.py:1672`). `BlipProjection` admits
censoring, so its key must set the longitudinal `missing` value (complete or censored) and the
`outcome` axis, as the LTMLE key does. Drop `pre_node_censoring` from `family`, or keep it beside
`missing` with a stated reason.

### m14 (minor). The docs list is incomplete

These pages also need the class or the family:

- `docs/api/object-index.rst:120-121` (the new classes beside `StructuralNestedMean`);
- `docs/technical-reference/validation-methods.md:705` (the operation × family table needs a
  `blip` column);
- `docs/technical-reference/inference.md:832` (the estimators with simultaneous bands);
- `docs/technical-reference/nuisance-learners.md:50` (the role of `pseudo_learner` in stage B).

The `_influence` docstring cites "Petersen et al. (2014), Appendix B, Corollary 1"
(`longitudinal/msm.py:1027`), so the Appendix B index note belongs there too. Run
`tests.docs_impact` as the handoff requires.

### m15 (minor). The redirected plot refusals have no reason code

Section 6 refuses overlap, weights, learners and calibration with a `ValueError`. Check 7 needs a
code and text. Use `CapabilityError(API_REDIRECTION)` with the `node_fit(t)` alternative, as the
SNM matrix entries do (`test_plotting_result_matrix.py:1066-1075`).

### m16 (minor). Property 2 overstates, and leaves out two dependencies

"A different mechanism before $t$ gives a different $\beta$" should read "can give". The page
should also state that $\beta$ depends on the law of the covariates before $t$ and, on a survival
outcome, on the at-risk set at $t$. That set depends on the treatment and the hazard before $t$.

### m17 (minor). On `eliminate=`, stage B's $\pi$ must be the product with the competing factor

`Mechanism` keeps both `censoring_observed` (the product) and `censoring_factor_observed` (censoring
alone) (`sequential.py:410-422`). Name the product for stage B, and add a B1 row on an eliminated
fit with an eliminated cause before $t$.

### n1 (nit). The [vdLG] locator is `docs/references.md:898`, not `:899`.

### n2 (nit). The script runs in about 3 s; the header says "about two minutes".

### n3 (nit). `tests/unit/test_comparator_pending.py:27` names "owner X99"

The string is synthetic, and no validator reads it (`red_cells.owner_ids` reads the owners
table). Change it to a live id when X99 leaves the roadmap.

### n4 (nit). B15's "equals `history_design(t)` column for column" holds only without `markov_order`

Compare against the unwindowed design.

## Check-by-check summary

1. Code claims: every cited anchor opened. All verified except m10 (error types) and the
   bit-for-bit claims (m11).
2. Theory: estimand, identification, EIF and remainder are right. The linear-remainder verdict
   passes. The interval rests on cross-fitting, which M1 and M2 must fix.
3. Sources: the locators match. No finding beyond n1.
4. Scope: the extensions are standard steps (re-indexing, linearity, indicator reduction, chain
   rule, stack, cluster). The refusals are explicit. No finding.
5. Tests: see M3 (loss weights at $\varepsilon = 0$), M4 and m6.
6. Studies: C-later (SE ratio 0.10, power about 1), C-pre (z about 20 and 14 at $R = 1000$) and
   C-V ($-0.95$ SD) can fail. Findings: M5 (SNM-P infeasible), M3 (no D-$\pi$), M2 (no learned
   stage B), m9, m12.
7. Plots and assessment: complete. Findings: m13 (key axis) and m15 (codes).
8. Docs: m14 and n3.
9. Open questions:
   1. Agree: no interval for $\alpha_t$.
   2. Agree: every decision node.
   3. Agree: `BlipProjection`.
   4. Agree: proceed without [RHR].
   5. Agree on $n = 4000$, but N needs pre-node censoring (M2).
   6. Agree: no public comparison method.
   7. Agree, see check 13.
10. Decoupling: exact for any number of levels and any reference, given one design, one weight
    and the same rows for every cell. The refusals cover the link, cell weights and an external
    `msm=`. The remaining ways it breaks are a pooled horizon design (m7) and an $A_t$-reading
    weight frame (m8).
11. Sub-panel: the regressions read all of $H_t$ (verified). Folds carry over by restriction. The
    observation weights do not carry over cleanly (M1). Clusters carry over through `subset`.
12. Pre-node stage: the derivation is right and the Gateaux check reproduces. It is a standard
    monotone-coarsening TMLE, and it solves the right score. Its cross-fit (M2), its witnesses
    (M3) and its design under `markov_order` (M4) need the amendments.
13. Survival, competing risks, repeated outcomes: the blip over those at risk at $t$ is well
    defined. The at-risk indicator is a known function of $H_t$ folded into $w$; with an absorbing
    event the blip is zero off the risk set anyway. It is a standard indicator reduction and
    should ship as planned, with m7, m16 and m17.
14. Dependence on the mechanism and the law of $H_t$: mostly accurate (m16).
15. Controls: both can fail at the given sizes, and the numbers reproduce (SE ratios 0.103-0.107;
    bias $-0.64$ and $+0.44$ SD). C-pre needs the specification of m9.

## Remediation (plan rev 2)

All 21 findings adopted; none rejected.

| finding | outcome | sections changed | note |
| --- | --- | --- | --- |
| M1 | adopted | 2.5 stage A, 2.6, 3.2, 4 (B13, M18) | learners keep $w^{obs}$; $\kappa = 1/\hat{\bar\pi}_{t-1}$ enters only the MSM projection weight, so only the fluctuation loss and the curve; fold-purity test |
| M2 | adopted | 2.5 stage B, 2.6, 3.2, 3.4, 4 (B13, M19), 5.2 (N) | fold-wise $F^{(k)}$ from untargeted fold models, regressed on training rows, held-out predictions stitched, then pooled targeting; `fold_first` exposed; law N gets informative $C_1$ |
| M3 | adopted | 2.5, 4 (B11, M14, M15), 5.3 (D-$\pi$, D-R), 5.4, 5.6 | both pre-node branches on Q exact to 1e-9; D-R added beside D-$\pi$ |
| M4 | adopted, witness modified | 2.5, 3.1, 4 (Mk4, B19, M16) | stage B unwindowed (`full_history_design`). B1 at a right $\pi$ cannot fail under the windowed design, because stage B is doubly robust in $(\pi, R)$; M16 therefore fails B2 at oracle nuisances and B1 under a wrong $\hat\pi_{<t}$ |
| M5 | adopted | 4 (B10), 5.2 (P0), 5.3 (SNM-P0), 5.4, 5.6 | censoring-free twin P0, own seeds, paired `BlipProjection` fits; last-node identity against the law-module limit on P0 |
| m6 | adopted | 5.2, 4 (B3) | $A_1(0.4 + 1.2W)$ in $Y$: node-1 $W$ coefficient 0.207 |
| m7 | adopted | 2.2, 2.5, 4 (B1 on V at two horizons) | design $\varphi \otimes 1\{\text{horizon}\}$ |
| m8 | adopted | 1.2, 3.3, 4 (B20) | frame `policy_frame(t)` without $A_t$; level-signature refusal dropped |
| m9 | adopted | 4 (B8), 5.3 (C-pre), 5.4 | $w^{obs}$ only for $b_n$ and $M_n$; bias $(-0.64, +0.59)$ SD |
| m10 | adopted | 1.2, 3.3, 4 (B16) | rank check pre-fit, `DataError` re-raised as `CapabilityError`; pinned-cell refusal exempt |
| m11 | adopted | 4 (B7, B8, B9) | named `REDUCTION_TOL` |
| m12 | adopted | 5.4 | R = 4,400; family 0.975-0.984 across anchors including the Wald size rule |
| m13 | adopted | 6 | `missing` by the LTMLE rule; `pre_node_censoring` moved to `options`, kept because it selects stage B, which `missing` does not say |
| m14 | adopted | 3.2, 7 | four pages, the `_influence` docstring, `tests.docs_impact` |
| m15 | adopted | 6 | `CapabilityError(API_REDIRECTION)` |
| m16 | adopted | 2.1 | "can give"; covariate law and at-risk set |
| m17 | adopted | 2.5, 3.3, 4 (El, B1, M17) | product factor `censoring_observed` |
| n1 | adopted | 0 | `:898` |
| n2 | adopted | front matter, `design_numbers.py` | about 3 s |
| n3 | adopted | 7 | |
| n4 | adopted | 4 (B15) | compared against `full_history_design(t)` |
