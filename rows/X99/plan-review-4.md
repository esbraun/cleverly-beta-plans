# X99 plan review 4 (rev 4)

**Verdict: amend then implement.**

Read: plan rev 4 and `rows/X99/design_numbers.py` at plans `fb39d19f`, review 3
(`rows/X99/plan-review-3.md`) with its remediation table, and
`git diff 4b383bc9 fb39d19f -- rows/X99/plan.md rows/X99/design_numbers.py`. Code at cleverly-tmle
`0950da67`. This is a narrow repeat review: only the rev 4 fixes and what they touched.

Counts: **0 blockers, 1 major, 3 minors, 1 nit.**

Every number rev 4 quotes reproduces from `design_numbers.py` (command 1), with the small
exceptions listed in the nit. The sizing now follows the guide at SE ratio 1. Its coverage half and
joint rows agree with the shipped `calibration_pass` and `joint_band_pass_probability` to every
printed digit (command 2). The red Wald row gates. The padded clip makes both branches of B11
exact. The El, Mk4, M16, M17, M20 and B19 gaps hold.

The major concerns step 4 of the pilot path, the dispersion re-estimate. It does not say how $c$
is aggregated over rows, and it acts on a point estimate. Read per row, as the sibling X5 reads it,
the stop fires with probability about 0.99 at the plan's own design value $c = 0.572$.

## Review 3 findings: fix verdicts

| finding | fix verdict | note |
| --- | --- | --- |
| 1 (major) | correct and complete | Every row is sized at $r = 1$ (SE/SD, `performance.py:157`). The SE half is $\hat r \sim N(1, c/R)$ with $c = 0.572$. That $c$ reproduces the guide's 0.95 at R = 2,400 (command 2: 0.034, 0.74 and 0.95 at 800, 1,600 and 2,400, as X5 5.1 says). The coverage half and the joint rows are bit-equal to the shipped functions (command 2). At R = 4,000 one row passes with probability 0.99895, the joint rows with 1.000 and the family of 49 with 0.957 (0.885 at 3,600; 0.990 at the shipped spread). The per-cell guide floor of 0.90 holds ($0.99895^8 = 0.992$). The $r = 0.98$ argument is gone. No finding |
| 2 (major) | steps 1-3 correct; step 4 defective (new 1); confirmation weaker than the sibling's (new 2) | The orientation is now SE/SD. The pilot SDs of 0.0378 and 0.0169 reproduce. R is never raised for an $r$ departure, and the only raise is driven by dispersion and capped at 4,400, so the path cannot raise R to pass a miscalibrated cell. The confirmation level $1 - 0.01/7$ is the union bound that `repeated_sizing.py:19-23` uses. The step-1 and step-3 plug-in rates are quoted at a seed the script does not use (nit) |
| 3 (major) | correct | Section 5.5 now says the row "stays red and gating, whatever the cell's SE-ratio rows read". It names the correlation diagnosis and the size recomputed at the empirical diagonal, and allows the scale reading only when the correlations agree. The reading only routes the diagnosis and excuses nothing. No finding |
| 4 (major) | correct and complete | `b11_i_clip`: rev 3's range gives error $(1.685, 1.709, -3.732) \times 10^{-5}$ with components [2, 3, 5, 7, 8] clipped. The padded range gives 0 at $10^{-10}$ rounding with nothing clipped. The $\pi$-right branch (`m15_gap`, now on the padded range) is still exact, with [2, 5, 7, 8] clipped (command 1). At the data edge the padded scale is $10\delta/(1 + 20\delta) = 0.0098 > \delta$, so the claim "inside the data range maps into $(\delta, 1-\delta)$" holds. No finding |
| 5 (minor) | correct | El carries Q's $C_1$. The product is exact. M17 gives B1 $+0.00644$ on $A_1$ and B2 0.2024; M20 gives $+0.01556$ and 0.3263 (command 1). `retained=self.uncensored.copy()` is at `data.py:3050`. `competing_observed` and `censoring_factor_observed` exist (`sequential.py:417, 422`). The order $C_1$, $D_1$ matches $P(D_t = 0 \mid H_t, C_t = 1)$. No finding |
| 6 (minor) | correct | M16 B2 gap 10.614. B19 B1 gap $(1.69 \times 10^{-4}, 1.776 \times 10^{-3})$, with the $L_1$ coefficient $1.8\times$ the floor. These are exact-law numbers, so there is no sampling noise against the floor. The unwindowed fit under the same wrong $\hat\pi$ is exact, and so is the windowed fit at the oracle $\pi$. The retuned Mk4 matches the code term by term. $\beta_4 = (-0.108, 0.123)$, so the $L_1$ witness is far from 0. Mk4 appears only in the exact-law tests (B1, B15, B19), so $\min\bar\pi_3 = 0.030$ is harmless. The floors moved to the PR that ships each mutation (PR 2: M14, M15, M16, B19; PR 3: M17, M20). No finding |
| 7 (minor) | mostly; the norm needs specifying (new 3) | The spline member is specified. `SplineTransformer` with knots $(-1, -0.5, 0, 0.5, 1)$, cubic, gives 7 columns, the same space as `sine_miss`'s 7-function basis. The consistency clause is replaced by the computed bound. SDs are named. The Cauchy-Schwarz step leaves its measure open |
| 8 (minor) | partly (new 4) | Property, role, truth and `covered` are named. The shipped joint-row writer and the truth-binding gate need two more fields |
| 9 (nit) | correct | The range is named as a held-out index. `m14_gap` asserts the residual (no `RuntimeWarning` in command 1). The header says about 15 s, and the run takes 14.9 s |

## Commands

Scratch: `/tmp/claude-0/x99review4`. `design_numbers.py` there is the plans file at `fb39d19f`.

1. `cd /tmp/claude-0/x99review4 && time /home/user/cleverly-tmle/.venv/bin/python design_numbers.py`

   ```text
   P beta2 [ 0.22   -0.0355 -0.0513] beta2 at w=1 [ 0.1968 -0.0381 -0.0222] beta1 [0.0903 0.2071]
     IC sd [2.829 3.156 3.138] SE ratio with later-node terms dropped [0.105 0.1   0.1  ]
   Q beta2 [ 0.22   -0.0355 -0.0513] beta2 at w=1 [ 0.1968 -0.0381 -0.0222] beta1 [0.0903 0.2071]
     IC sd [3.431 3.766 3.765] SE ratio with later-node terms dropped [0.101 0.102 0.094]
     complete-case bias [-0.0348  0.0017  0.0353] bias/SD n=4000 [-0.64  0.03  0.59]
   P0 (no censoring) beta2 [ 0.22   -0.0355 -0.0513] (censoring does not move the truth)
   C-V node-2 bias [-0.0431 -0.0002  0.0257] bias/SD n=4000 [-0.96 -0.    0.52]
     R=3600: SE-ratio row 0.99709, row with coverage 0.99709, joint row 0.999999, family of 49 0.885 (shipped calibration_pass spread, c = R/(2(R-1)): 0.968)
     R=4000: SE-ratio row 0.99895, row with coverage 0.99895, joint row 1.000000, family of 49 0.957 (shipped calibration_pass spread, c = R/(2(R-1)): 0.990)
     R=4400: SE-ratio row 0.99963, row with coverage 0.99963, joint row 1.000000, family of 49 0.985 (shipped calibration_pass spread, c = R/(2(R-1)): 0.997)
     pilot SD of r-hat: R_p=400 0.0378 R_x=2000 0.0169
     cell of 5 rows at r=1: P(plug-in<0.90 | pilot 400) 0.994, P(<0.90 | extended 2000) 0.7140
     cell of 7 rows at r=1: P(plug-in<0.90 | pilot 400) 1.000, P(<0.90 | extended 2000) 0.8550
     cell of 8 rows at r=1: P(plug-in<0.90 | pilot 400) 1.000, P(<0.90 | extended 2000) 0.9080
   M14 on Q node 2, initial logit+0.3+0.0W: correct error [0. 0. 0.], M14 error [-0.  0.  0.] ([-0.  0.  0.] SD)
   M14 on Q node 2, initial logit+0.3+0.4W: correct error [ 0. -0. -0.], M14 error [-0.007002  0.001684  0.003717] ([-0.129  0.028  0.062] SD)
   M15 on Q node 2 (branch ii): correct error [-0.  0. -0.], M15 error [-0.014161 -0.003213  0.014474] ([-0.261 -0.054  0.243] SD); untargeted [-0.013689 -0.00297   0.013413]; components clipped [2, 5, 7, 8]
   B11 (i) on Q node 2, saturated initials, wrong pi-hat, rev 3 range: error [ 1.68534e-05  1.70931e-05 -3.73222e-05], components clipped [2, 3, 5, 7, 8]
   B11 (i) on Q node 2, saturated initials, wrong pi-hat, padded range: error [-0.  0.  0.], components clipped []
   Mk4 beta4 [-0.1079  0.1225]
     Mk4 unwindowed, oracle pi: [-0.  0.]
     Mk4 windowed, oracle pi (B1): [-0.  0.]
     Mk4 B19 windowed, wrong pi: [0.000169 0.001776]
     Mk4 unwindowed, wrong pi: [-0.  0.]
     Mk4 M16 B2 gap: 10.614239
     Mk4 min pibar_3: 0.029798
   El beta2 [ 0.1984 -0.1285  0.0126]
     El product: B1 error under branch (ii) [-0. -0.  0.], B2 gap at oracle 0.0000
     El M17 censoring factor alone: B1 error under branch (ii) [-0.00332  -0.000172  0.00644 ], B2 gap at oracle 0.2024
     El M20 competing factor alone: B1 error under branch (ii) [-8.398e-03 -2.700e-05  1.556e-02], B2 gap at oracle 0.3263
   sin(pi W1) variance left: quadratic 0.392, cubic B-spline (3 interior knots) 1.30e-04
   Gateaux check on law Q: 212 support points, max abs gap 3.552713678800501e-14
   real 0m14.883s
   ```

2. `chk1.py` compares the script's halves with the shipped `repeated_sizing` functions at
   `Margins()`. It also gives the guide anchors at $c = 0.572$, the family at the plan's two quoted
   $c$ thresholds, and the plug-in rates on three further seeds
   (`time .venv/bin/python -W ignore chk1.py`, 51 s; module prints filtered).

   ```text
   3600 joint shipped 0.9999993446897321 script 0.9999993446897321
     calibration_pass shipped (c=R/2(R-1)) 0.999228 script row_pass at that c 0.999228
   4000 joint shipped 0.9999999317273293 script 0.9999999317273293
     calibration_pass shipped (c=R/2(R-1)) 0.999771 script row_pass at that c 0.999771
   4400 joint shipped 0.9999999898983126 script 0.9999999898983126
     calibration_pass shipped (c=R/2(R-1)) 0.999934 script row_pass at that c 0.999934
   guide anchors at c=0.572: [0.034, 0.74, 0.95]
   c 0.572 family 4000 0.957 4400 0.9847
   c 0.581 family 4000 0.9497 4400 0.9818
   c 0.582 family 4000 0.9488 4400 0.9814
   c 0.639 family 4000 0.8795 4400 0.9498
   c 0.64 family 4000 0.8779 4400 0.949
   seed 1 {5: (0.992, 0.699), 7: (0.999, 0.841), 8: (0.997, 0.921)}
   seed 2 {5: (0.984, 0.716), 7: (1.0, 0.868), 8: (1.0, 0.921)}
   seed 3 {5: (0.997, 0.719), 7: (0.998, 0.855), 8: (0.999, 0.919)}
   seed 99 {5: (0.994, 0.714), 7: (1.0, 0.855), 8: (1.0, 0.908)}
   ```

3. `chat.py` gives the exact $c$ thresholds. It then gives the sampling law of step 4's $\hat c$:
   $R_x = 2000$ normal estimates with SD 1 and reported SE either fixed (true $c = 0.50$) or
   log-normal with relative SD 0.27 (true $c \approx 0.575$, the plan's design value). $\hat c$ is
   $R_x$ times the bootstrap variance ($B = 400$) of mean SE over SD, with 400 replications. The
   last two columns treat the 42 rows as independent
   (`time .venv/bin/python -W ignore chat.py`, 8.5 s).

   ```text
   R=4000 holds to c = 0.5807 ; R=4400 holds to c = 0.6387
   SE rel sd 0.0: c-hat mean 0.500 sd 0.047; per row P(c>0.581) 0.035 P(c>0.639) 0.003; max of 42 indep rows: P(>0.581) 0.776 P(>0.639) 0.100
   SE rel sd 0.27: c-hat mean 0.575 sd 0.052; per row P(c>0.581) 0.468 P(c>0.639) 0.113; max of 42 indep rows: P(>0.581) 1.000 P(>0.639) 0.993
   ```

4. `conf.py` gives the designed rates of step 3. A cell's pooled $\hat r$ (mean over $k$ rows,
   inter-row correlation $\rho$) is confirmed when its interval at level $1 - 0.01/7$ excludes 1.
   Each line ends with the gated-run pass probability of one row at that $r$ and R = 4,000
   (`.venv/bin/python -W ignore conf.py`, 3 s).

   ```text
   z 3.189 row SD 0.0169
   r=0.97 k=5 rho=0.0: P(confirmed) 0.782; r=0.97 k=5 rho=0.5: P(confirmed) 0.184; r=0.97 k=5 rho=1.0: P(confirmed) 0.079;  row pass at R=4000 0.778
   r=0.97 k=8 rho=0.0: P(confirmed) 0.966; r=0.97 k=8 rho=0.5: P(confirmed) 0.205; r=0.97 k=8 rho=1.0: P(confirmed) 0.079;  row pass at R=4000 0.778
   r=0.96 k=5 rho=0.0: P(confirmed) 0.982; r=0.96 k=5 rho=0.5: P(confirmed) 0.446; r=0.96 k=5 rho=1.0: P(confirmed) 0.205;  row pass at R=4000 0.470
   r=0.96 k=8 rho=0.0: P(confirmed) 1.000; r=0.96 k=8 rho=0.5: P(confirmed) 0.486; r=0.96 k=8 rho=1.0: P(confirmed) 0.205;  row pass at R=4000 0.470
   r=0.95 k=5 rho=0.0: P(confirmed) 1.000; r=0.95 k=5 rho=0.5: P(confirmed) 0.735; r=0.95 k=5 rho=1.0: P(confirmed) 0.408;  row pass at R=4000 0.175
   r=0.95 k=8 rho=0.0: P(confirmed) 1.000; r=0.95 k=8 rho=0.5: P(confirmed) 0.774; r=0.95 k=8 rho=1.0: P(confirmed) 0.408;  row pass at R=4000 0.175
   one row of 5 at r=0.95: P(confirmed) 0.0 ; that row's pass at R=4000 0.175
   ```

5. Code reads: `sed -n 3025,3055p src/cleverly/longitudinal/data.py`
   (`retained=self.uncensored.copy()`); `sed -n 400,432p src/cleverly/longitudinal/sequential.py`
   (`competing_observed`, `censoring_factor_observed`); `sed -n 865,940p
   tests/studies/evidence/property_verdicts.py`; `tests/studies/evidence/simultaneous.py:60-120,
   257-291, 394-487` (`JointLaw`, `_judged_row`, `joint_coverage_rows`);
   `tests/unit/test_method_evidence.py:2975-3010` (truth binding); `sed -n 230,460p
   tests/studies/repeated_sizing.py`.

The budget arithmetic was checked by hand. $6 \times 4400 \times 2$ s = 14.7 h. Extended pilots
are $12{,}000 \times 2$ s + $2{,}000 \times 90$ s = 56.7 h. The total is 227.7, and with 25%
contingency 284.6. The pilots plus the extended pilots are 68.0 h, about 4.3 h on 16 vCPU. Each of
the three gated shards is 140/3 = 46.7 CPU-h, about 11.7 h on 4 vCPU. All of these match the plan.

## New findings

### 1 (major). Step 4 (the dispersion re-estimate) leaves $c$'s aggregation open and acts on a point estimate, so its stop can fire at the design point

**Evidence.** Section 5.4 step 4: "The design test re-estimates $c$ by bootstrap of the
extended-pilot SE-ratio estimates. If it exceeds 0.572, R is the smallest multiple of 400 at which
the family reaches 0.95 at that $c$, up to the ceiling R_max = 4,400 ... A $c$ that needs more
than R_max stops the declaration for diagnosis." It does not say whether $c$ is one pooled value,
a per-row value, or a maximum. It names no bootstrap B, and it acts on the point estimate. On 2,000
draws, a row's $\hat c$ has SD 0.047-0.052 (command 3).

- Read per row, as X5 5.1 reads it ($\max(0.572, \hat c_i)$ per row, "rows are never pooled"),
  any of the 42 rows can trigger. At a true $c = 0.575$, the plan's own design value, R goes to
  4,400 with probability about 1.000 and the stop fires with probability 0.993 (independent rows;
  correlated rows lower this toward the per-row 0.113). Even at the normal-theory $c = 0.50$, the
  stop fires with probability up to 0.10.
- Read as one pooled $\hat c$, the noise is smaller, but with strongly correlated rows it
  approaches the per-row rate (0.11 at $c = 0.575$).

Neither reading lets a gate pass wrongly: the raise is capped at 4,400 and the stop is
conservative. But review 3's major 2 asked that the path "act on a declared confidence bound
and not on the point estimate". As written, step 4 is not a well-defined fixed path. Read the
sibling's way, it stops a calibrated, design-conforming study almost surely. The quoted thresholds
are also rounded past the root: R = 4,000 holds to $c = 0.5807$ and R = 4,400 to $0.6387$, so at
the quoted 0.581 and 0.639 the family is 0.9497 and 0.9498 (commands 2, 3).

**Remediation.** Define $\hat c$ as one value: $R_x$ times the bootstrap variance of each row's
SE-ratio estimate, averaged over the 42 rows, with B stated (for example 2,000). Raise to 4,400 when
the point estimate exceeds 0.5807. Stop only when a one-sided 99% lower bound on $\hat c$, from
the bootstrap over replicates with all rows resampled together, exceeds 0.6387. Run the extended
pilot for every calibration cell unconditionally. The budget already prices this, and it gives
every row a 2,000-draw $\hat c$. Have the design test simulate the false-stop rate at $c = 0.572$
and require it to be at most 0.01. Quote the two thresholds to four digits.

### 2 (minor). The confirmation pools a cell's rows and reads neither coverage nor the joint row, and its exits are unnamed

Step 3 confirms a departure only when the mean of the cell's row $\hat r$ excludes 1. A single bad
row is diluted. With one row of five at $r = 0.95$, the cell is confirmed with probability 0.000,
while that row fails the gated run with probability 0.825. A uniform $r = 0.96$ is confirmed with
probability 0.21-0.49 at plausible inter-row correlations, while each row then fails with
probability 0.53 (command 4). Opposite-sign departures cancel. The step has no coverage leg. The
joint Wald row, now gating, is not screened on the 2,000 extended draws, although those draws
already hold it. The run still gates every row, so nothing passes wrongly. The cost is a predictable
red in a 285 CPU-h cloud run. X5 5.1 settled the same problem per row: a Bonferroni bound over the
rows on both the SE-ratio leg and the coverage leg, with its exits named. Its exits are a code fix
with re-piloting, or a learner change under a fresh declaration, and never an owner row.

**Remediation.** Confirm per row at level $1 - 0.01/49$ over the 42 SE-ratio rows and the 7 joint
rows, with each row's coverage leg as X5 has it. Name the exits of a stop, for this step and for
step 4: a code fix with the pilots rerun, or a design change under a fresh declaration; never a
raised R or an owner row. Quote the designed confirmation rates at $r = 0.97, 0.96, 0.95$.

### 3 (minor). The N-sl Cauchy-Schwarz bound must use the norm the oracle inequality controls

The term the boxed curve omits, $\Gamma = E_{P_X}[S(X)(R_0 - R_\infty)(X)]$, is an expectation over
the full baseline law. The Super Learner oracle inequality controls $\|R_\infty - R_0\|$ in the
norm of the stage-B training loss: rows with $C_1 = 1$, under the fit's observation weights. The
two norms differ by the density ratio $P(C_1 = 1)/\pi(X)$. So $|\Gamma| \le \|S\|\,\|R_\infty -
R_0\|_2$ holds only with both norms taken under one measure. Rev 4 also leaves three things open:
the value of $\delta$; that $\Gamma$ and $S$ are vectors over the $C_1$ model's parameters and the
9 components; and how the bound on $|\Gamma|$ becomes a bound on the SD ratio. The triangle
inequality gives $\mathrm{SD}(\mathrm{IF}) / (\mathrm{SD}(\mathrm{IF}) \pm \mathrm{SD}(\Gamma^\top\psi_\pi))$.

**Remediation.** Apply Cauchy-Schwarz under the training measure, with
$\tilde S = S\,P(C_1 = 1)/\pi$, so that the member's miss is computed in the norm the oracle
inequality bounds. State $\delta$, or take the $n \to \infty$ limit, where the library's limiting
risk is at most the member's. Write the vector form and the triangle step to the SD ratio that is
held within 0.01 of 1.

### 4 (minor). The Wald row's route lacks the fields the shipped joint-row machinery checks

Shipped joint rows are written by `_judged_row` (`simultaneous.py:257-279`). It records
`statistic` and `critical` and asserts `covered == (statistic <= critical)`. The truth-binding gate
(`tests/unit/test_method_evidence.py:2975-3010`) recomputes every declared cell's truth from its
`dgp.truth()`. `JointLaw.truth()` returns `{"max_t": 0.0}` under the estimand `max_t`. Rev 4
gives property, role, truth 0 and `covered` only.

**Remediation.** Write each Wald row through `_judged_row`, or the same check, with
`statistic = T` and `critical =` $\chi^2_{df, 0.95}$. Give the cells a law whose `truth()` returns
0 under the declared estimand, either a `JointLaw` analogue named per cell or the estimand
`max_t` reused with a note. Otherwise add a `TRUTH_BOUND_ELSEWHERE` entry that names the test
that binds the truth.

### 5 (nit). Quoted numbers that the script does not print

- Step 1 says the plug-in falls below 0.90 "with probability 0.987 to 1.000", and step 3 says "0.71
  to 0.92". The script prints 0.994-1.000 and 0.714-0.908 at its seed 99. 0.987 and 0.92 appear at
  no seed tried (commands 1, 2). Quote the script's output.
- B11 M15: "+0.015 on $A_1$" is now $+0.0145$ after the padding (command 1: 0.014474).
- Step 1 says "`calibration_pass` ... at $c = 0.572$". The shipped `calibration_pass` takes no
  $c$; its SE half is the normal spread. Name `design_numbers.se_row_pass` times the shipped
  coverage half.

## Scratch

`/tmp/claude-0/x99review4`: `design_numbers.py` (plans `fb39d19f`), `chk1.py`, `chat.py`,
`conf.py` (commands 1-4).

## Remediation (plan rev 5)

All 5 findings adopted; none rejected.

| finding | outcome | sections changed | note |
| --- | --- | --- | --- |
| 1 | adopted | 5.4 step 4, `design_numbers.dispersion_step` | one pooled $\hat c$ (mean over the 42 rows of $R_x$ times the bootstrap variance, $B = 2,000$, rows resampled together); raise at $\hat c > 0.5807$, stop only when the one-sided 99% lower bound exceeds 0.6387; extended pilots unconditional. The stop probability is at most $4 \times 10^{-4}$ at $c = 0.572$ and $3 \times 10^{-6}$ at $c = 0.50$ (normal approximation of the pooled $\hat c$ at $\rho$ = 0, 0.5, 1; the script simulates row $\hat c$ with B = 200). The design test simulates the false-stop rate and requires at most 0.01 |
| 2 | adopted, with the leg count corrected | 5.4 steps 3 and 5, `design_numbers.confirmation_rates` | per-row confirmation with a coverage leg, as X5. The Bonferroni divisor is 91 legs, not 49: each SE-ratio row has two legs, and 49 would let the family confirm falsely with probability about 0.018 at $r = 1$. Rates at $r$ = 0.97, 0.96, 0.95 are quoted; exits are named (a code fix with re-piloting, or a design change under a fresh declaration; never a raised R or an owner row) |
| 3 | adopted | 5.3 (N-sl) | Cauchy-Schwarz under the training measure with $\tilde S = S\,P(C_1 = 1)/\pi$; the $n \to \infty$ limit replaces $\delta$; vector form and the triangle step to the SD ratio written |
| 4 | adopted | 5.4 (joint Wald rows) | rows through `_judged_row` with `statistic` and `critical`; `WaldLaw(label)`, truth `{"wald": 0.0}`, so the truth-binding gate reads it |
| 5 | adopted | 5.4, 4 (B11) | the script's 0.994-1.000 and 0.714-0.908 quoted; M15 $A_1$ gap $+0.0145$; `se_row_pass` named with the shipped coverage half |
