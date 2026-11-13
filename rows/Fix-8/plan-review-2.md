# Fix-8 plan review 2 (plan rev 2, plans commit 2b60d00)

**Verdict: amend then implement.** Blockers 0, majors 2, minors 2, nits 1. The amendments are
small and can land with the design tests; no re-plan is needed.

Code at cleverly-tmle `1136744`. Scratch runs are in `/tmp/claude-0/fix8-review/`, each in one
process with one BLAS thread, under 5 minutes:

- `r2_necessity_arm_pilot.py`, output `r2_nec.out`
- `r2_markov_order_pilot.py` and `r2_markov_k1.py`, outputs `markov_LF1_{40000,50000,60000}.csv`

The plan's pilot scripts were copied with only the output path changed.

All 20 rev 1 findings are resolved in substance, not only in wording. The Part A necessity
redesign reproduces on fresh seeds, and the Part C mixture sizing and the Part E and F laws check
out algebraically. Part G's limitation is stated honestly, and its study still measures two
things: the binding share and the move bound. Two new problems remain. A Part F calibration
cell reads below its band on 1,000 pilot draws. Part C's own LC3 cell measures a 0.42 SD bias of
the greedy path, which the plan calls "reported" while that path is the one `C12.greedy`/
`C01.greedy` license.

## Rev 1 finding resolution

| # | rev 1 finding | resolved? | how verified |
| --- | --- | --- | --- |
| 1 | N control cannot fail | yes | Law `LN` omits the confounding term V from Q, so the initial bias has a fixed sign. Re-run on fresh seeds: `r2_necessity_arm_pilot.py 8 200 30000 3 wrong` gave `cov=0.8350 covw=0.9750 mean_b=-0.9868 sd_b=0.0414 sd_psi/mean_se=0.9751`, against the plan's 0.8425 / 0.965 and a predicted 0.832. The control upper limit stays below 0.92 at R = 3,200 with a wide margin. `EY1 = 0.1` holds exactly (E V = 0). The patch reaches the fit: `rule_thresholds` has one caller, `_score.py:452`. The L4 N cell rests on R = 240 (plain 0.85, b 0.85, predicted about 0.864), which is enough margin for an upper limit below 0.92 at R = 2,800 |
| 2 | realized-b bound not a bound | yes | Coverage sentence removed. `coverage_floor` comes only from the a-priori cap `rule_bound_se`. `bound_check` deleted. Sign nit applied |
| 3 | conservative-reading clause | yes | Deleted (5.0) |
| 4 | `step_bound`/`iterate` licensed by deletion | yes | Keyed under a declared rule only. Both estimators carry the attributes (`tmle.py:1224-1226`, `longitudinal/estimator.py:7059-7061`). Under `relative` the key records defaults, so today's rule is unchanged. A mutation test is included |
| 5 | derived estimates unwidened | yes | Required `rule_widened` keyword on `make_estimate`: 17 call sites in `src/`, 18 with the doctest at `influence.py:1056`, which matches. Inheritance is placed in `smooth_contrast` and rr/or. The direct constructions and the stratified route have their own test |
| 6 | mixture SD | yes | Recomputed: p lower limit 0.74 - 2.576 sqrt(0.74 x 0.26 / 400) = 0.684, so 0.684 x 3.9 / sqrt(1 + 3.9^2 x 0.684 x 0.316) = 1.29 SD (cap 1.47). The formula matches the measured cell (1.456 against 1.459). A stop-share witness and a greedy paired positive are added. See new finding 2 for the greedy whole-path bias |
| 7 | "correct Q" not correct | yes | Algebra checked. LE: Q2 = 0.2 + 0.6W + 0.15L2 and Q1 = 0.26 + 0.645W, truth 0.5825. LF1: each iterated regression is linear in (W, L_{t-1}, L_t), every probability lies in [0.05, 0.95], and the truths are linear in W, so evaluating at W = 0.5 is exact. L3 keeps known mechanisms |
| 8 | binding immaterial | yes, by the fallback | 8 laws, max move 7.1e-4 SE. The limitation reads "binds, with moves of at most X SE; no cell measures an interval after a material move", which is honest. The study still measures the binding share (gated, lower limit >= 0.3) and the move bound (gated, <= 0.01 SE). A missed share is declared a shortfall with no re-run. Minor 3 concerns one overreaching sentence |
| 9 | trimmed point beyond evidence | yes | `G56` rows carry `learners=` (outcome and pseudo `LinearRegression`). `SupportRow.matches` compares only the roles the row names (`_support.py:1108-1125`), so a boosting fit matches no row |
| 10 | docs incomplete | yes | Every page from rev 1 is listed in section 6, with `test_option_support.py` and `test_stopping_rule_report.py` added |
| 11-20 | minors and nit | yes | Each is reflected in the cited sections: logistic Q* versus linear delta tests, LR reference (i) dropped, tangent-space sentences (the D argument is right: D* lies in T_W plus T_{Y given A,W}), greedy called a heuristic, CP level, pilot reading, budget 11 CPU-h, rule-met share, X91 coordination, the shifted-interval argument |

## New findings

### 1. Major: Part F's `markov_order=1` EY cell reads coverage of about 0.93 on 1,000 pilot draws, so the K cell is expected red

The plan computes the K-cell pass probability (0.977 at R = 2,800) under perfect calibration. It
also quotes pilot SE ratios near 1. The pilot's coverage, which the calibration gate also reads
(`calibration_coverage = (0.92, 0.98)`, the 99% CI inside the band), sits below what that gate
needs.

```text
plan pilot (rev2-results.txt, R=400):  LF1 k=1 ey_ cov 0.9275, k=2 ey_ 0.9250
fresh seeds 40000 (R=100):              k=1 ey_ cov 0.90,  ate 0.91
fresh seeds 50000+60000 (R=500, k=1):   ey_ cov 0.932 se_ratio 0.998 bias 0.02 SD
                                        ate cov 0.954 se_ratio 1.052
studentized ey_ (R=500): sd 1.048, skew -0.306, lower tail 0.042, upper 0.026
CP99 lower at R=2800: coverage 0.925 -> 0.911, 0.93 -> 0.917, 0.935 -> 0.922
```

Pooled EY(always) coverage is about 0.928 over 1,000 draws (MC SE 0.008). The cause is a skewed
studentized statistic (SE CV 0.13 with `g_bounds=(1e-8, 1.0)` on a four-node cumulative ratio),
not bias and not a wrong mean SE. At a true coverage of 0.93 the cell fails the band with
probability above 0.5. `guide/studies.md` ("Sizing") requires reading calibration cells at the
declared size before queuing.

Remedy: the design test reads the K cells' coverage on at least 2,000 pilot draws before
declaration. If EY reads below about 0.937, change the law so the cumulative weights on the
always path are milder (for example a less extreme A_t intercept or a shorter-tailed regimen),
then declare. Raising R does not fix this. Declaring it and reading the cell as a finite-sample
red later would be choosing a red knowingly, so do not do that. Apply the same pre-read to the
L4 K cells. The rev 2 primary pilot's `risk` coverage over four R = 50 batches is
0.94, 0.96, 0.96, 0.84 (mean 0.925). That is probably noise against the registered
`survival_t5` calibration, but it is unread at size.

### 2. Major: the LC3 greedy whole-path bias (0.42 SD) is evidence about the licensed greedy row and must be stated there

2.3 and 5.5 report that greedy C-TMLE on LC3, with or without patience, has standardized bias 0.42
(0.437 with patience 2; `rev2-results.txt`). It selects W1 alone, a logistic g on W1 is
misspecified, and Q omits W1. The `greedy_late_confounder` positive reads only the paired
difference, so the cell passes while the configuration that `C12.greedy` (and `C01.greedy`)
license sits beyond the 0.25 SD margin on a registered law. Calling it "reported" is reasonable
for the patience question. But it must not leave the greedy rows silent: `guide/studies.md`
("Red cells") lets no measured failure of a licensed fit be relabelled away.

Remedy: the design test confirms the bias as a law property (both selected nuisances wrong) with
the weighted-law fit, as 2.3 already plans. Add a limit to `C12.greedy` and a sentence to the
`C01.greedy` page: "On a law where the outcome regression omits a confounder and the selected
treatment model is misspecified given the selected set, the greedy point estimate keeps a bias
(option-patience, LC3: 0.42 SD)". If the diagnosis finds a code cause instead, it joins the fix
table.

### 3. Minor: "no such law exists on this design" (What the row is, item 3) overreaches

The evidence is 8 laws with two learner families (cell means, logistic GLM), in sample.
`G31.isotonic` records no learners, so flexible node-1 learners are covered and were not tried.
2.7's last paragraph already says other learners "may move the level further". Remedy: say
"no law we tried (8 laws, cell-mean and GLM learners)" in item 3 and in the page limitation.

### 4. Minor: LC3 sizing takes the conditional bias at its point estimate

The control limit uses p at its 99% lower limit but b = 3.9 SD as measured. This is harmless
here: at b = 3.0 the limit is still 1.13 SD at p = 0.684. Remedy: state b's interval in the
design test, or take its lower limit too.

### 5. Nit: section 7 says X91 part G "takes G52-G54"

No plans file records that reservation. Keep the "confirm with that thread" wording only.

## Checks with no finding

- Part A widened-interval theory, derived inheritance, p-value inversion and band widening.
- PR 0 keying of `step_bound`/`iterate`.
- The Part D tangent-space argument.
- The Part E law, its learner pin and its trimmed-control sizing at q = 0.95 (pilot 1.91 and
  2.43 SD; the positives' exact limits are 0 by construction).
- The Part F law and its necessity and DR cells (re-run: k = 0 ATE std bias 1.32).
- The Part G gates.
- Budgets (35 CPU-h).
- Row ids.

## Rev 2.1 review (plans commit c83811b)

**Verdict: implement.** Blockers 0, majors 0, minors 2. Fold the two minors into the design tests
before declaration; no further review is needed for them.

### Resolution of the rev 2 findings

| # | finding | resolved? | evidence |
| --- | --- | --- | --- |
| 1 | Part F EY cell at about 0.93 | yes | See "The Part F law change" below. The L4 pre-read on 2,100 draws (`rev2-results.txt`, `l4_preread.py`): widened coverage 0.949 and 0.954, SE ratio 0.978 and 1.002, so no change is needed there |
| 2 | LC3 greedy bias unstated | yes | The limit text is on both `C12.greedy` and `C01.greedy` (3.4), with a C-TMLE evidence-page row. The diagnosis reproduces the bias with plain TMLE on the selected propensity sets (`late_confounder_diagnosis.py`), so no code cause |
| 3 | "no such law exists" | yes | Reworded to the laws tried, and flexible node-1 learners are named as untried |
| 4 | b at its point estimate | yes | The design test takes b's 99% lower limit. Checked: at p = 0.684 the limit is 0.62 SD at b = 1.0 |
| 5 | G52-G54 note | yes | Dropped |

### The Part F law change

This is a legitimate change before declaration, not gaming. The diagnosis isolates the option.
On the same 2,200 draws the full-history fit, which uses no `markov_order`, reads the same EY
coverage (0.919) and SE ratio (0.93) as the order-1 fit. Both reach 0.953 at n = 8,000. So the
shortfall belongs to LTMLE's heavy-tailed cumulative ratio at n = 2,000, not to the windowing.
The cell is meant to measure the windowing.

The new law LF1b keeps both checks meaningful:

- The mechanism A_t = expit(-1.0 + 0.4 W - 0.5 L_t + 2.0 A_{t-1} + 1.5 L_{t-1}) still reads only
  the order-1 window (A_{t-2}, A_{t-1}, L_{t-1}, L_t). The outcome side is unchanged, so history
  beyond order 1 is truly irrelevant, and the truths, which do not depend on the mechanism, are
  unchanged.
- At order 0 the mechanism misses L_{t-1} (coefficient 1.5) and Q misses L_3, so the control
  still fails: ATE standardized bias 1.36 on 1,000 draws.
- Windowing changes the fit: the full-history fit is a separate reported cell with its own
  readings.

Spot-check on 600 fresh draws (`r21_markov.py 300 {70000,80000} LF1b 2000 1`):

```text
ate R 600 cov 0.9567 se_ratio 0.994 std_bias -0.001 skew -0.057 lower_tail 0.023
ey_ R 600 cov 0.9450 se_ratio 0.999 std_bias -0.022 skew -0.146 lower_tail 0.030
```

This agrees with the plan's 2,100-draw reading (0.956 and 0.948).

### Findings

**1. Minor: the 5.0 pre-read rule needs the guard the Part F diagnosis actually used.** As
written, "a finite-sample effect of the law changes the law" lets a cell be re-lawed until it
passes. Remedy: allow a law change only when the option-free reference fit on the same pilot
draws reads the same shortfall (as the full-history fit did here), or when a larger-n pilot
clears it. On the method-evidence page, record the discarded law, its reading and the reason.
For Part F that means writing on the page that on the rev 2 law both the windowed and the
full-history fit cover 0.919 at n = 2,000. That is a finite-sample property of LTMLE weights
which readers should see.

**2. Minor: the "limit bias 0.10-0.13 SD with the correct propensity" (2.3, 5.5) is not a limit
yet, but settling it can wait for the design test.** The figure comes from two single fits at
n = 400,000 (`late_confounder_diagnosis.py limit 400000 {5,6}`). One such draw has an SD of
sqrt(2,000 / 400,000) = 0.071 in n = 2,000 SD units, so the pair says 0.11 +/- 0.05. That is
consistent with a small truncation effect from the default `g_bounds` or with noise. It does not
change the plan: at a true 0.15 SD the `ordered_whole_path` positive still passes with
probability 0.92, and the greedy limit (0.78-1.07 SD) is far outside this noise. Remedy, before
declaration: the design test computes the correct-propensity limit by a weighted quadrature fit
or about 20 replicated large-n draws. It declares `g_bounds` explicitly on LC3, and raises R by
the 5.0 rule if that positive's limit exceeds 0.12 SD.

## Rev 2.2 review (Part G only, plans commit 760487d)

**Verdict: amend then implement.** Blockers 0, majors 1, minors 2. The fixes are numbers and
wording; the design stands.

### Checks with no finding

**The identity.** For each horizon k the level is theta_k = P_n Q*_k1, and the node-1 fluctuation
solves P_n[H_1 (Y~_k - Q*_k1)] = 0. So theta_k = P_n[H_1 Y~_k] + P_n[(1 - H_1) Q*_k1], up to the
score residual. Differencing the horizons with Y~_1 = Y_1 and Y~_2 = Y_1 + (1 - Y_1) Q*_22 gives
D = P_n[H_1 dY] + P_n[(1 - H_1) dQ*], where dY >= 0. This needs the same H_1 at both horizons.
That holds: the node-1 treatment and censoring mechanisms are shared, and with
`g_bounds=(1e-8, 1)` no truncation is active. With cell-share mechanisms, the sum of H_1 over a
cell equals the cell count, so the second term is 0 when dQ* is constant within cells. The
derivation is sound, and the section 4 test checks it at 1e-8 with a mutation control (H_1
replaced by the follower indicator).

**What drives the binding.** The binding is not a solver artefact. The solver tolerance is pinned
at 1e-13, and the tolerance rule refuses to declare the study if any indicator or move differs at
1e-10. The remaining cause is the declared one: different learner classes for the two horizons'
node-1 fits. With linear learners at both horizons, 400 draws gave a binding share of 0. The
3.8 limit names this cause, so the witness cannot pass for an undeclared reason.

**The key.** LG2 has two binary treatment nodes, censoring, a survival outcome, no held
treatment and in-sample fits, so it lands on `G31.isotonic`'s key (which records no learners).
The plan checked this on a pilot fit.

**My probe.** I ran `r22_iso.py`, the plan's pilot with only the output path changed, on fresh
seeds:

```text
tol mode, R 150 (seed 90000): share 0.373 at both tol 1e-13 and 1e-10; max rel diff 1.03e-7; max move 0.38 SE
cov mode, R 400 (seed 95000): never@1 bind 0.348, proj 0.9575 = unproj 0.9575, SD/mean SE 0.958, max move 0.556 SE
```

This agrees with the pilot (0.350, max 0.65 SE). The probe outputs are in
/tmp/claude-0/fix8-review: `r22_tol.out`, `r22_cov.out`, `iso3_rvtol.csv`, `iso3cov_rvcov.csv`.

### Findings

**1. Major: `projected_t1` is declared at R = 2,400 although its own pre-read gives about an even
chance of a red.** The pre-read SE ratio is 0.968 (99% interval 0.934 to 1.006), and
`repeated_sizing.calibration_pass` at a true ratio of 0.968 gives:

```text
R 2400: 0.533   R 3200: 0.707   R 4000: 0.824   R 4800: 0.898   (at ratio 1.0: 0.977, 0.997, 1.0, 1.0)
```

The 5.0 pre-read rule triggers only on coverage, so this cell would be declared knowing it may
well read red. My 400 fresh draws read SD/SE 0.958, which is a ratio of about 1.04, so the true
ratio is probably near 1. A fit costs 0.07 s.

Remedy:

- Apply the guide's arm-pooled predictive rule to the pooled pre-read (2,400 plus fresh draws) now,
  and declare the R it returns. That is probably 4,000 to 4,800, still about 0.5 CPU-h. Do not
  leave it as "may raise R".
- Extend the 5.0 pre-read trigger to the SE-ratio band: a cell whose predicted pass probability
  is below 0.9 at the declared R is diagnosed before declaration.

**2. Minor: the limit should state the coverage cost as a bound, not as "costs no coverage".** On
2,400 draws, 0.46% of draws disagree, so the paired coverage difference is bounded by 0.46 points
regardless of sampling. The calibration cell mostly re-measures the unprojected interval and
cannot detect a harmful implementation, which is the unit test's job. Remedy: write "the
projected and unprojected intervals disagreed on {disagree} of draws, so the projection changed
coverage by at most that ({paired difference})", and keep the coverage on moved draws as a
reported row (pilot halves: 0.939 and 0.944 projected, against 0.932 and 0.954 unprojected).

**3. Minor: add a reported larger-move cell.** At gs = 2.0 (b1 1.6, h2 0.01) the mean move is
0.20 SE and the max 0.78 SE. Its base interval sits under the pre-read line, so the cell cannot be
gated. But the hint that larger moves cost coverage (on 800 draws, 0.934 projected against 0.939
unprojected; 0.917 against 0.928 on moved draws, a difference of a few draws) is exactly what the
limitation says is untested. Remedy: add a reported paired cell on the gs = 2.0 law at the same R
(one fit per draw), reading projected minus unprojected coverage on all draws and on moved draws,
with an exact paired interval. The limitation then quotes it instead of "untested".
