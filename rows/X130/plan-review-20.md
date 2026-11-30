# X130 plan review 20 (rev 26)

**Verdict: revise.** No blockers. There is 1 major, 4 minors and 4 nits. Rev 26 remediates
review 19's three majors in substance. Control (a)'s verdicts, the per-cell labels, the P-mem
figures and the updated phase 0 figures all check out against `summary.txt`, and the L2 P-mis
pilot is reported with the right counts. Its conclusion also follows: the pooled level part
cannot reach 105 of 120. The open problems:

- **The P-mis prediction paragraph understates what the L2 pilot shows (M1).** On L2 at
  `n = 1000`, the plasmode reads P-mis as an adequate pipeline. The mean bias reading is -0.07
  and -0.02 SD against a true +0.68, coverage reads about 0.95 against a true 0.872, and the one
  confident fail has the wrong sign. That is a missing detection, not a low rate of detection, and
  it is what Eric decides on.
- **Control (a') is not what the plan says it is (m2).** As defined, its verdict is fixed by the
  real tool's own fidelity result, and it can turn red spuriously.
- **Wording and stale text (m1, m3, m4, nits).** The "Monte Carlo fail" label is stated as a
  certainty. The smoothing control in cell 1 was not updated. A few superseded figures and
  sentences remain.

I read rev 26 (`635af63a`) and `git diff HEAD~2 -- rows/X130/plan.md` (revs 25 and 26), review 19
and its remediation table, the `progress.md` entries, and from `guide/` the "Red cells" and
"Never game" sections of `studies.md` and all of `process.md`. The data I read:

- `/mnt/project-files/x130/phase0/out-L1/summary.txt` and `out-L2/summary.txt`;
- `out-L2/L2_c0.5_P-ok_n1000.jsonl`, for the screen-draw split;
- `/mnt/project-files/x130/l2-pmis-pilot/` (`run.py`, `n1000.jsonl` and `n4000.jsonl`);
- the study code, `/mnt/project-files/x130/study-code/_learner_assessment_rules.py` (`fidelity`,
  `nominal_control`, `witness`, `DELTA`) and its copy on cleverly-tmle
  `claude/project-thread-2q1eja`;
- `EquivalenceBands` in cleverly-tmle `src/cleverly/validation/_readings.py`.

Reviewer: Opus plan review, 2026-11-30.

Counts: **0 blockers, 1 major, 4 minors, 4 nits.**

## Review 19 findings

| finding | remediated | note |
| --- | --- | --- |
| M1 | yes, with m1 and m2 below | `1.5 delta` witness withdrawn from entry; verdicts computed and labelled; rev 25's L1 relabel reverted; n = 4000 fallback gone. The "Monte Carlo" label overclaims (m1); (a') is misdescribed (m2); `witness()` is still in the study code and the screen sentence (N3, N4) |
| M2 | in True status only | Cell 1's smoothing-control text still puts the coverage rise in the claim and does not say L1 only (m3) |
| M3 | yes, with M1 below | Pilot run on L2 (12 samples); counts correct; prediction recorded and sent to Eric; neither L2 nor `L` changed |
| m1 | yes | Control (a): fidelity and P-ins agreement read, P-mis agreement printed only |
| m2 | mostly | Phase 0 figures in, entry computation recorded; some stale figures remain (m4, N2) |
| N1 | yes | First 300 draws 1.0769, fresh 19,700 1.0767 (I recomputed both) |
| N2 | yes | |
| N3 | yes | At 0.4, P-ok's 300-draw readings were in band and P-mis and P-ins passed their screen; only the point check failed |

## Checks that hold

| claim (rev 26) | data | holds |
| --- | --- | --- |
| P-ok SE ratio 1.044 (1.034 to 1.055) and 0.977 on L1, 1.077 (1.066 to 1.088) and 0.990 on L2; bias within 0.03 SD; coverage 0.936 to 0.949 | 1.0441 (1.0336, 1.0548), 0.9774, 1.0768 (1.0658, 1.0878), 0.9899; largest bias 0.0132; coverage 0.9358 to 0.94875 | yes |
| P-mis bias 1.62, 2.80 (L1), 0.68, 1.19 (L2); P-ins ratio 0.577, 0.606 (L1), 0.569, 0.582 (L2) | 1.624, 2.801, 0.681, 1.190; 0.5771, 0.6065, 0.5693, 0.5818 | yes |
| P-par 1.048 at 2000 draws | 1.0477 (1.015 to 1.082) | yes |
| P-mem on L2: bias 0.122 (0.078 to 0.166) and 0.143 (0.099 to 0.187), ratio 0.947 and 0.916, coverage 0.919 and 0.911; on L1 bias 0.387 and 0.536, coverage 0.882 and 0.879 | as quoted | yes |
| Control (a) fails fidelity in all four cells, on the readings named | see the table below | yes |
| Departure (`abs(e) - t tau > delta`) only on L2 at 1000 | 0.0656 > 0.05 there; 0.0334 < 0.05 (L1 1000 ratio), 0.0101 and 0.0107 < 0.016 (coverage at 4000) | yes |
| L2 pilot: seeds 301 to 308 and 301 to 304, slope 0.5, 1 of 8 and 1 of 4 confident fails, the `n = 1000` one through a negative bias, bias readings -0.31 to 0.38 | seed 307 smooth bias -0.306 (-0.408, -0.205); seed 302 (4000) rough bias 0.379 (0.277, 0.481); range -0.306 to 0.379 | yes |
| `run.py`'s confident-fail event matches the plan's | a licensed reading's interval wholly outside its band, either generator | yes |
| Pooled level part (105 of 120) fails whatever L1 gives | needs at least 45 of 60 from L2. With independent Beta posteriors per cell from 1 of 8 and 1 of 4 (Jeffreys or uniform prior), P(at least 45 of 60) is 0.0001 | yes, and it can be stated with that number |
| Control (a) must fail P-ins agreement and the separation part | nominal intervals (SE ratio 1 +- about 0.07, bias 0 +- 0.10, coverage 0.95 within its band) sit inside every band, so no sample fails | yes |

Control (a), recomputed with `tau = (upper - lower) / 3.92` from the 20,000-draw intervals and
`t(0.975, 79) = 1.990` (`delta = 0.075, 0.05, 0.016`, `fidelity` in the study code):

| cell | reading that fails | `e` | interval | `abs(e) - t tau` | label |
| --- | --- | --- | --- | --- | --- |
| L1, 1000 | SE ratio | -0.0441 | [-0.0549, -0.0334] | 0.0334 | Monte Carlo |
| L1, 4000 | coverage | +0.0136 | [+0.0101, +0.0171] | 0.0101 | Monte Carlo |
| L2, 1000 | SE ratio | -0.0768 | [-0.0880, -0.0656] | 0.0656 | departure |
| L2, 4000 | coverage | +0.0142 | [+0.0107, +0.0177] | 0.0107 | Monte Carlo |

Every other reading passes in each cell. The plan's figures (`e = -0.044`, -0.055 to -0.033;
`e = +0.014`, upper ends 0.017 and 0.018; `e = -0.077`, -0.088 to -0.066) match.

## Findings

### M1 (major). The L2 pilot shows the plasmode reads P-mis as adequate at `n = 1000`; the prediction paragraph reports a low rate instead

Location: section 5, cell 1, "Prediction from phase 0 (review 19, M3)".

The paragraph's numbers are right, and so is its conclusion, but it leaves out the summary that
matters. Per generator, the mean point readings over the pilot samples with their 95%
t-intervals, beside P-mis's true values:

| `n` | generator | bias (true 0.68 / 1.19) | SE ratio (true 0.974 / 0.959) | coverage (true 0.872 / 0.739) |
| --- | --- | --- | --- | --- |
| 1000 | smooth | -0.072 (-0.176, 0.032) | 1.023 | 0.947 |
| 1000 | rough | -0.019 (-0.095, 0.058) | 1.040 | 0.952 |
| 4000 | smooth | -0.036 (-0.243, 0.171) | 0.991 | 0.943 |
| 4000 | rough | +0.203 (-0.004, 0.411) | 1.044 | 0.949 |

At `n = 1000`, then, the plasmode reads P-mis as a nominal pipeline. Its mean bias is zero or
slightly negative, against a true +0.68 SD. Its coverage reads 0.95, against a true 0.872 that
lies outside the band. The smooth generator reads no bias at `n = 4000` either. This is not the
proportional understatement the L1 pilot showed (about 0.15 to 0.35 of the truth), and "at rates
like these" invites the reader to treat it as one. Three consequences belong in the paragraph:

1. **The one `n = 1000` confident fail is not evidence of detection.** It is a wrong-signed bias
   reading (-0.31) on a pipeline whose bias is positive, and the reading's mean sits at zero. It
   is the kind of event P-ok's false-alarm cap allows (up to about 7 to 13 of 80). The rule counts
   it, as declared, and it should, since a fail is what the user sees. But the paragraph should
   not present "1 of 8" as a weak detection rate.
2. **The separation part fails on L2 at `n = 1000` as well as the level part.** That cell needs
   at least 5 of 30 confident fails above P-ok's bound, even at 0 P-ok false alarms. The pilot
   puts the chance of that near a coin flip (0.46 to 0.58 under the two priors above). If P-ok
   false-alarms at the rate its cap allows, the chance is lower. The plan names only the level
   part.
3. **The question to Eric is mis-framed.** As written, it reads as "the merge condition will fail
   at `L = 0.8`". The data say more: on L2 at `n = 1000` the tool does not see P-mis's
   misspecification at all, by bias or by coverage. That bears directly on the two options in the
   fail branch, withdrawing the plasmode from Part A or redesigning it. It also bears on section 1's
   sentence that tool 1 "may understate that bias". On this pilot it reads no bias on L2 at
   `n = 1000`.

This is not a request to change L2, `L` or any rule. Rev 26 is right that neither changes, and
the screen chose slope 0.5 before the pilot ran.

Fix (no new runs):

- Add the mean-reading table above to the paragraph, with P-mis's true values beside it.
- Say that the `n = 1000` confident fail is wrong-signed and comparable to P-ok's false-alarm
  allowance.
- State the predicted chance of each part: level part about 0.0001 pooled; L2 `n = 1000`
  separation part about 0.5 at best.
- Put the "reads as adequate" finding to Eric along with the predicted fail.
- Note in section 1's tool 1 sentence, or in an open question, that "may understate" is pending
  the study and that the L2 pilot read no bias at `n = 1000`.

### m1 (minor). The "Monte Carlo fail" label and "P-ok's true readings lie within `delta` of nominal" state a point estimate as a fact

Location: section 5, True status, "Control (a) against P-ok's fidelity"; the retuning paragraph.

In the three cells labelled Monte Carlo, the 95% interval of `e` crosses `delta`. Its upper
magnitude is 0.0549 against 0.05, 0.0171 against 0.016, and 0.0177 against 0.016. A larger `R`
would therefore remove the fail only with probability about 0.86, 0.92 and 0.86 (normal
approximation, `(delta - abs(e)) / tau`), not with certainty. For the same reason, "P-ok's true
readings lie within `delta` of nominal" on L1 and on L2 at 4000 is a point-value statement. The
data show only that P-ok is not shown to depart by more than `delta`. The docs sentence the plan
commits to would repeat that overclaim. Separately, "P-ok is not retuned: control (a) fails on
every cell as it stands" gives as its reason fails that the plan itself labels as resting on the
truth's Monte Carlo term. The real reasons are those of review 19's options section. Three folds
would not create a departure at `n = 4000`, and on L2 they would push a ratio of 1.077 toward the
1.15 edge.

Fix: rename the label "not shown to depart", defined as an interval of `e` that crosses `delta`.
Give the three point values with their intervals. Word the docs sentence as "P-ok's point readings
lie within `delta` of nominal, and a departure beyond `delta` is not excluded". Replace the
retuning sentence's reason with the substantive one.

### m2 (minor). Control (a') is fixed by the real tool's own fidelity result, and it can go red spuriously

Location: section 5, True status (control (a') sentence); cell 1, mutation controls.

Let a reading's real mean error be `m` and its interval half-width `h = t s`. The real tool passes
when `-delta + h <= m <= delta - h`. The shifted tool passes when `m + 1.5 delta + h <= delta`,
that is, when `m <= -0.5 delta - h`. Both can hold only if `h <= delta / 4`. The truth term alone
puts `t tau` at 0.011 to 0.014 for the SE ratio and bias, against `delta / 4` of 0.0125 and
0.019. Coverage's 0.0034 is just under its 0.004. With the tool's between-sample scatter added
(cell 1's `O = 80` paragraph), `h` exceeds `delta / 4` in practice. Wherever the real tool passes
a reading, then, (a') fails by arithmetic. It adds nothing about the rule's power beyond the
operating characteristic the plan already computes (fail probability 0.9 at 0.068, 0.045 and
0.015). The plan's claim that "it reads the rule's power independently of P-ok's distance from
nominal" is not true, and review 19 described it the same wrong way.

Where the real tool fails a reading with a negative mean error (`m < -delta + h`), the `+1.5 delta`
shift moves it back toward zero and can pass. Under "a control that passes is a red cell", that is
a second, spurious red caused by the tool's real error, not by the rule.

Fix: either drop (a'), or keep it as an implementation check that the fidelity code responds to a
shift, worded as such. In the second case:

- shift by `1.5 delta_k` in the direction of the real tool's mean error, or recentre the errors on
  `+-1.5 delta_k`;
- print it, without reading it, on any reading the real tool already fails;
- remove the power claim.

### m3 (minor). Cell 1's smoothing control was not updated for M2

Location: section 5, cell 1, "Control, the smoothing reason"; the cell 1 budget row.

True status now says the control is read on L1 only and rests on the bias reading and the
agreement drop, with coverage printed. Cell 1's own text, which the declaration copies, still
says "the claim tested is that ... the tool's coverage reading for P-mem rises toward its band
without smoothing, and its agreement with P-mem's true status drops by at least 0.2". It does not
say L1 only. The budget row still runs P-mem in both covariate modes on L2. With no rule on L2,
the `covariates="empirical"` half there (2 generators x 30 x 400 x 2 `n`, 48,000 fits) buys only
a printed reading.

Fix: in cell 1, state the claim as the bias reading and the agreement drop on L1, with the
coverage rise printed, and add "read on L1 only; on L2 P-mem is adequate (True status) and its
samples are printed". Say whether L2 keeps both covariate modes and why, or drop the empirical
mode there and update the budget.

### m4 (minor). The L1 pilot paragraph still says L2 is not measured

Location: section 5, cell 1, the paragraph beginning "The pilot checks the timing".

"L2 and `n = 4000` (true bias 2.78 SD) are not measured" is now false for L2, and 2.78 is
superseded by 2.80. "Against its true 1.66 SD" compares the L1 pilot with review 9's tuning
figure, but phase 0 gives 1.62. The sentence modelling all four P-mis agreement cells ("green with
probability about 0.03 to 0.3") rests on L1 rates. On L2, agreement events are driven by reading
noise around nominal (M1), so the L1 rate does not carry over.

Fix: replace the sentence with a pointer to the phase 0 prediction paragraph, and use 1.62 and
2.80. State that the four-cell agreement figure is an L1 extrapolation, and that on L2 the pilot
gives no basis for it.

### N1 (nit). "SE ratio and coverage readings inside their bands" holds for the point readings only

Four SE-ratio intervals in the pilot cross 1.15: seed 303 smooth and seed 304 rough at 1000, and
seeds 301 and 302 rough at 4000. None lies wholly outside. Write "point readings".

### N2 (nit). The `O = 80` paragraph keeps tuning-era `tau`

It gives `tau` as 0.007, 0.0061 and 0.0015. Phase 0's intervals give 0.0071, 0.0050 to 0.0056,
and 0.0016 to 0.0017. The operating characteristic figures that follow were computed from the
old values. Say that the declaration recomputes them from phase 0, as rev 26 already does for the
caps.

### N3 (nit). The screen sentence and the budget still describe a search in progress

Section 5's L2 paragraph still states the screen's criterion with the witness, then withdraws it in
a parenthesis. The budget still carries "a second full-`R` confirmation if the first fails".
Slope 0.5 is confirmed, so state the search as done and drop the conditional confirmation from
the budget. Also say in one sentence why L2 stays at 0.5 though the criterion that ruled out 0.4
is withdrawn: the screen ran as declared, and re-screening now would choose a law after seeing
data.

### N4 (nit). The study code still carries `witness()` and has nothing for the new control logic

`tests/studies/_learner_assessment_rules.py:275` on the row branch still defines and exports
`witness()`. No function computes control (a)'s labelled verdict or control (a'). Review 19's M1
asked for `witness()` to be removed or redefined. Name the change for the declaration: remove
`witness()`, and add a function that returns control (a)'s verdict and label per cell and,
if (a') is kept, its function. Each needs a unit test with a nonzero witness. For the label, use a
case on each side of `delta`.

### N5 (nit). "Also understated" for P-ins reads backwards

"The pilot read P-ins's SE ratio at 0.67 to 0.71 against a true 0.577, also understated." The
reading is higher than the truth, so what is understated is the shortfall, not the ratio. Write
"its shortfall also understated".

## Commands

```
cd /home/user/cleverly-beta-plans
git diff HEAD~2 -- rows/X130/plan.md rows/X130/progress.md
cat /mnt/project-files/x130/phase0/out-L1/summary.txt /mnt/project-files/x130/phase0/out-L2/summary.txt
# control (a): e = nominal - true, tau = (upper - lower)/3.92, interval e +- t(0.975,79) tau, against DELTA
.venv/bin/python -I nom.py out-L1/summary.txt out-L2/summary.txt
# screen-draw split: SE ratio of draws < 300 and >= 300 in L2_c0.5_P-ok_n1000.jsonl
# L2 pilot: per-sample readings against EquivalenceBands (bias +-0.2, ratio 0.85-1.15, coverage 0.88-0.99),
# means and t-intervals per n and generator, from l2-pmis-pilot/n1000.jsonl and n4000.jsonl
# predictive: p1 ~ Beta(1+a, 7+a), p2 ~ Beta(1+a, 3+a), a in {0.5, 1}; X_i ~ Bin(30, p_i); P(X1+X2 >= 45), P(X1 >= 5)
grep -n "witness" /home/user/cleverly-tmle/tests/studies/_learner_assessment_rules.py
```

## Remediation (rev 27)

Eric withdrew the learned plasmode from Part A on 2026-11-30, after M1's reading went to him with
the decision card. Rev 27 records the decision, keeps section 2.1 and cell 1 unedited as A3's
record, and narrows Part A's study to cells 2 and 3. Findings on cell 1 are therefore moot for
Part A; A3's plan revision starts from them.

| finding | action |
| --- | --- |
| M1 | Adopted. The mean-reading table (bias, SE ratio and coverage per `n` and generator) and the finding that the plasmode reads P-mis as adequate on L2 are in the rev 27 paragraph under the principles, and went to Eric before his decision. |
| m1 | Moot for Part A (control (a) belongs to cell 1). Kept in A3's record for its revision. |
| m2 | Moot for Part A (control (a') belongs to cell 1). A3's revision drops or redefines it. |
| m3 | Moot for Part A (the smoothing control and P-mem belong to cell 1). |
| m4 | Moot for Part A (the L1 pilot paragraph belongs to cell 1). |
| N1, N2, N3, N5 | Moot for Part A (cell 1 and the L2 search). |
| N4 | Deferred to the cells 2 and 3 rewrite of the study code (corrected in rev 28, review 21 m3): `witness()` and the other cell 1 functions (`plasmode_sample`, `fidelity`, `q_delta`, `false_alarm_cap`, `agreement_floor`, `nominal_control`, `control_b_readable`) leave with it. |
