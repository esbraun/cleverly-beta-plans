# X130 plan review 10 (rev 10)

**Verdict: amend then implement.** Plan read at plans main `5e9699fc` (merge of plans #1142, which
holds `3316a0a3`, "X130 plan rev 10: remediate plan review 9"), against rev 9 at `99565d4d`. The
diff read is `99565d4d..5e9699fc -- rows/X130/plan.md`. Code is cleverly-tmle
`claude/project-thread-2q1eja` at `7ccf60bc`, with the uncommitted
`tests/studies/_learner_assessment_laws.py`. Tuning data are the scratch `tune/*.jsonl`. Review 9's
verdict-rung rows are `/tmp/claude-0/x130-review9/rung_*.jsonl`. Reviewer: Opus repeat plan review,
2026-11-30. Narrow scope: the lines rev 10 touched.

Counts: **0 blockers, 2 majors, 5 minors, 2 nits.**

Review 9's M1 and M2 are resolved in substance. The `O = 80` figures recompute, and `q_delta` no
longer reads the tool under test. M3 is resolved for the cell: cell 2 now measures its own centre.
Two new defects carry over to the implementation. First, section 2.2 leaves the ladder's verdict
open until cell 2 runs, but the evidence the plan cites already settles it. The branch's code
ships that verdict, and its sentence, which the plan's new bullet shows false. The plan names no
change to the code, tests or docs (M1). Second, the new L2 screen applies P-ok's full-`R` entry
test to 300 draws. On L1, where P-ok meets its entry, that screen passes a candidate 1% of the
time, so L2 would leave the study by a screening artefact (M2).

Scratch scripts are in `/tmp/claude-0/x130-review10/`.

## Verified rev 10 claims

| claim (plan section) | verdict |
| --- | --- |
| interval SE `s = sqrt(sigma_k^2/O + tau_k^2)` with `tau = (0.007 SD, 0.0061, 0.0015)` (5, cell 1, `O = 80`) | the form matches review 9 M1's fix. The `tau` values are review 9's, with P-ok's own ratio SD for the middle one |
| mean error 0 passes each of the 24 intervals with probability above 0.9999, at `sigma` from 1 to 1.3 times own noise | correct (`obound.py`): closed form 1.000000, 0.999999 to 0.999983 and 1.000000 for bias, ratio and coverage. A simulation with the sample SD in the t-interval agrees. The family of 24 passes with probability at least 0.9996 |
| passes half the time at 0.055 to 0.057 SD, 0.034 to 0.036, 0.012; fails with 0.9 at 0.068, 0.045, 0.015 | correct to rounding: 0.0545 to 0.0569, 0.0342 to 0.0356, 0.0116 to 0.0121; 0.0677 to 0.0685, 0.0444 to 0.0449, 0.0144 to 0.0146 |
| `q_delta` fixed from P-ok's direct simulation alone, no spread from the tool, the reading's noise once (5, cell 1, false alarms) | correct. The recipe uses only P-ok's pairs and `band_readings`, which is shared band code and not the learned plasmode. The generators are independent, `V_T` is the stopping value, and coverage follows the two shifts. Computed on the tuning pools (`qdelta10.py`): 0.042 at `n = 1000` (shifted to bias -0.100 SD, ratio 1.139) and 0.045 at `n = 4000` (-0.196, 0.908). A perfect generator gives 0.002 and 0.0008. A faithful tool carrying review 8's learned-law spread (0.087 SD, 0.036 log ratio) has a rate of 0.026 to 0.072. That is below the cap, so the rule no longer fails a correct tool. The cap is not declared, and it is sensitive (m1) |
| "measured scatter on L1": geometric mean 1.03 (P-par, 107) and 1.11 (P-ok, 16), spread 0.135 to 0.154, rejection 43% to 50% (2.2) | matches review 9's rows. Bootstrap 5% lower bounds of the spread are 0.116 (P-par) and 0.094 (P-ok) (`spread_lb.py`) |
| witness 1.07 times `1.5 delta` at `n = 4000` (5, true status) | 0.121/0.1125 = 1.075, but from 300 draws whose bias SE is 0.058 (m3) |
| control (b): P-mis fail share with bias at 0 is 0.31 and 0.48 on L1 | matches review 9's `mis.py`. The 0.85 threshold is too loose (m2) |
| P-mis at overlap 1.1: 1.66 SD (coverage 0.54) and 2.78 SD (0.19) | matches review 9 |
| P-par 1.07 to 1.08, two seed blocks | matches review 9 N1 |
| L2: `c0` solved by quadrature for `P(Y = 1) = 0.4`, seven `c1` | finite and computable. `P(Y = 1)` is strictly increasing in `c0`, so the root is unique, and `m` is polynomial in `(W1, W2, W3)` with exact sums over the threshold and coins. The screen is wrong (M2) |
| budget | cell 2: 96,000 + 12,000 + 24,000 = 132,000 fits. About 16 CPU-h, given 13 before and about 12,000 verdict-rung P-ok refits at 0.6 to 0.8 s. L2 search: 6,300 + 900 = 7,200, within "up to 9,000". Direct simulations: 112,000 + 2,000. Total 967,000 fits and 291 CPU-h, against "about 965,000" and "about 290". Correct |

## Findings

### M1 (major). The ladder's verdict is left to cell 2, though the cited evidence settles it, and the plan names no change to the verdict the branch already ships

Location: section 2.2 ("The verdict rung", "Data-to-data scatter", "Measured scatter on L1");
section 5, cell 2 (calibration set, P-ins); section 4, test 13; section 7 (`refutation.md`,
`validation-methods.md`).

The new bullet says that if cell 2 confirms a spread near 0.14, "the ladder keeps no verdict" and
the docs call it a reading. Cell 2's trigger is a 5% lower bound of the spread above 0.075. On
review 9's 107 P-par data sets that lower bound is 0.116, and on the first 100 alone it is 0.118
(`spread_lb.py`). So the no-verdict branch is all but certain. Review 9 M3 asked for this decision
"now, rather than after the run", and rev 10 defers it. Three things follow.

- The branch already ships the verdict. `refute.py:4843-4845` sets `passed = pvalue >= 0.05` on
  the ladder's first rung. `_LADDER_SENTENCE` (`refute.py:4893-4902`) tells the user that "a
  rejection at a rho near 1 is a small excess spread on this data set", which the plan's own new
  bullet calls false at L1's spread. Studies run after implementation, and no section says what
  the code, test 13 or the docs pages do in the no-verdict branch. The implementation review can
  therefore check neither shape. Section 7's `validation-methods.md` item ("the subsample ladder and
  its power") and `refutation.md`'s ladder sentence still read as a test with a verdict.
- The scalar default is left inconsistent. Section 2.2's first bullet and test 13 keep `refute`'s
  default `subset_fraction=0.7` (`R = 20`) verdict unchanged. The same rung and statistic at
  `R = 120` would then lose its verdict. At L1's measured centre and spread, a valid pipeline
  rejects at `R = 20` in 14% (P-par) to 22% (P-ok) of data sets, against 41% to 53% at `R = 120`
  (`spread_lb.py`). The plan may keep the scalar verdict, since that is existing behaviour, but it
  must say so and say why. The current text promises both "keeps its verdict" and "keeps no
  verdict" for the 0.7 rung.
- The no-verdict branch is underspecified. "The size rule is not run, and the cell's `O = 200` runs
  report rates as readings" leaves open whether P-ins's "rejection at least 0.80" and the
  mutation's binomial check still run. If they do not, cell 2 validates nothing. The report is to
  print "the measured rejection rate of a valid pipeline". That rate is the study's, measured on L1
  with P-ok and P-par at `n = 1000`, and a user's report must say so rather than present it as a
  property of the user's pipeline. "A spread that large" in 2.2 and "lower bound above 0.075" in
  cell 2 are two different triggers.

Fix: decide now, on review 9's data, that the ladder's rungs are readings. Each rung prints `rho`,
its interval and p-value, and gives no pass/fail. State the change: `_subset_test`'s `passed` for a
tuple `subset_fraction`, `_LADDER_SENTENCE`, test 13, and the section 7 pages. Say explicitly
whether the scalar default keeps its verdict, and restate 2.2's "small excess" sentence for it
with the `R = 20` rate. Keep cell 2's calibration set as the measurement that the docs quote, with
its law and `n` named. Keep P-ins's rejection rule as the cell's positive control, and keep the
mutation's check. A reading that cannot tell P-ins from P-ok has nothing left to validate.
Alternatively, keep the contingency, but write out both branches in sections 4, 6 and 7 and say
which is the implementation's default.

### M2 (major). The L2 screen applies the full-`R` entry test to 300 draws, which a pipeline like P-ok almost never passes

Location: section 5, Laws and pipelines, Law L2.

Each `c1` is screened with 300 direct-simulation draws. A pair is kept when "all three meet their
entry conditions (P-ok's witness included)". P-ok's entry requires each reading's 95% interval to
lie inside its band, and its witness requires a reading at least `1.5 delta_k` from nominal. These
conditions were set for `R = 20,000`. At 300 draws the SE-ratio interval is about ±0.1 wide, so a
ratio far enough from 1 to carry the witness (at least 1.075) has its interval cross 1.15. As a
check, `screen.py` applied the screen to L1, where P-ok meets its entry at full `R`. It resampled
300 of P-ok's tuning pairs, with the exact truth and no truth variance:

| L1 pool | `P(entry)` at 300 | `P(witness)` | `P(both)` | `P(any of 7 such candidates passes)` |
| --- | --- | --- | --- | --- |
| `n = 1000`, overlap 1.1 (400 pairs; ratio 1.089) | 0.168 (ratio not inside 0.80 of the time) | 0.687 | 0.013 | 0.089 |
| `n = 4000` (300 pairs; bias -0.121) | 0.239 (bias not inside 0.73) | 0.669 | 0.034 | 0.212 |

The plan screens at `n = 1000` only, so an L2 that behaves like L1 leaves the study with probability
about 0.9. When a candidate does pass, it was picked by noise. The text also does not say what
happens when the chosen pair fails its `n = 4000` and full-`R` confirmation. If the search then
moves to the next `c1`, each retry costs a full P-ok direct simulation (20,000 fits at each `n`,
about 4 and 9 CPU-h), which the budget's "up to 9,000" does not hold.

Fix: screen on what 300 draws can resolve. For example, screen P-mis and P-ins on their fail
probability as now, and screen P-ok on point readings: each inside its band by at least the
`R = 20,000` interval half-width, and the witness reading at least `1.5 delta_k` from nominal plus
its 300-draw SE. Alternatively, screen P-ok at `R = 2000` (7 x 2000 x 0.8 s, about 3 CPU-h). State
that a failed confirmation moves to the next `c1`, and budget one retry or say that none is made.

### m1 (minor). The false-alarm cap is undeclared and depends on how close P-ok's SE ratio sits to 1.15

Location: section 5, cell 1, "P-ok, false alarms".

Review 9 M2's fix asked the plan to declare the cap and the confident-fail rate that the rule fails
with probability 0.9. Rev 10 does not. The shift moves the ratio by `delta_2 = 0.05` toward 1.15, so
`q_delta` rises steeply as P-ok's true ratio nears the edge (`qdelta_edge.py`, `n = 1000` pool):

| P-ok true ratio | shifted | `q_delta` | cap of 80 | rule fails w.p. 0.9 at |
| --- | --- | --- | --- | --- |
| 1.07 | 1.12 | 0.013 | 3 | 0.082 |
| 1.089 | 1.139 | 0.044 | 7 | 0.143 |
| 1.10 | 1.15 | 0.068 | 9 | 0.172 |
| 1.11 | 1.16 | 0.106 | 13 | 0.229 |

The bootstrap upper bound adds to these. At `R = 20,000`, moving the ratio and bias by 1.645 of
their Monte Carlo SDs gives `q` = 0.079 and a cap of 11. At the tuned P-ok, then, the rule fails
with probability 0.9 only a tool that confidently fails about one adequate sample in six. That is
consistent with the fidelity tolerance, but the plan should say so. Declare the cap and the
fail-0.9 rate per law and `n` from the direct simulation. State that the rule bounds only false
alarms of that size. Note that where the shifted reading crosses the band edge, the rule bounds
nothing useful. Two smaller gaps: the plan does not say whether the truth fed to `band_readings`
carries its `V_T` noise (0.042 with the noise, 0.039 without), or how many bootstrap resamples
`q_delta`'s upper bound uses.

### m2 (minor). Control (b)'s threshold of "about 0.85" is where the control passes half the time

Location: section 5, cell 1, mutation controls.

The control must fail P-mis agreement, which needs a count below 26 of 30. At a fail share of 0.85
with bias zeroed, the count reaches 26 with probability 0.52, so the control passes. Below 0.71 it
reaches 26 with probability under 0.05: 0.030 at 0.70, 0.098 at 0.75 and 0.255 at 0.80. The plan
also does not say what "checks it" decides. Use review 9 m2's form: control (b) is read only where
the 95% point of the binomial count at the direct simulation's share (bootstrap upper bound) is
below the agreement point, about 0.7. L1's 0.31 and 0.48 clear it.

### m3 (minor). The witness is both an entry condition and a condition with a fallback, and at `n = 4000` on L1 it is close to a coin flip

Location: section 5, true status, P-ok.

The bullet says "where it falls short, the nominal control in that cell is printed and not read".
It also says "the witness is part of P-ok's entry condition". Entry failure means the law is
retuned ("the laws are retuned until each one's is"), so the two sentences prescribe different
actions. The case is likely to arise. The `n = 4000` witness rests on a bias of -0.121 from 300
draws, whose SE is 0.058. Only bias can carry it there: the ratio is 0.958 (distance 0.042 against
0.075) and coverage is 0.937 (0.013 against 0.024). Note too that `ok4000` and `ok_gb` share seeds,
so they are not two runs. Pick one action. The fallback (print, do not read control (a) in that
cell) costs nothing and keeps L1. If the witness stays in the entry, say what is retuned.

### m4 (minor). The 190-sample sentence that review 9 M1 asked to drop or recompute is unchanged

Location: section 5, cell 1, Terms.

"Half the half-width would need about 190 P-ok samples per cell" leaves out the truth term. With
that term, `(t + z) tau_k` alone (0.034 SD) exceeds the `delta/2` of that alternative, so no `O`
suffices (review 9 M1). The remediation table marks M1 adopted, but this sentence was not changed.
Drop it, or replace it with the reason in the `O = 80` bullet: the truth term does not shrink
with `O`.

### m5 (minor). Cell 2 has a band where neither branch is clean

Location: section 5, cell 2, calibration set and P-ok size.

The no-verdict branch needs the calibration spread's 5% lower bound above 0.075. The size rule's
first part needs the cell's spread to be at most 0.075. A pipeline whose spread is near 0.09 to 0.1
has a lower bound below 0.075 and a point estimate above it. The calibration set then sends it to
the rules, and the rules go red on a correct tool. If M1 is fixed by deciding now, this goes away.
Otherwise use the same statistic for both decisions, for example the point estimate, or the upper
bound in the size rule.

### N1 (nit). The 1.3-times-own-noise trigger is likely to fire, and harmlessly

Review 8's learned-law spread puts the between-sample SD near 1.9 times own noise for bias (0.10
against 0.052) and 1.5 times for the ratio. P-ok's own ratio noise is 0.043, not 0.035. The
declaration will therefore recompute. At twice own noise, a mean error of 0 still passes each
interval with probability above 0.997, so the design holds. The plan could state the 0.043 and
say the trigger is expected.

### N2 (nit). Tolerance rounding

The fail-0.9 points for the ratio and coverage are 0.0444 to 0.0449 and 0.0144 to 0.0146. The plan
rounds them to 0.045 and 0.015, and the bias half-pass point of 0.0545 to 0.055. These are fine to
two figures, but the docs that quote the tested tolerances should use the declaration's recomputed
values.

## Review 9 findings: status

| finding | status |
| --- | --- |
| M1 | resolved. The figures recompute (`obound.py`), but the 190-sample sentence remains (m4 here) |
| M2 | resolved in substance: no spread from the tool, the noise counted once, generators, `V_T` and coverage defined. The cap and fail-0.9 rate are not declared (m1 here) |
| M3 | resolved for the cell: a calibration set measures the centre. The verdict decision it asked for is deferred (M1 here) |
| m1 | resolved |
| m2 | adopted, with a threshold too loose (m2 here) |
| m3 | the search is finite and budgeted. The screen is wrong (M2 here) |
| m4 | adopted. It conflicts with the fallback sentence (m3 here) |
| N1, N2, N4 | resolved |
| N3 | deferred to implementation, as stated |
| N5 | tuning notes, not checked here |

## Commands

```
git -C /home/user/cleverly-beta-plans diff 99565d4d 5e9699fc -- rows/X130/plan.md

cd /home/user/cleverly-tmle
.venv/bin/python -I /tmp/claude-0/x130-review10/obound.py        # O = 80: s, pass at 0, half-pass and fail-0.9 points (M1 check)
.venv/bin/python -I /tmp/claude-0/x130-review10/qdelta10.py      # q_delta as rev 10 defines it, caps, faithful tool with spread (m1)
.venv/bin/python -I /tmp/claude-0/x130-review10/qdelta_edge.py   # q_delta against P-ok's true ratio; R = 20,000-scale upper bound (m1)
.venv/bin/python -I /tmp/claude-0/x130-review10/spread_lb.py     # calibration spread lower bound on review 9's rows; R = 20 vs 120 rates (M1, m5)
.venv/bin/python -I /tmp/claude-0/x130-review10/screen.py        # the L2 screen applied to L1's P-ok at 300 draws (M2)
python -c "from scipy import stats; print(stats.binom.sf(25, 30, 0.85))"   # control (b) threshold (m2)
```

Each script runs in under 3 minutes. `qdelta10.py`'s bootstrap on a pool of 300 to 400 pairs gives
upper bounds of 0.58 to 0.67, which do not represent the study's 20,000-pair pool.
`qdelta_edge.py`'s shifted-pool bound is the one quoted.

## Remediation (rev 11)

| finding | decision | section changed | note |
| --- | --- | --- | --- |
| M1 | adopted | 2.2, 4 (test 13), 5 cell 2 | decided now from review 9's data: a ladder gives no verdict at any rung; `_LADDER_SENTENCE`, the tuple path and the docs change accordingly; cell 2 becomes a readings cell with the P-ins separation rule and the arithmetic check; the scalar 20-refit default keeps the verdict its own study licenses, and the 14% to 22% L1 rate is reported to the coordinator for that study's owner |
| M2 | adopted | 5, L2 and budget | screen on point values at 300 draws; failing a full-`R` confirmation moves to the next screened pair, up to two; both in the budget |
| m1 | adopted | 5, cell 1 | the cap per law and `n` and the 0.9-fail rate are declared; L1 figures quoted |
| m2 | adopted | 5, cell 1 | threshold 0.7 |
| m3 | adopted | 5, true status | witness is an entry condition at `n = 1000` only; at `n = 4000` the print-and-don't-read fallback applies |
| m4 | adopted | 5, cell 1 | the 190-sample sentence is removed |
| m5 | moot | 5, cell 2 | the calibration decision rule is gone with M1 |
| N1, N2 | adopted | as the review file states | |
