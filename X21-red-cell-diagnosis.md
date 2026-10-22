# X21 red-cell diagnosis (adaptive-iptw run at bc68e3e5)

Status: diagnosis complete. 26 of 123 rows are red, and every red row is a positive row. Every
control behaved. Probes and outputs: `/tmp/claude-0/x21/diag2` (this session) and
`/tmp/claude-0/x21/diag` (the killed session, re-verified here). Every probe reuses the study's
own draws (`adaptive_iptw_properties._draw` / `_sample_seed`), and each "declared" probe
reproduces the committed row to the third decimal, so the comparisons are paired on the
declared samples.

## Verdict

| group | rows | class | cause | fix |
| --- | --- | --- | --- | --- |
| G1 WT estimated bias | `ey1__weighted`, `ate__weighted` | **a** (+ b) | pooled reduced design leaks fold-k data into fold k's `Qr` | fold-wise reduced design (F1) |
| G2 WT known calibration | `ate__known_weighted`, `ey1__known_weighted` (SE ratio 0.94) | **a** | same leak, through the tilted designs; a **shipped interval** under-states its SE | F1 |
| G3 CN natural course | `ey_obs__natural_course`, `par__natural_course`, `targeting_necessity/cn_ey_obs` | **a** | same | F1 |
| G4 MA cross-fitted | `ey0__`, `ey1__missing_treatment_crossfit` | **a** | same | F1 |
| G5 law M | `ate_medium__three_arm`, `ey_medium__three_arm`, four `__rate_reduced` rows | **a** | same; `ShrunkMultinomial` is not involved | F1 |
| G6 law P rate, ladder, necessity | `ey0__rate`, `ate__rate`, `root_n_points/n_500`, `n_1500`, `targeting_necessity/p_ate`, `p_ey0` | **a** (part) then **c** | same leak adds 0.04 to 0.07 SD; the rest is the predicted second-order `b` plus chance | F1, then the declared bias reading |
| G7 C l3 | `ey_low__composite_l3` | **c** | draw-specific: the in-sample saturated fit on the same draws gives the same value | none; owner row (see the reading caveat) |
| G8 CL known calibration | `ey0__known_clustered` (1.030, CI [0.990, 1.072], coverage 0.953) | **c** | finite-sample; no cross-fit effect | none; owner row |
| G9 flexible | `ey0__`, `ey1__`, `ate__flexible` | pre-routed | declared before the run | none |

A fresh declaration and a full rerun are needed. F1 changes the estimator, and it moves every
cross-fitted cell.

## The common cause (G1 to G6)

`AdaptiveIPTW._solve_key` (`src/cleverly/estimators/iptw.py:1161-1248`) fits the reduced
regression through `_reduced_column(..., training=None, ...)` (`iptw.py:1188-1203`). That is the
pooled construction: fold k's `Qr_k` is fitted on the rows of the folds j != k, each at its own
design `g*_j(W)`. Each `g_{-j}` was fitted on data that include fold k, and each tilt
`g*_j = expit(logit g_j + eps H_j)` carries `H_j = Qr_j / g_j`, where `Qr_j` read fold k's
outcomes. So fold k's treatment and outcome values enter `Qr_k` through the training designs.
This is term [B] of `docs/technical-reference/dr-tmle/targeting.md` ("Reduced-regression
cross-fitting"), which `docs/technical-reference/adaptive-iptw.md:121,129-133` (S5) inherits as
open.

A learner that reads the position of a design value inside a cell (any smooth basis, such as
`DesignBasisGLM`'s polynomial in `logit g`) turns that leak into a bias. On a finite law the leak
is large, because the cap in `DesignBasisGLM.fit` (`tests/studies/adaptive_iptw_laws.py:277-278`)
counts the pooled design values. Under 10 folds a 3-cell mechanism has 27 to 30 values, so the
degree is the declared 3, not 2, and the fit is not the saturated cell regression that the design
test assumed (`tests/unit/test_adaptive_iptw_study_design.py:838`, "The degree caps at distinct -
1, which is the saturated regression", true only in sample). On continuous laws (P, M) the same
leak is smaller but present.

Evidence that this, and nothing else, is the cause:

| check | command / file | result |
| --- | --- | --- |
| reproduce WT estimated | `mc.py wt_known wt_estimated 0 400 wt_est_count.csv declared,count` | declared ey1 0.398, ate 0.347 (committed 0.398, 0.347) |
| in sample, same draws | `diag/wt_mc_2000.summary` | ey1 0.019, ate 0.010 (R = 2,000) |
| order of the term | `mc.py ... 8000 400`, `... 32000 200` (`wt_scaling.summary`) | ey1 std bias 0.39 (n = 2,000), 0.22 (8,000), 0.04 ± 0.18 (32,000): `O(1/n)` bias, so the point is consistent, but the term is 0.4 SD at the declared n |
| fixed `g` removes it (P) | `diag/p_mc.py 600 p_rate.csv` (`p_paired.summary`) | paired cf − in-sample, ate: +0.074 ± 0.004 SD with the fitted rate learner; −0.012 ± 0.001 with the fixed limit learner |
| fixed `g` removes it (M) | `m_mc.py 400 m_correct.csv m_correct ...` (`m_paired.summary`, `m_correct.summary`) | paired cf − in-sample: ey[medium] +0.150, ey[high] −0.139, ate[medium vs high] +0.215 (± 0.015); `cf_known` and `is_known` agree (ate[medium] −0.020, −0.024) |
| `m_rate` the same | `m_rate.summary` | cf reproduces all four reds (−0.132, 0.129, −0.122, 0.171); in sample −0.065, −0.023, 0.016, −0.026; paired offsets equal law M `correct` |
| CN in sample, same draws | `mc.py cn cn 0 400 cn_is.csv is_declared` | ey_obs 0.002, par −0.025 (cf: −0.202, −0.124) |
| cell-saturated learner | `countsat.py` (cut at the k − 1 largest gaps, k from the laws table) | WT est ey1 0.058, ate 0.043; WT known SE ratio 1.002 [0.965, 1.043], 0.986 [0.950, 1.028]; MA ey0 −0.066, ey1 −0.057. CN stays red (−0.155, −0.144): its cells are not separable from the pooled design (`count_survey.log`, min cut score 1.04; MA arm 1 cells interleave, `chunk_survey.log`) |

An independent numpy reference (`foldref.py`, `foldref_p.py`, `foldref_cn.py`) implements both
constructions with the study's `DesignBasisGLM(DEGREE[law])` unchanged. Its pooled branch
reproduces each shipped symptom. Its fold-wise branch fits `Qr_k` on fold k's training rows at
fold k's own mechanism `g*_k(W)`, so `Qr_k` is a function of training data alone:

| law, key (draws, R) | pooled (reference) | fold-wise | shipped row |
| --- | --- | --- | --- |
| WT est ey1, ate (wt_known, 400) | 0.426, 0.372 | **0.053, 0.039** | 0.398, 0.347 |
| WT known ey1, ate SE ratio (2,000) | 0.939 [0.905, 0.979], 0.941 [0.908, 0.983] | **1.002 [0.966, 1.044], 0.986 [0.952, 1.026]** | 0.942, 0.941 |
| CN ey_obs (cn, 400) | −0.208 | **−0.019** | −0.202 |
| P rate ate, ey0 (p_rate, 600) | 0.198, −0.169 | 0.154, −0.141 (paired −0.044 ± 0.002) | 0.201, −0.169 |

Mean rounds fall as well (WT known 12.6 to 3.6; WT est 6.1 to 2.7). Commands:
`foldref.py 400 2000 foldref_400.csv`, `foldref.py 2000 2000 foldref_known_2000.csv known`,
`foldref_cn.py 400 foldref_cn_400.csv`, `foldref_p.py 600 foldref_p_600.csv`.

### Why class (a)

The construction is the estimator's. It is not a study learner choice, because the leak appears
with a fixed-basis GLM on a continuous law (P, M), where no learner swap applies. It is avoidable
at no asymptotic cost. G2 shows a user-facing consequence: S5 ships the known-mechanism interval
under `cross_fit=True`, and that interval reads 6% narrow on law WT. The (b) part is the design
test: its population engine predicts `b` at the in-sample fixed point, so it cannot see the term.

### F1: the fix

1. `iptw.py:1161-1248`, `_solve_key`, cross-fitted path only. Carry the mechanism as a `(K, n)`
   slab `G`, where `G[k]` is fold k's mechanism model at every row. Get it through
   `cleverly.estimators._nuisance.cross_fit_companion` (`_nuisance.py:938`) with the full design as
   the companion design. For the composite route, build the fold-k composite from fold k's factor
   models the same way.
2. `iptw.py:1184-1203`, the `fit` closure. For each fold k, fit the learner on rows with
   `fold != k` and `fit_mask`, at design `G[k, rows]`, and predict at `G[k]`. Set
   `H[k] = Qr_k(G[k]) / G[k]`.
3. `iptw.py:1219-1230`, the loop. Score, scale and `solve_bounded_mechanism` read each row at its
   own fold, `G[fold_i, i]` and `H[fold_i, i]` (one pooled `eps` per key, as now). Tilt the whole
   slab, `G <- clip(expit(logit G + eps H))`. The returned `mechanism` and `regression` are the
   own-fold entries. The in-sample path does not change.
4. Witness and mutation: perturb fold k's `A` and `Y`. `Qr_k` at fold k's rows must not change
   (exact). A mutation that restores the pooled design fails it. Keep the WT-known SE ratio as the
   regression check. Rerun the W17 and companion tests.
5. Docs: `adaptive-iptw.md:121` and `:129-133`. The reduced regression becomes fold-wise, and
   term [B] is identically zero for it. The tilt stays pooled. Condition (S) is no longer needed
   for the reduced regression. `DesignBasisGLM`'s docstring (`adaptive_iptw_laws.py:249-255`)
   and the design-test comment (`test_adaptive_iptw_study_design.py:838`) become true per fold.
6. The study learners do not change. The plan's saturated-basis intent holds per fold, because
   `G[k]` takes exactly the law's distinct values on the training rows (before and after each
   tilt, which is a function of the cell).
7. Plan: X21 S5 and 1.2 change from the pooled DR-TMLE `qr` family to a fold-wise reduced
   regression. Record this in the fresh declaration commit with this file as the reason.

DR-TMLE ships the same pooled default. That is out of this diagnosis's scope, but the measured
term here contradicts the "at or below what a redrawn fold split moves" sentence in
`dr-tmle/targeting.md`. Open a follow-up row for it.

Rejected alternatives:

| option | why not |
| --- | --- |
| `AnchorSaturated` (labels each value by the nearest **true** cell logit) | uses the law's mechanism values, so it is oracle substitution. It also mislabels WT draws (a cell near logit 0.65 falls between anchors 0.405 and 0.847) |
| `CountSaturated` (cell count only, gap cuts) | removes G1, G2 and G4, but not G3. It does not help P or M |
| route the rows to reporting with a re-predicted `b` | moves a defect to an owner row, which the red-cell rule forbids |

## The groups

**G1, G2 (WT).** Above. The capped fits do not cause G2. With the declared learner 14 of 2,000
known-g fits hit `max_iter = 100` (`diag/wt_mc_2000.csv`). The SE ratio without them is 0.941.
With F1 the mean round count is 3.6 and no fit hits the cap.

**G3 (CN).** Above. The response mechanism has 6 cells × 9 training folds of out-of-fold values,
and the tilts widen each cluster (`dbg2.py cn cn 3,6 0`: a cell spans 1.42 to 1.73 in logit). No
data-only cell grouping is reliable there. F1 needs none.

**G4 (MA, n = 7,000).** The count learner removes it on the same draws (`ma_count.summary`). F1 is
predicted to remove it. Verify in the rerun.

**G5 (law M).** The paired cross-fit offset is the same with the correct multinomial and with
`ShrunkMultinomial(2.0)`, and it vanishes with the known mechanism under cross-fitting. The new
learner is not the cause. F1 is predicted to remove it. Verify in the rerun.

**G6 (law P rate, ladder, necessity).** The necessity targeted rows read the same estimates as the
bias rows. The fitted mechanism adds +0.074 SD (ate) over the in-sample fit. The fixed limit
learner gives 0.118 cross-fitted and 0.130 in sample, inside the MC interval of the design
`b = 0.086`. The fold-wise reference removes 0.044 of the 0.074. After F1, the ate row reads
0.154 [0.048, 0.259] on these draws. That interval contains `b`, so the declared bias reading
applies, and the row is finite-sample unless the rerun shows otherwise. The ladder rungs (0.21,
0.22, 0.14 against `b` 0.126, 0.099, 0.080) show the same offset. Re-read them after the rerun.

**G7 (C l3 `ey_low`).** The mechanisms are the law's oracle factors, so the fold values coincide
at round 0. In sample on the same 400 draws: −0.151 [−0.280, −0.022] (`cl3_is.summary`). On draws
400 to 1,199: declared −0.030, count −0.011, in sample −0.012 (`cl3_more.summary`). The draws set
the value. The declared learner adds only about −0.02. That is the G1 leak, and F1 removes it.
Reading caveat: `RED_READING["bias"]` needs the interval to contain `b = 0`, and on the declared
draws it does not. The fresh run reuses the seeds, so expect this row red again at about −0.15.
The diagnosis finds no defect. The orchestrator must decide whether the owner row stands under a
reading that this case does not meet. Do not change seeds or `R`.

**G8 (CL known `ey0`).** Cross-fitted 1.031 [0.993, 1.075] and in sample 1.027 [0.987, 1.069] on
the same 2,000 draws (`cl_known_boot.summary`). Cross-fitting has no effect. Coverage is 0.953.
The sibling rows read 0.978 and 0.984. All three conditions of the calibration reading hold, so
this is a finite-sample red. Owner row.

**G9 (flexible).** `PRE_ROUTED_GROUPS["bias/flexible"]`
(`tests/studies/canonical_adaptive_iptw.py:924-929`), from X21-plan 3.5 (line 1248), is in the
manifest through `CONFIGURATION`. Its declared reading applies.

## Convergence (`max_iter`)

The estimator records the cap and reports it. `_warn_on_cap` (`iptw.py:1358-1371`) issues a
`ConvergenceWarning`. `_fluctuation` (`iptw.py:1666-1678`) sets `converged=False` and
`failure="max_iter_reached"`, and the score check reports the score. The estimator does not need
to refuse. The study cannot see the cap: `adaptive_iptw_properties.py:270-271` ignores all
warnings, and no artifact records `n_iter` or `converged`. With the declared learner, 0.7% of WT
known fits and 1.6% of C l3 fits hit the cap. With F1 or in sample, none do. These capped fits do
not drive any red row. Add `n_iter` and `converged` to `property-replicates.parquet`, and count a
capped fit in `fit-exits.csv`, before the fresh declaration.

## Rerun

1. Implement F1 with its witness and mutation, then run the fast suite and `nox -s docs`.
2. Add the convergence columns. Make the fresh declaration commit and cite this file.
3. Run the full study. Expected: G1 to G5 green, apart from chance. G6 green, or red with an
   interval that contains `b`. G7 likely red, and it needs the orchestrator's reading decision.
   G8 is an owner row unless it passes. G9 stays pre-routed.
