# X130 plan review 9 (rev 9)

**Verdict: amend then implement.** Plan read at plans main `99565d4d` (merge of plans #1141, which
holds `0ca0da73`, "X130 plan rev 9: remediate plan review 8"), against rev 8 at `a00e5e74`. The
diff read is `a00e5e74..99565d4d -- rows/X130/plan.md`. Code is cleverly-tmle
`claude/project-thread-2q1eja` at `7ccf60bc`, with the uncommitted
`tests/studies/_learner_assessment_laws.py` (P-par and the `X130_GBOUND` switch). Tuning data are
the scratch `tune/*.jsonl`, including the new `ok_gb`, `par` and `par2`. Reviewer: Opus repeat plan
review, 2026-11-30. Narrow scope: section 5 and the lines rev 9 touched.

Counts: **0 blockers, 3 majors, 4 minors, 5 nits.**

Review 8's M3, M4, m1, m4 and m6 are closed, and so are its nits. The nominal witness holds on the
tuning data, and mutation control (a) fails a nominal tool deterministically. The defects are in
the numbers rev 9 added. The `O = 80` bound leaves out the truth term it names, and with that term
the SE-ratio condition cannot be met at any `O` (M1). The `q_delta` simulation calibrates the
false-alarm rule on the spread of the tool under test, and it counts the reading's own noise
twice. The cap it gives is 18 to 26 of 80 samples, so the rule cannot fail a tool for false alarms
(M2). Cell 2's centre `-log r` lies on the wrong side of 1. Measured at the verdict rung, the
geometric mean of `rho_hat_D` is 1.03 for P-par and 1.11 for P-ok, not 0.94 and 0.92. The spread
across data sets, 0.135 to 0.154, is twice the 0.075 cap. So the size rule goes red on a correct
tool (M3).

Scratch scripts are in `/tmp/claude-0/x130-review9/`.

## Verified rev 9 claims

| claim (plan section) | verdict |
| --- | --- |
| `delta = (0.075 SD, 0.05, 0.016)`, three quarters of the 400-draw 95% half-widths 0.103 SD, 0.069 and 0.021 (5, cell 1, Terms) | correct for a normal estimator with constant SE, with the bias half-width at the licensed `V_T = 0.1 s^2/R`: half-widths 0.1028, 0.0693 and 0.0214, three quarters 0.077, 0.052 and 0.016, rounded down (`obound.py`). For P-ok, whose SEs vary, the ratio reading's own SD at 400 draws is 0.043 (half-width 0.084), not 0.035 (`obound2.py`) |
| own noise 0.052 SD, 0.035, 0.011 (cell 1, `O`) | correct for the normal case (0.0524, 0.0354, 0.0109). P-ok's ratio is 0.043 |
| `O = 80` meets `delta/2 >= (t_0.975 + z_0.998) sigma/sqrt(O)` at sigma up to 0.069 SD, 0.046 and 0.015 (cell 1, `O`) | the arithmetic is right without the truth term (`t + z` = 4.869; limits 0.0689, 0.0459, 0.0147). The same bullet says the truth's Monte Carlo term enters. With it, the limits are 0.027, 0.0105 and 0.005, all below the reading's own noise, and for P-ok's SE ratio no `O` meets it (M1) |
| witness: SE ratio 1.09 to 1.11 at `n = 1000` against `1.5 delta` = 0.075; bias -0.12 SD at `n = 4000` against 0.11 (5, true status) | reproduced (`groups.py`). At `n = 1000` the ratio is 1.089 (default bound, R = 400) and 1.111 (bound 0.01, R = 300), so 1.19 to 1.48 times `1.5 delta`. At `n = 4000` the bias is -0.121 and -0.120 at R = 300, 1.07 times 0.1125, with an interval of ±0.11, so "close" is right. Coverage never carries it (0.937 to 0.953) |
| a fixed 0.01 bound left P-ok at -0.075 SD and 1.11 (`n = 1000`), -0.12 SD and 0.96 (`n = 4000`), 300 draws each (5, pipelines) | matches `ok_gb.jsonl` (-0.075, 1.111; -0.120, 0.959) |
| P-par SE ratio 1.07 at overlap 0.6, 0.8 and 1.1, 1500 draws each (5, true status) | 1.067, 1.082 and 1.068 (intervals about ±0.04; `par.py`). `par.jsonl` is the first 300 seeds of `par2.jsonl`'s overlap-1.1 block, with identical estimates, so it adds no draws (N1) |
| P-par's basis is L1's outcome basis | correct: `_l1_basis` is `W1^2, W2 W3, W3 B2, 1(W4 > 0.3), B1, A, A B2, A W1`, under least squares, with P-ok's pairwise-interaction propensity |
| P-ok's entry (each reading's interval inside its band) is met | plausible at `R = 20,000`: the tuning runs give ratio 1.089 at `n = 1000` and bias -0.12 at `n = 4000`, both inside, with intervals of about ±0.01 and ±0.014 at that `R` |
| ideal pipeline 0.904 per generator, 0.818 both (5, "Why P-ok's entry") | consistent with review 8's 0.902 and 0.813 (4000 reps) |
| cell 2: at `r = 1.10`, SE scaled by 0.8 gives SE ratio 0.88, `rho` about 1.14, floor below 0.80 | arithmetic correct: `rho_0 = 0.909`, mutation 1.136, exact chi-square power 0.535 (spread 0) and 0.526 (0.05) at `R = 120` (`cell2.py`). The remedy that follows is not (m1), and the centre itself is wrong (M3) |
| mutation control (a), nominal tool, fails P-ok's fidelity rule (cell 1) | yes, and it does so deterministically: the nominal tool's error does not vary across samples, so its interval is only the truth term (about ±0.012 on the ratio). At `n = 1000` the error is 0.089 against `delta` 0.05. It also fails P-mis and P-ins agreement, since its interval sits inside the band |
| mutation control (b), truth set to the refits' mean, fails P-mis agreement (cell 1) | holds on L1 (`mis.py`): with bias at 0, P-mis's verdict is still fail on 31% of samples at `n = 1000` and 48% at `n = 4000`, through its SE ratio (0.926 and 0.913). The agreement point is 26 of 30, so the control fails as required. The plan does not state the precondition (m2) |
| section 1 sentence, test 13 refusal and small-rung label, section 3 and 7 export lists, `run-time-and-memory.md` bullet | match the code (`refute.py:4905-4937`, `_learner_assessment.py:1163`) and review 8's fixes |
| budget totals | 932,000 fits is the column sum. 222 CPU-h for cell 1 holds at 0.8 and 1.7 s (71 + 151). P-par runs at about 0.05 s per fit at `m = 700` (measured here) |

## Findings

### M1 (major). The `O` condition leaves out the truth term it names, and with it no `O` meets the SE-ratio condition

Location: section 5, cell 1, the `O` bullet; "Terms" (the 190-sample sentence).

The bullet requires each of the 24 intervals to pass a mean error of `delta_k/2` with probability
0.998. It names the truth's Monte Carlo term (0.007 SD for bias at `R = 20,000`) as part of the
interval. The closed form it quotes, `delta_k/2 >= (t + z) sigma_k/sqrt(O)`, drops that term. The
correct condition is `delta_k/2 >= (t + z) sqrt(sigma_k^2/O + tau_k^2)`, where `tau_k` is the
truth's Monte Carlo SD at `R = 20,000`. Here `tau_k` is 0.0071 SD, 0.005 (normal; 0.0061 for P-ok's
varying SEs) and 0.0015. The truth term alone then nearly uses up `delta_k/2`
(`obound.py`, `obound2.py`):

| reading | `(t + z) tau_k` | `delta_k/2` | sigma limit at `O = 80` | `O` needed at sigma = own noise |
| --- | --- | --- | --- | --- |
| bias | 0.034 | 0.0375 | 0.027 (own noise 0.052) | 279 |
| SE ratio, normal | 0.024 | 0.025 | 0.0105 (own noise 0.035) | 751 |
| SE ratio, P-ok | 0.030 | 0.025 | none: no `O` meets it | none |
| coverage | 0.0075 | 0.008 | 0.005 (own noise 0.011) | 339 |

Each limit sits below the reading's own noise, which is the smallest the between-sample SD can
be. So the smoke run cannot produce SDs that satisfy the rule, and the declaration, following the
bullet, would raise `O` to between 280 and 750. For P-ok's SE ratio it cannot satisfy the rule at
all. That is three to ten times the 222 CPU-h of cell 1. At `O = 80` the actual
per-interval pass probability at `delta_k/2` is 0.97 to 0.98 at the noise floor, and 0.89 to 0.91
at 1.5 times it. A faithful tool (mean error 0) still passes with probability above 0.9999. So the
design works, but the bullet's power claim is false, and a declaration that follows the bullet
cannot be met. The "about 190 samples" for a half-width `delta` is also computed without the
truth term. With it, the truth term alone (0.034) exceeds that `delta/2` (0.026), so no `O`
suffices.

Fix: keep `O = 80` and restate the power claim with the truth term. The family-wise false red rate
of at most 0.05 then holds at mean error 0. At `O = 80` each interval passes with probability 0.998
up to a mean error of 0.40 `delta` for bias and coverage and 0.25 `delta` for P-ok's SE ratio (at
own noise), and fails `1.5 delta` with probability above 0.9999. Declare that error profile and
state the 0.998 tolerance per reading as these fractions, recomputed from the smoke SDs. The
alternative is a larger `R` for P-ok's truth. That needs `R` near 80,000 per law and `n`, about
18 CPU-h at `n = 1000` and 38 at `n = 4000` for each law. Drop or recompute the 190-sample sentence.

### M2 (major). `q_delta` is calibrated on the tool's own spread, counts the reading's noise twice, and caps the rule near a quarter of the samples

Location: section 5, cell 1, "P-ok, false alarms".

The simulation adds "a between-sample shift drawn from the smoke run's measured between-sample
spread". That spread is a reading of the tool under test: five smoke samples of the same learned
plasmode. A tool whose readings scatter more gets a larger `q_delta`, and so a higher cap. The rule
therefore cannot fail a tool for excess spread, which is the only way it can fail one that passes
the fidelity rule (that rule reads mean error only). The Terms bullet also says the smoke spread
already contains the reading's own 400-draw noise. The simulation then resamples 400 pairs on top,
so that noise is counted twice. Three more parts are undefined. Coverage cannot be shifted by
`delta_3`: the recipe has knobs for bias and SE only, and those move coverage to 0.958, not the
0.966 target. The plan does not say whether the two generators' shifts are one draw or two. It
does not say whether `V_T` and licensing enter as in `p_hat_ok`. Review 8 m3 asked for the last
point.

Computed as written on P-ok's tuning run (`qdelta.py`, `n = 1000`, overlap 1.1, 5000 repeats):

| between-sample shift | `q_delta`, either generator | binomial 95% point over 80 |
| --- | --- | --- |
| none (delta shift only) | 0.049 | 7 |
| net of the reading's own noise (0.087 SD, 0.036 on log ratio; review 8's values) | 0.156 | 18 |
| including the reading's own noise, as written (0.10, 0.05) | 0.246 | 26 |

The bootstrap upper bound raises each cap further. A perfect generator's rate is 0.0015, and the
fails are almost all on the SE ratio, which the `delta` shift moves to 1.139 against the 1.15
edge. A tool that confidently fails a fifth to a third of adequate samples passes the rule. That
tool is exactly the error the cell says is costly.

Fix: take the between-sample spread from a declared value, not from the smoke run. One choice is
the largest sigma the `O` condition admits (M1), less the reading's own noise. The smoke run then
checks that the measured spread is below that value, and reports a finding if it is not. Say
whether the shift is per sample or per generator, and how `V_T` and licensing enter. State that
coverage follows from the bias and SE shifts. Declare the cap the rule then gives, and the
confident-fail rate it fails with probability 0.9. If the cap stays above about 5 of 80, say that
the rule bounds only gross false alarms.

### M3 (major). Cell 2's centre `-log r` is on the wrong side of 1, and the spread across data sets is twice the cap

Location: section 5, cell 2, "Centre", "P-ok, size", "Reference".

The direct-simulation SE ratio `r` says nothing about the scatter of verdict-rung refits. These
refits rerun the nuisance fits on 70% of the data, and the reference
`SE sqrt((n/m - 1) n/(n - 1))` covers only the linear term. To check, `rung.py` ran the tool's
reading (`subset_reading`, `m = 700`, `R = 120`) on fresh L1 data sets at `n = 1000`:

| pipeline | data sets | geometric mean `rho_hat_D` | `1/r` | gap (log) | spread net of chi-square | rejection rate |
| --- | --- | --- | --- | --- | --- | --- |
| P-par | 107 | 1.034 (log 0.033 ± 0.014) | 0.936 | 0.099 | 0.135 | 0.43 |
| P-ok | 16 | 1.109 (log 0.103 ± 0.042) | 0.918 | 0.189 | 0.154 | 0.50 |

The gap is two to four times the 0.05 the plan treats as a finding, and its sign is reversed. The
refit scatter exceeds the linear reference even though the SE overstates the full-sample spread.
A centre error of 0.05 on the log scale already moves the expected size rate by 0.15 to 0.23 at
`r` from 1.07 to 1.11. The binomial half-width at `O = 200` is about 0.06 (`cell2.py`). So
the size rule's second part goes red on a correct tool, and "reported as a finding, not retuned
away" leaves the cell red. The first part goes red as well: the measured spread, 0.135 for P-par
and 0.154 for P-ok, is above the 0.075 cap. Section 2.2's user-facing sentence ("a rejection at
`rho` near 1 is a small excess"; 0.285 at a spread of 0.10) then understates how often the verdict
rung rejects an adequate pipeline at `n = 1000`: about half the time here. That is a finding about
the tool and its docs, not only about the cell. One caveat: `rung.py` seeds each refit as
`seed + 10^6 + r` and builds its own subsets; the tool's ladder may seed refits differently. The
P-ok row has 16 data sets, but it agrees with the P-par row in direction and size.

Fix: before the declaration, run a calibration set of P-ok and P-par data sets at the verdict rung,
disjoint from the cell's, as cell 3 does with its tuning sets. 100 P-par data sets take about 3
minutes on 4 cores, and P-ok about 12 times as long. Centre the size rule on the calibration set's
geometric mean and spread, with their sampling error carried into the interval, in place of
`-log r`. Then decide, in section 2.2 and its docs, what a verdict-rung rejection means when
adequate pipelines show a spread of about 0.15. The choice is between keeping the cap at 0.075 and
reporting the cell red as a property of the tool, or restating the rejection sentence with the
measured rate. That decision is the plan's, and it is better made now than after the run. With the
measured centre, the mutation `1.25 rho_0` sits near 1.29 to 1.39, where the power is above 0.9, so
m1 becomes moot.

### m1 (minor). Raising `O` cannot raise the mutation's power

Location: section 5, cell 2, "Power, mutation".

"The declaration raises `O` above 200 until the rule has power 0.8 against a scaling of 0.8."
`E_D[power]` at the mutation centre is the chi-square test's power at `R = 120` refits per rung,
averaged over the spread. `O` only narrows the binomial interval around it. At `r = 1.10` the
power is 0.53 whatever `O` is. It reaches 0.8 only at an SE scaling near 0.74 (power 0.84 at spread
0.05), or with more refits per rung. Since the mutation reuses P-ok's refits with the stored SE
scaled, its `rho_hat_D` is exactly 1.25 times P-ok's on each data set. The control therefore checks
the chi-square arithmetic, not new behaviour. Replace the `O` sentence with a declared scaling (or
`R`), and say that the control is computed from P-ok's runs. After M3's re-centring this is
likely moot.

### m2 (minor). Control (b) has an unstated precondition

Location: section 5, cell 1, mutation controls.

Control (b) zeroes the bias, and P-mis still reads fail wherever its SE ratio or centred coverage
fails. On L1 that is 31% of samples at `n = 1000` and 48% at `n = 4000` under a perfect generator
(`mis.py`, 2000 and 1000 draws at overlap 1.1). The control fails P-mis agreement as required,
because the agreement point is 26 of 30. On L2, or with learned-law spread pushing that share above
about 0.85, control (b) would pass, and the plan would read it as a red cell on a correct tool. Add
that each law's direct simulation gives the expected count of P-mis fails with bias at 0, and that
control (b) is read only where the 95% point of that count is below the agreement point.

### m3 (minor). The L2 search is not finite, its cost is not budgeted, and its entry test is ambiguous

Location: section 5, Law L2.

"For each `c1`, `c0` so that `P(Y = 1)` lies in [0.3, 0.5]" names a range, not a value, so the
search has no finite list of pairs. State a target, for example `P(Y = 1) = 0.4` solved by
quadrature, or a grid such as {0.3, 0.4, 0.5}. "P-ok meets its entry condition" leaves open whether
the witness is part of entry, since a missing witness only stops the nominal control from being
read. Each candidate needs direct simulations of P-ok, P-mis and P-ins at both `n`. At P-ok's
`R = 20,000` that is about 14 CPU-h a candidate, up to about 100 for seven `c1`. Screen at
`R = 2000`, confirm only the pair chosen, and add the search to the budget. The rest is computable:
L1's mean is polynomial in `(W1, W2, W3)`, so `expit(c0 + c1 m)` has a smooth quadrature.

### m4 (minor). The witness is stated per `n`, not per law and `n`

Location: section 5, true status, P-ok.

"At each `n`, at least one reading's true value is at least `1.5 delta_k` from its nominal value."
Control (a) is read on each law and `n`, so the witness and its fallback ("printed and not read")
belong to each law-and-`n` cell. On L2 (binary `Y`) nothing yet shows a witness. Also, `delta_2`
is set from a normal estimator's ratio half-width (0.069), while P-ok's own is 0.084. The
statement that "a tool off by less than `delta` is off by less than its own reading's noise" still
holds; it is only more conservative than "three quarters of the reading itself" suggests.

### N1 (nit). P-par's overlap-0.8 ratio is 1.08, and `par.jsonl` adds no draws

"1.07 at every overlap scale" is 1.067, 1.082 and 1.068. `par.jsonl` holds the same 300 seeds as
the first 300 of `par2.jsonl`'s overlap-1.1 block, so the 1500 per scale stands. The two seed
blocks at overlap 0.8 differ (1.108 and 1.034), which is within their intervals.

### N2 (nit). P-mis's bias at the declared overlap

The plan quotes P-mis at 1.8 to 1.95 SD from the tuning notes. At overlap 1.1, `mis.py` gives 1.66
SD (ratio 0.926, coverage 0.54) at `n = 1000` and 2.78 SD (0.913, 0.19) at `n = 4000`. The plan
already says the direct simulations restate the figures.

### N3 (nit). The laws module still documents rev 7.1's law, and its L2 is not the plan's

`_learner_assessment_laws.py`'s docstring gives rev 7.1's propensity (threshold, clip) and
outcome (`sin(1.5 W1)`), and `_l2_logit` is not `c0 + c1 m`. The code is uncommitted, so this is
for the implementation.

### N4 (nit). P-par's direct simulation is missing from the fit count

The direct-simulation row counts 5 pipelines. P-par's 2000 draws at `n = 1000` add 2000 fits,
which is negligible at 0.05 s.

### N5 (nit). The M2 remediation note cites "1500 draws each" for a 1500-draw pool built from two seed blocks

The pooling is fine. A reader checking the jsonl sees blocks of 1000 and 500 seeds per scale, so
name both blocks in the tuning notes.

## Review 8 findings: status

| finding | status |
| --- | --- |
| M1 | partly: `q_delta` adds the learned-law spread and is defined per sample. It takes the spread from the tool under test and counts the reading's noise twice (M2 here) |
| M2 | not resolved: the centre moved to `-log r`, which measurement contradicts (M3 here) |
| M3 | resolved: the narrower `delta`, the witness and control (a) together fail a nominal tool, verified above |
| M4 | resolved: the entry is now the band intervals plus the witness, which the tuned P-ok meets on the tuning data |
| m1 | resolved |
| m2 | adopted in form, but the closed form drops the truth term (M1 here) |
| m3 | partly: "licensed" and "confident fail" are defined; `V_T`, the generator correlation and the coverage shift are not (M2 here) |
| m4 | resolved |
| m5 | partly: the criterion and order are stated, but `c0` is a range (m3 here) |
| m6 | resolved |
| N1 to N6 | resolved (N6's figures: N2 here) |

## Commands

```
git -C /home/user/cleverly-beta-plans diff a00e5e74 99565d4d -- rows/X130/plan.md

cd /home/user/cleverly-tmle
.venv/bin/python -I /tmp/claude-0/x130-review9/groups.py     # readings, intervals and distance from nominal per tuning group (witness)
.venv/bin/python -I /tmp/claude-0/x130-review9/par.py        # P-par pooled ratio per overlap; par.jsonl is a subset of par2.jsonl
.venv/bin/python -I /tmp/claude-0/x130-review9/obound.py     # delta, the O bound with and without the truth term, O needed (M1)
.venv/bin/python -I /tmp/claude-0/x130-review9/obound2.py    # same with P-ok's own ratio noise; largest mean error passed (M1)
.venv/bin/python -I /tmp/claude-0/x130-review9/qdelta.py     # q_delta as written and variants, caps at O = 80 (M2)
.venv/bin/python    /tmp/claude-0/x130-review9/mis.py 2000 1000   # P-mis at overlap 1.1 and control (b) (m2, N2); also "1000 4000"
.venv/bin/python    /tmp/claude-0/x130-review9/rung.py <worker> [P-par|P-ok]   # verdict-rung rho_hat per data set, 4 workers, 140 s each (M3)
.venv/bin/python -I /tmp/claude-0/x130-review9/rung_read.py P-par 1.068     # geometric mean, gap, spread, rejection (M3); "P-ok 1.089"
.venv/bin/python -I /tmp/claude-0/x130-review9/cell2.py      # size and mutation rates at rho_0 = 1/r, effect of a 0.05 centre error (M3, m1)
```

Each script runs in under 3 minutes. `rung.py` ran in four parallel workers, twice for P-ok
(workers 0 to 7). Its rows are in `rung_P-par_*.jsonl` and `rung_P-ok_*.jsonl`, and `mis.py`'s in
`mis_11_*.jsonl`, all in the same directory.

## Remediation (rev 10)

| finding | decision | section changed | note |
| --- | --- | --- | --- |
| M1 | adopted | 5, cell 1 | `O = 80` kept; the bullet now states the interval SE with the truth term and the tolerances actually tested (pass half the time at 0.055 to 0.057 SD, 0.034 to 0.036, 0.012; fail with 0.9 at 0.068, 0.045, 0.015), and pass probability above 0.9999 at mean error 0 |
| M2 | adopted | 5, cell 1 | `q_delta` fixed from P-ok's direct simulation alone: bias and SE ratio moved by `delta`, coverage follows, generators independent, `V_T` at the stopping value, no spread from the tool |
| M3 | adopted | 2.2, 5 cell 2 | cell 2 measures its own centre on a disjoint calibration set (100 P-ok, 100 P-par at the verdict rung); a spread lower bound above 0.075 decides that the ladder keeps no verdict, and section 2.2 states the measured L1 scatter and that consequence |
| m1 | adopted | 5, cell 2 | the mutation is stated as an arithmetic check whose power `R = 120` sets; no fixed floor, no `O` increase |
| m2 | adopted | 5, cell 1 | control (b)'s precondition stated with the L1 values, checked per law |
| m3 | adopted | 5, L2 and budget | `c0` solved by quadrature for `P(Y = 1) = 0.4`, seven `c1` values screened at 300 draws, witness included; search in the budget |
| m4 | adopted | 5, true status | witness per law and `n`, part of P-ok's entry |
| N1 | adopted | 5 | 1.07 to 1.08, two seed blocks |
| N2 | adopted | 5, cell 1 | review 9's overlap-1.1 P-mis figures added |
| N3 | deferred to implementation | none | the laws module is uncommitted; its docstring and L2 follow rev 10 when the study is coded |
| N4 | adopted | 5, budget | P-par's direct simulation counted |
| N5 | adopted | tuning notes | the two seed blocks are named in the project's tuning notes |
