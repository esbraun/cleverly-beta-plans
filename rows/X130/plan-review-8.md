# X130 plan review 8 (rev 8)

**Verdict: amend then implement.** Plan read at `c53d30cc` ("X130 plan rev 8: study redesign
from tuning; ladder, export and checkpoint amendments", `rows/X130/plan.md` rev 8), against rev 7.1
at `b5c8d946`. The brief named plans main `a00e5e74`, but that commit is not in this clone: rev 8
is `c53d30cc` on `claude/project-thread-2q1eja`, and the local `origin/main` is `2180b77e`. The
diff read is `b5c8d946..c53d30cc -- rows/X130/plan.md`. Code is cleverly-tmle
`claude/project-thread-2q1eja` at `00a03297`, with the uncommitted
`tests/studies/_learner_assessment_laws.py`. Tuning data are the scratch `tune/*.jsonl`. Reviewer:
Opus repeat plan review, 2026-11-30. Narrow scope: the three amendments in sections 3 and 6, the
Part A study redesign in section 5, and the text either change touches.

Counts: **0 blockers, 4 majors, 6 minors, 6 nits.**

The three amendments match the code. `_learner_refusals.py` refuses the tuple `subset_fraction`
on every Part C and Part D family with the stated `IMPLEMENTATION_GAP` text, and the scalar
`subset` still runs (`refute.py:1143-1155`). The five names, plus two more (N3), are exported from
`cleverly.validation` only. `CoverageStudy` and `refute` are not in the top-level namespace either.
`CHECKPOINTED_TESTS` holds `learned_plasmode` and not `subset`, and `docs/roadmap.md` has the X130
(A2) row with its resume test. One sentence in section 1 still contradicts the ladder amendment
(m4).

The L1 numbers hold. At overlap scale 1.1, the 5th and 95th percentiles of `g` are 0.0488 and
0.9628, with 6.92% above 0.95, and the ATE is 1.2496 ± 0.0003 by Monte Carlo (exactly 1.25 by
linearity). The `delta` values follow from the margin and the `EquivalenceBands` defaults (bias
0.20, SE ratio [0.85, 1.15], coverage [0.88, 0.99]). The defects are in the P-ok rules and the cells
around them. The false-fail rule's null leaves out the learned-law spread that cell 1's power
statement assumes, so a faithful tool fails it often (M1). Cell 2 was written for a P-ok with
`rho` near 1, and the new margin admits one that is not (M2). The fidelity rule passes a tool
that ignores the law (M3). The declared P-ok misses the new margin at both `n`, by the plan's own
numbers (M4).

Scratch scripts are in `/tmp/claude-0/x130-review8/`.

## Verified rev 8 claims

| claim (plan section) | verdict |
| --- | --- |
| ladder refused `IMPLEMENTATION_GAP` X130 on Part C and D families, scalar `subset` unchanged (6) | matches `_learner_refusals.py` (`_LATER_PARTS`, `_gap`) and `refute.py:1143-1155`. The refusal's alternative names the scalar `subset`. Section 1 still says the opposite in one sentence (m4) |
| exports from `cleverly.validation` only, as `CoverageStudy` and `refute` (3) | correct: `validation/__init__.py:5-6, 69-107`; neither name is in `cleverly/__init__.py`. The code also exports `RealismTest` and `LearnerCheck` (N3) |
| `CHECKPOINTED_TESTS` adds `learned_plasmode`; the ladder's checkpoint is roadmap X130 (A2) (3) | correct: `_refute_checkpoint.py:38-45`; `docs/roadmap.md` X130 table row (A2) names "a resume test that reproduces an interrupted ladder". The module docstring's reason (shared generator, 20 draws) matches the plan's |
| L1: `g` 5th/95th percentiles 0.049 and 0.963, 6.9% above 0.95, no clip (5) | correct at `OVERLAP_SCALE = 1.1` (`law.py`: 0.0488, 0.9628, 6.92%; 0.61% below 0.01 and 0.92% above 0.99) |
| L1 ATE exactly 1.25 (5) | correct: `E[1 + 0.5 B2 + 0.4 W1] = 1.25`; Monte Carlo 1.2496 ± 0.0003 (`law.py`) |
| P-ok: degree-2 polynomial `GLM` plus extremely randomized trees (40, leaf 10); "on L1 the polynomial misses only the threshold" (5) | correct for the outcome (`_p_ok`). The propensity is pairwise interactions only, not degree 2 (N1). Every L1 term but `1(W4 > 0.3)` is in the degree-2 basis |
| neither class is a default generator's (5) | correct: the generators are additive cubic splines per arm and `HistGradientBoosting*` (`_learned_law.py:84-196`) |
| `delta = (0.10 SD, 0.07, 0.02)` is the margin-to-band distance (5, cell 1) | correct: 0.20 - 0.10; 0.92 - 0.85 = 1.15 - 1.08 = 0.07; coverage min(0.92 - 0.88, 0.99 - 0.97) = 0.02 |
| truth Monte Carlo SD for bias 0.007 SD at `R = 20,000` (5, cell 1) | correct: `1/sqrt(20000) = 0.00707` |
| `O = 80`: mean-error SE 0.011 and 0.006, half-width 0.022 and 0.011 (5, cell 1) | correct without the truth term (0.0112, 0.0056; `t_79` half-widths 0.0223, 0.0111). With the truth term the plan says it adds, the half-widths are 0.026 and 0.015 (m2) |
| P-ok tuning readings and one-generator pass probabilities (5, "Why P-ok's margin...") | broadly reproduced from the jsonl (`groups.py`, and the thread's `phat.py`). `n = 1000`, overlap 1.1 (`ok_q`): bias -0.025, ratio 1.089, `p_one` 0.23 to 0.25. Overlap 0.8: -0.031, 1.093, 0.23 to 0.26. `n = 4000` (`ok4000`, R = 300): -0.121, 0.958, `p_one` 0.29 to 0.32 against the plan's 0.34, inside the resampling noise of a 300-draw simulation. Overlap 0.8 at `R = 300` (`ok_o08`): 1.072, `p_one` 0.41. The sentence's arithmetic mixes one- and both-generator rates (m1) |
| ideal pipeline both-generator pass 0.818 | reproduced: 0.813 (one generator 0.902; `falsefail.py`, 4000 reps) |
| P-mis bias 1.8 to 1.95 SD and P-ins SE ratio 0.49 on the revised L1 at `n = 1000` (5, cell 1) | not in the scratch data at overlap 1.1. `mis_q.jsonl` (overlap 0.8, R = 200) gives P-mis bias 1.37 SD and ratio 0.88, still far outside the band. There is no P-ins file (N6) |

## Findings

### M1 (major). The false-fail rule's `q` comes from a perfect generator, so a faithful tool fails it

Location: section 5, cell 1, "P-ok, false alarms".

`q` is "the rate that resampling P-ok's direct simulation predicts (computed as `p_hat_ok` is)":
the confident-fail rate of `band_readings` on 400 pairs drawn from P-ok's own direct simulation.
That is a generator that reproduces the true law exactly. Each plasmode reading also carries the
spread of the law learned from one sample. The next bullet of the same cell assumes it: a
between-sample error SD of 0.10 SD for bias and 0.05 for the SE ratio, about twice the 400-draw
within-sample part (0.05 and 0.035).

Numbers from P-ok's tuning simulation at `n = 1000`, overlap 1.1 (`falsefail.py`). Under a
perfect generator the confident-fail rate is 0.0008 per generator, or 0.0015 per sample on either
generator. The binomial 95% point over 80 samples is 1 at `q` from 0.0015 to 0.003, and 2 at
0.006. Now add the learned-law spread the cell assumes: a bias shift with SD 0.087 SD and a
log-SE-ratio shift with SD 0.036, both centred on the truth, so the tool is faithful on average
and passes the fidelity rule. The mean count of samples with a confident fail is then 2.0, with
P(count >= 2) = 0.60 and P(count >= 3) = 0.27 (150 repetitions). The fails are per-reading rates
of 0.005 on bias and 0.010 on the SE ratio. With a bias-shift SD of 0.06 it is still
P(count >= 2) = 0.41. At the margin's bias edge, a mean shift of -0.07 SD, P(count >= 2) = 0.95.
So the rule fails a tool the fidelity rule accepts much of the time, and the reason is the
learned-law spread, not a false alarm.

Fix: put the learned-law spread into the predicted rate. For example, compute `q` from readings
shifted by the between-sample spread that the smoke samples measure, taken at its upper bound,
with the bootstrap of the 20,000 pairs on top. Or declare a cap from the fidelity tolerance: the
confident-fail rate of a tool whose readings sit at the truth with the declared spread. State the
designed red rate of the cell under that null. The definitions belong in the same sentence (m3).

### M2 (major). Cell 2's P-ok size and power rules assume `rho` near 1, which the new margin no longer gives

Location: section 5, cell 2 ("P-ok, size", "Power, mutation"); section 5, "True status".

Rev 7.1's margin (`p_hat_ok` lower bound 0.7) forced P-ok's SE ratio to about 1, so cell 2 could
read P-ok as the null of the subset test. Its size rule is the binomial interval of `E_D[power]`
at `log rho = 0`. Rev 8 admits an SE ratio anywhere in [0.92, 1.08], and the tuned P-ok has 1.089
at `n = 1000`, the cell's `n`. A conservative influence-curve SE makes the subsample scatter
smaller than the reference, so `rho < 1`. Section 2.2's test is two-sided, and it is right to
reject there. With `rho ≈ 1/SE ratio` (`cell2.py`, `R = 120`, exact chi-square):

| SE ratio | `rho` | rejection rate (spread 0 / 0.05 / 0.075) | mutation `1.25 rho`: power (spread 0 / 0.075) |
| --- | --- | --- | --- |
| 1.00 | 1.000 | 0.050 / 0.120 / 0.199 | 0.934 / 0.842 |
| 1.04 | 0.962 | 0.085 / 0.153 / 0.225 | 0.824 / 0.731 |
| 1.08 | 0.926 | 0.199 / 0.257 / 0.310 | 0.643 / 0.595 |
| 1.09 | 0.917 | 0.239 / 0.292 / 0.338 | 0.590 / 0.560 |

At the margin's edge, and at the tuned P-ok, the size reading lands outside the interval the rule
expects. The mutation's power is also below the 0.80 floor, so the cell goes red on a correct tool.
The plan says it does not assume that `rho` equals the inverse SE ratio. But the size rule assumes
`log rho = 0`, which is a stronger assumption.

Fix: read cell 2's size against the pipeline's own centre, not 0. One way is the rate implied by
P-ok's measured geometric-mean `rho_hat` and spread, with a declared bound on how far that centre
may sit from 1 (the direct simulation's `sd(psi)/E[SE]` is printed beside it already). Another is
a cell-2 entry condition on P-ok of an SE ratio within, say, ±0.02 of 1, with its own direct
simulation. Restate the mutation's expected power at `1.25 rho_0`.

### M3 (major). A tool that ignores the law passes both P-ok rules

Location: section 5, cell 1, "P-ok, the readings" and "P-ok, false alarms".

`delta` is the distance from the margin's edge to the band's edge, and the margin is a
neighbourhood of nominal. So a tool that always reports the nominal readings (bias 0, SE ratio 1,
coverage 0.95, whatever the law) has a mean error inside `±delta` over most of the admitted region.
With the truth-variance half-widths (m2), it passes when `|bias| <= 0.074` SD, `|SE ratio - 1| <=
0.055` and `|coverage - 0.95| <= 0.015`. A generator that flatters P-ok toward nominal fails the
same way, for example one smooth enough that P-ok fits it almost exactly. Its readings never
fail confidently, so it passes the false-fail rule as well. Cell 1's P-mis and P-ins rows test the
verdict on failing pipelines. No row tests that the readings track an adequate pipeline's actual
departure. That fidelity is the claim this cell states ("its readings reproduce the pipeline's
behaviour"). Under CLAUDE.md's rule for components that can vanish at the truth, it needs a
mutation control. The tuned P-ok's SE ratio of 1.09 would have been such a witness: nominal is
0.09 from it, beyond `delta` = 0.07. The new margin excludes it.

Fix: add a deliberate-mutation control to cell 1, with a red reading declared before the run. One
option is a degraded generator, such as `overlap=0.5` on the learned propensity, or a generator
that refits `m~` without the `W2 W3` and `W3 B2` products, whose P-ok readings are shown by direct
simulation to move by at least `1.5 delta_k` on one reading; the rule must fail it. Another is to
choose P-ok (or a second adequate pipeline) whose true reading sits at least `delta_k` from
nominal on one reading, inside the band, so that a nominal tool fails. Either way, add the
sentence "a tool that returns nominal readings fails this cell" with its computation.

### M4 (major). The declared L1 and P-ok miss the new entry margin at both `n`

Location: section 5, "True status" and "Why P-ok's margin is not on `p_hat_ok`".

The margin needs `|bias| <= 0.10` SD, an SE ratio in [0.92, 1.08] and coverage in [0.92, 0.97],
each with its direct-simulation interval inside. The plan's own tuning numbers, reproduced above,
give an SE ratio of 1.089 at `n = 1000`. At `R = 20,000` its interval is about ±0.01, so the ratio
is outside the margin. At `n = 4000` they give a bias of -0.121 SD with interval [-0.234, -0.008]
at `R = 300`, also outside. Overlap 0.8 gives 1.072 at `R = 300`, a reading that does not settle
the question. So rev 8 replaces an unreachable margin with one the declared design also misses,
and it gives no route to it beyond "the laws are retuned until each one does". The bias in SD units
also grows from `n = 1000` to `n = 4000` (-0.03 to -0.12). That pattern fits an `n`-independent
term, not a vanishing remainder. One candidate is the propensity truncation (m6). It should be
diagnosed before any retune, because retuning around it would move the law to suit a defect.

Fix: before the declaration, show one law and pipeline setting that meets the margin at both `n`
(a 2,000-draw direct simulation is enough to place it), and state the retune order (overlap scale,
learner settings, `g_bounds`). If none is found, size the margin from what an adequate pipeline
reaches. Then settle M2 and M3 against that setting.

### m1 (minor). The reason for dropping the `p_hat_ok` margin compares a one-generator rate with a both-generator one

Location: section 5, "Why P-ok's margin is not on `p_hat_ok`".

"A one-generator pass probability of about 0.84, above the 0.818 of an ideal pipeline's
both-generator product" compares rates of different kinds. An ideal pipeline passes one generator
with 0.902 and both with 0.813 (`falsefail.py`). Asking for a lower bound of 0.7 on `p_hat_ok`,
whose SD is 0.016 to 0.049, means a both-generator point of about 0.73 to 0.78, or 0.85 to 0.88 per
generator. That is within 0.04 to 0.09 of the ideal 0.813, a margin only a near-ideal pipeline
meets. The conclusion stands and the recomputed pass probabilities support it. Fix the sentence
to compare like with like.

### m2 (minor). The power statement leaves out the truth's Monte Carlo term, the family size and coverage

Location: section 5, cell 1, the `O = 80` bullet.

The rule adds the truth's Monte Carlo variance to the interval, but the power figures leave it
out. With it (`cell2.py`), the bias half-width is 0.026, not 0.022, and the pass probability at a
mean error of `delta/2` is 0.963, not above 0.99. The SE ratio reads 0.996 with it, and coverage
reads 0.958 at an assumed between-sample SD of 0.02, which the bullet does not state. The rule is
24 intervals: 2 generators, 3 readings, and 4 law-and-`n` cells. At `delta/2` on every reading
the family passes about half the time. State the assumed coverage SD, the family-wise pass
probability, and the error profile the power is claimed at. The five smoke samples that set `O`
give an SD whose 95% upper factor is about 2.9 (chi-square, 4 df). Size `O` at an upper bound of
that SD, not at its point.

### m3 (minor). The false-fail rule's terms are not defined in the plan

Location: section 5, cell 1, "P-ok, false alarms".

"Licensed reading" is a code term (`_learned_plasmode.py:372-393`: a reading with a verdict, at
calibrated draws), and the plan does not define it. Also undefined: whether `q` is per generator
or per sample on either generator (`1 - (1 - q_1)^2`, if the two are independent), whether the
truth draw and `V_T` enter as in `phat.py`, and which bootstrap gives the 95% upper bound (the
20,000 pairs, resampled as for `p_hat_ok`). Define all four in the rule, so the declaration can
compute `q` as written.

### m4 (minor). Section 1 still says the ladder runs wherever `subset` does, and no test pins the Part C or D ladder refusal

Location: section 1, Part D paragraph (line 124); section 4, tests 13 and 17.

"The subset ladder already runs wherever `subset` does" contradicts the section 6 table, the new
paragraph under it, and `_LATER_PARTS`. Replace it with "the scalar `subset` runs wherever it does
today, and each part adds the ladder with its own tests". Test 17 covers "each refusal of section
1", and section 1 does not list the ladder's refusal on the later families. The branch's unit
tests check it only on `AdaptiveIPTW` (`test_learner_assessment.py:511`). Add to test 13 or 17 a
tuple `subset_fraction` on an `LTMLE` fit and on a Part D family: it must raise the X130 gap, and
the scalar `subset` must still run.

### m5 (minor). L2 cannot yet be declared

Location: section 5, "Law L2".

"The declaration fixes its two constants so that the pipelines below sit where L1's do" is not a
criterion that can be computed. The code's L2 is still rev 7.1's
(`_l2_logit`: `sin(1.5 W1)`, no `W3 B2`), so no L2 tuning exists. State the criterion: P-ok inside
its margin, P-mis and P-ins outside theirs at both `n`, and a declared range for `P(Y = 1)`. State
also the order in which the constants are searched. The Gauss-Hermite truth works: L1's mean
depends on `(W1, W2, W3)` through polynomials, `W4` through the threshold, and the coins, as the
code's `truth` already sums.

### m6 (minor). P-slow's propensity bound is not the default, and the default truncates 4.8% of L1's units at `n = 1000`

Location: section 5, P-slow ("bounded to [0.01, 0.99] as every fit's propensity is").

`TMLE`'s `g_bounds="auto"` is `5/(sqrt(n) log n)` for the ATE family (`estimators/tmle.py:1231`):
0.0229 at `n = 1000` and 0.0095 at `n = 4000`. The study's `fit` passes no `g_bounds`. Under L1
the auto bound truncates 4.83% of units at `n = 1000` and 1.44% at `n = 4000`. So the sentence is
wrong for the default, and truncation is one candidate for P-ok's conservative SE and its fixed
bias (M4). State the bound each pipeline uses, and print the truncated share of each direct
simulation.

### N1 (nit). P-ok's propensity is pairwise interactions, not degree 2

Location: section 5, P-ok.

`_p_ok` uses `_interactions` (`PolynomialFeatures(2, interaction_only=True)`), which has no
squares. The true logit is linear plus `W3 B2`, so either choice represents it. Make the plan and
the code say the same thing.

### N2 (nit). The budget's per-fit rate and the reason for P-ok's `R = 20,000` are stale

Location: section 5, budget; "Pipelines".

The tuning measured P-ok at 0.8 to 0.9 s per fit at `n = 1000` and 1.66 s at `n = 4000`. The
budget uses 0.5 s and 2 s. The `R = 20,000` is now needed for the truth's Monte Carlo term in the
fidelity rule and for `q`, not for "its `p_ok`", which is only printed. Update both.

### N3 (nit). Two more exported names

Location: section 3, `validation/__init__.py` row; section 7, API bullet.

The branch also exports `RealismTest` and `LearnerCheck` from `cleverly.validation`. List them in
section 3 and in the `object-index.rst` bullet, or stop exporting them.

### N4 (nit). The docs bullets do not say the ladder has no checkpoint

Location: section 7.

`refutation.md:478, 568` and `run-time-and-memory.md:139` tell users to pass a checkpoint for long
draws. Add to the `run-time-and-memory.md` bullet that the 240-refit ladder is not checkpointed
until X130 (A2), and say which `learners()` checks it covers.

### N5 (nit). The pinned commit

The brief's `a00e5e74` is not in this clone, and rev 8 is on the thread branch, not on the local
`origin/main`. `guide/process.md` ("Revising a plan") asks for the revision on main before its
review. If main holds a squash of `c53d30cc`, record that hash in the remediation.

### N6 (nit). The pilot sentence and the quoted P-mis and P-ins readings

Location: section 5, the pilot paragraph; cell 1, the P-mis and P-ins bullet.

"Read the tool at 200 draws with its `L1` reading and still test agreement" now reads as law L1,
and "agreement" applies to P-mis and P-ins only. Write "the `L1` license level" and "P-mis and
P-ins agreement". Cite the run behind "bias 1.8 to 1.95 SD" and "SE ratio 0.49". The scratch data
hold only P-mis at overlap 0.8 (1.37 SD).

## Review 7 findings: status

Review 7's four findings were remediated in rev 7.1 and verified closed there. Rev 8 does not
reopen them. The SNMM's alternative in code is "Fit the static levels and contrasts with LTMLE or
SDR." (`_learner_refusals.py`), as the remediation says.

## Commands

```
git -C /home/user/cleverly-beta-plans diff b5c8d946 c53d30cc -- rows/X130/plan.md

cd /home/user/cleverly-tmle
.venv/bin/python -I /tmp/claude-0/x130-review8/groups.py      # status and one/both-generator pass per tuning group (verified table)
.venv/bin/python    /tmp/claude-0/x130-review8/law.py         # L1 percentiles, share above 0.95, ATE (X130_OVERLAP=1.0 for the other scale)
.venv/bin/python -I /tmp/claude-0/x130-review8/falsefail.py   # ideal pass 0.813; q under a perfect generator; per-reading confident-fail rates with spread (M1, m1)
.venv/bin/python -I /tmp/claude-0/x130-review8/cell2.py       # cell 2 rates at rho = 1/SE ratio; fidelity power with and without the truth term (M2, m2)
```

Each script runs in under 40 seconds. The truncated shares in m6 come from an inline one-liner
over `propensity` at `5/(sqrt(n) log n)`.

## Remediation (rev 9)

Rev 8 is on plans main as merge commit `a00e5e74` (plans #1140), which holds `c53d30cc`.

| finding | decision | section changed | note |
| --- | --- | --- | --- |
| M1 | adopted | 5, cell 1 | `q_delta` shifts each true value by `delta` toward its nearer band edge and adds the smoke run's between-sample spread before resampling; the perfect-generator rate is printed only |
| M2 | adopted | 5, cell 2 | size and power centred at `log rho_0 = -log r` from P-ok's `R = 20,000` run; P-par (true outcome basis) shows SE ratio 1.07 at overlap 0.6 to 1.1 (1500 draws each), so the conservative SE is the estimator's at `n = 1000`; `O` rises if the power rule cannot reach 0.8 |
| M3 | adopted | 5, true status and cell 1 | `delta` narrowed to three quarters of each reading's own half-width (0.075 SD, 0.05, 0.016); P-ok must carry a witness at least `1.5 delta` from nominal at each `n`; two mutation controls from the cell's own runs (nominal tool, truth set to the refits' mean) |
| M4 | adopted | 5, true status | P-ok's entry is now each reading's interval inside its band plus the witness, which the tuned P-ok meets; a tighter margin excludes every pipeline the study can build (P-par result) |
| m1 | adopted | 5, true status | per-generator and both-generator rates now compared like for like |
| m2 | adopted | 5, cell 1 | the `O` condition includes the truth's Monte Carlo term, the 24-interval family and coverage, with the closed-form bound |
| m3 | adopted | 5, cell 1 | "licensed", "confident fail" and `q_delta` defined operationally |
| m4 | adopted | 1, 4 (test 13) | section 1 sentence fixed; test 13 adds the Part C and D ladder refusal and the small-rung label |
| m5 | adopted | 5, L2 | L2 form, search order and entry criterion stated; no pair means L2 leaves the study |
| m6 | adopted | 5, pipelines | every pipeline uses the default bound, the truncated share is printed; a fixed 0.01 bound left P-ok unchanged |
| N1 | adopted | 5, P-ok | pairwise-interaction propensity |
| N2 | adopted | 5, pipelines and budget | measured per-fit rates; the `R = 20,000` reason restated; P-par and smoke rows |
| N3 | adopted | 3, 7 | `RealismTest` and `LearnerCheck` listed |
| N4 | adopted | 7 | `run-time-and-memory.md` bullet names the checkpoint gap |
| N5 | adopted | this table | merge commit recorded above |
| N6 | adopted | 5 | wording fixed; the P-mis and P-ins figures cite the tuning notes and are restated by the direct simulations |
