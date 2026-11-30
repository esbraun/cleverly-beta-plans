# X130 plan review 11 (rev 11)

**Verdict: implement.** This review is clean: it has no blockers or majors, and its minors and
nits can be fixed without a further review. I read the plan at plans main `f6e7a957` (merge of
plans #1143, which holds rev 11), against rev 10 at `5e9699fc`, using the diff
`5e9699fc..f6e7a957 -- rows/X130/plan.md`. The code is cleverly-tmle `claude/project-thread-2q1eja`
at `7ccf60bc`. The working tree also holds uncommitted edits in progress to `refute.py`,
`test_learner_assessment.py`, `nuisance-learners.md` and `validation-methods.md`, which already
carry rev 11's ladder decision. Tuning data are the scratch `tune/*.jsonl`, and review 9's
verdict-rung rows are `/tmp/claude-0/x130-review9/rung_*.jsonl`. Reviewer: Opus repeat plan review,
2026-11-30. The scope is narrow: the lines rev 11 touched.

Counts: **0 blockers, 0 majors, 4 minors, 3 nits.**

Review 10's M1 and M2 are resolved. The ladder now gives no verdict, and sections 1, 2.2, 4
(test 13), 5 (cell 2) and 6 agree on that. The plan names the code change (`_LADDER_SENTENCE`, and
`passed` on the tuple path), and the working tree implements it in that shape. Cell 2's P-ins
separation rule has power near 1 for any P-ins whose `rho` centre is 1.4 or more. Below that, the
declared retune covers it. The new L2 screen passes an L1-like candidate in 0.55 to 0.60 of
screens, and at least one of seven such candidates passes in more than 0.99. The budget
recomputes. What remains is wording: 2.2 still uses verdict language for the ladder, section 7
was not brought into line, the scalar-default sentence overstates what a user would see on L1,
and the false-alarm cap quoted for L1 uses the point value of `q_delta`, not its upper bound.

Scratch scripts are in `/tmp/claude-0/x130-review11/`.

## Verified rev 11 claims

| claim (plan section) | verdict |
| --- | --- |
| a ladder (tuple `subset_fraction`) gives no verdict at any rung; `_LADDER_SENTENCE` drops the verdict and "small excess" sentences; the tuple path never sets `passed` (2.2, test 13) | consistent with sections 1 (item 3: "reports the scatter ratio at each, with its interval"), 2.6, 4, 5 cell 2 and 6. In the code, a one-rung tuple is also a ladder (`subset_ladder=isinstance(subset_fraction, (tuple, list))`, `refute.py:2144, 5669`), so `learners()` below `n = 800`, which passes `(0.7,)`, gets no verdict either. That matches "at any rung". The working tree's `_subset_record` sets `passed` only when `not ladder`, and adds `_LADDER_WITHHELD` and a new `_LADDER_SENTENCE` that drops both sentences |
| the scalar default, 20 refits at 0.7, keeps the verdict its own registered study licenses (2.2) | accurate. `_resolve("subset", "rho", fit, replicate_count)` licenses only where a registry row covers the configuration at its replicate count. The `subset` rows come from `refuter_calibration_point` cells T1, T2 and D1 (`_interpretation.py:1190-1218`): GLM nuisances, `n = 2000`, `R = 20`. The 120-refit ladder was never licensed. But see m3 |
| L1 rates at `R = 20`: about 14% to 22% (2.2) | 0.141 (P-par: centre 1.03, spread 0.135) and 0.220 (P-ok: 1.11, 0.154). At `R = 120` the rates are 0.406 and 0.533 (`r20.py`) |
| "5% lower bound for P-par 0.116" (2.2) | matches review 10's `spread_lb.py` |
| cell 2 P-ins rule: rate above P-ok's, 95% intervals disjoint, at least 0.80, `O = 200` each | power computed with Clopper-Pearson intervals, P-ok at 0.45 to 0.65 (review 9: P-ok 0.50 on 16 data sets, P-par 0.43 on 107), and P-ins as `log rho_D ~ N(mu, s^2)` with the chi-square reading at `R = 120` (`pins_power.py`). At a P-ins centre of 1.4 or more, the rule passes with probability 1.000 at spread 0.10 or 0.15. At a centre of 1.3, with spread 0.15, expected power is 0.81 and the rule passes 0.64 to 0.67 of the time, because the 0.80 floor binds. At spread 0.10 it passes 0.997 or more of the time. P-ins's direct-simulation SE ratio of 0.49 suggests a centre near 2, and the pilot-and-retune clause covers a low one. The disjointness clause is redundant while P-ok's rate is below about 0.7, and it does no harm |
| cell 2 arithmetic check: SE scaled by 0.8 moves `rho` by exactly 1.25 | true: `rho` is linear in `1/SE` (as in `refuter_calibration_point.rescaled_subset`), and no fit is needed |
| L2 screen on point values at 300 draws (5, Law L2) | applied to L1 at `n = 1000` (`screen11.py`, 4000 resamples of 300 tuning pairs, exact truth). For P-ok, all point readings fall inside their bands 0.860 and 0.736 of the time (pools `ok_q` 1.1 and `ok_gb`), and the witness point is at least `1.5 delta` 0.688 and 0.866 of the time, carried mostly by the ratio. Both hold 0.548 and 0.602 of the time, so at least one of seven identical candidates passes 0.996 and 0.998 of the time. The `n = 4000` pool gives 0.577 for reference, though the screen does not run there. P-mis (bias 1.66 SD) passes its clause with probability 1.000, and P-ins (ratio 0.49) clears its own by a wide margin. Review 10's 0.089 is now above 0.99 |
| a failed confirmation moves to the next screened pair, up to two, budgeted (Law L2, budget) | stated. The second confirmation's budget names P-ok, P-mis and P-ins only (N2) |
| witness: entry at `n = 1000`; at `n = 4000` checked at `R = 20,000`, print-and-don't-read fallback (5, true status) | resolves review 10 m3. It agrees with control (a) ("must fail P-ok's fidelity rule at each `n` (P-ok's witness, above)") and with the L2 screen, which checks the witness at `n = 1000` only |
| control (b) threshold about 0.7; "at 0.85 the control would pass about half the time" | `P(count >= 26 of 30)` is 0.030 at 0.70 and 0.524 at 0.85. Correct |
| cap per law and `n` quoted for L1 (5, cell 1, false alarms) | the 95% point of `Bin(80, q)` is 7 at `q` from 0.042 to 0.045, and 13 at 0.106. Those are caps at the point `q`, but the rule sets the cap at `q`'s bootstrap upper bound (m4) |
| 190-sample sentence removed | yes |
| budget | fits: 640,000 + 114,000 + 68,000 + 120,000 + 6,300 + 48,000 + 4,000 = 1,000,300 ("about 1,000,000"). CPU-h: 222 + 39 + 10 + 14 + 18 + 1 = 304. Cell 2 is (200 + 200 + 100) x 240 = 120,000. P-ok's 48,000 subsample refits are at `m = 700` and `200`, at most 0.8 s each, so at most 10.7 h. P-par's 24,000 take 0.36 h at 0.054 s (tuning timing). Review 10 accepted 13 h for the older 108,000-fit mix, so 13.2 h now, and "about 14" holds. L2: the screen is 2,100 P-ok fits at 0.8 s (0.5 h) plus 4,200 faster fits. The confirmation is P-ok's 20,000 x 0.8 s + 20,000 x 1.7 s = 13.9 h, plus P-mis and P-ins at 2,000 per `n` (8,000 fits, at most 2.8 h). That is about 18 at most. Correct |

## Findings

### m1 (minor). Section 2.2 still describes the ladder's top rung as a verdict, and keeps the "small excess" sentence the code is told to drop

Location: section 2.2, bullets "The verdict rung", "Data-to-data scatter"; section 5, cell 2.

The decision is stated, but the surrounding text still speaks of a verdict. The first bullet is
headed "The verdict rung is the largest fraction in the ladder" and goes on: "So the verdict tests
one hypothesis". The "Data-to-data scatter" bullet ends: "The report says so: a rejection at a
`rho` near 1 is a small excess on this data set". Two bullets later the plan says
`_LADDER_SENTENCE` drops exactly that sentence, because at L1's spread it is false. Cell 2 says
"the verdict rung 0.7" three times. A reader, or the docs written from 2.2, can take these
passages as the ladder's behaviour. Fix: call it the top rung, or the 0.7 rung. Reword "the verdict
tests one hypothesis" as what `rho` at that rung reads, as the working tree's new sentence already
does. Restate the scatter bullet's last sentence so that it refers only to the scalar `subset`
(`R = 20`, licensed rows), or delete it.

### m2 (minor). Section 7 was not brought into line with the decision, and `refutation.md`, whose sentence the decision falsifies, is missing from 2.2's docs list

Location: section 7 (`refutation.md`, `validation-methods.md`); section 2.2, "Docs:".

Review 10 M1 named section 7, and the remediation table lists sections 2.2, 4 and 5 only. Section 7
still asks `validation-methods.md` for "the subsample ladder and its power" and `refutation.md`
only to "name the ladder". `docs/user-guide/refutation.md:72-75` at `7ccf60bc` reads "A tuple such as
`subset_fraction=(0.7, 0.2)` ... prints the ratio ... at each one; the pass or fail still reads
the largest share". Under rev 11 that sentence is false. The working tree's docs edits do not yet
touch `refutation.md`. Fix: in section 7, have `refutation.md` say that a tuple prints a reading
at each fraction with no pass or fail, while the scalar keeps its verdict. Reword the
`validation-methods.md` item to read "the subsample ladder, a reading, and the separation cell 2
measures". Add `refutation.md` to 2.2's docs list.

### m3 (minor). The scalar-default sentence implies that a user on L1 would see a false rejection, but no registry row covers L1's pipelines

Location: section 2.2, the sub-bullet on the scalar default.

"On L1's spread it would reject a valid pipeline in about 14% to 22% of data sets" is the rate of
`p < 0.05` at `R = 20` (`r20.py`), and the figure is correct. But the scalar test prints a pass or
fail only where a `subset` registry row covers the fit. Those rows are T1, T2 and D1 of
`refuter_calibration_point`: GLM nuisances at their declared configuration. P-ok's Super Learner
and P-par's interaction logistic propensity at `C = 100` are covered by none of them, so on L1 the
scalar report prints `rho` and its p-value with no verdict. The coordinator finding should
therefore not read as "the licensed verdict rejects valid pipelines 14% to 22% of the time". On
its licensed configurations that study measured size at most 17 of 200. Fix: say that the rate is
the p-value's, on configurations the scalar verdict does not cover. Pass the finding on as a
question for that study's owner: whether the licensed GLM configurations can show L1-like
data-to-data spread. Do not present it as a measured false-rejection rate of the shipped verdict.

### m4 (minor). The L1 caps quoted for the false-alarm rule are binomial points at `q_delta`, not at its bootstrap upper bound, which is what the rule uses

Location: section 5, cell 1, "P-ok, false alarms".

The rule's cap is "the 95% point of the binomial at `q_delta`'s bootstrap 95% upper bound". The
quoted caps match the point value instead: `Bin(80, 0.042 to 0.045)` has a 95% point of 7, and
`Bin(80, 0.106)` one of 13. Review 10 m1 put the upper bound at `R = 20,000` near `q = 0.079`,
whose cap is 10 (`r20.py`; review 10 quoted 11). So "the cap is 7 of 80" understates the declared
rule by about three samples. The declaration recomputes the cap, so this is only a matter of
stating it correctly. Fix: label 7 and 13 as caps at the point `q`, and give the upper-bound cap
(about 10 at 1.089), or say that the declaration states both. Two smaller points from review 10
m1 are still open. The plan does not state that the rule bounds only false alarms of about
`delta`'s size, and bounds nothing useful where the shifted reading crosses the band edge. It also
does not give the number of bootstrap resamples for the upper bound.

### N1 (nit). Control (b) still does not say what happens above the threshold, and the sentence has stacked parentheses

The text says "the declaration checks it on each law" but not what follows from a share above
about 0.7. Review 10 m2 suggested "read only where ...". Suggested wording: "where the share's
bootstrap upper bound exceeds 0.7, control (b) is printed and not read". Also merge "(at 0.85 the
control would pass about half the time) (on L1 it is ...)" into one parenthesis.

### N2 (nit). The second L2 confirmation budgets P-ok, P-mis and P-ins, but a new `c1` also needs P-mem's direct simulation

Cell 1 reads P-mem against its true status on each law, and every pipeline's direct simulation
runs per law and `n`. A second pair therefore needs P-mem's 2 x 2000 fits again, and P-slow's if
the five-pipeline row includes it on L2. A 1-NN outcome makes the cost small. Name P-mem in the
row, or say that its direct simulation is rerun at negligible cost.

### N3 (nit). Test 13's "`passed` is `None` at every rung"

A ladder is one `RefutationTest` with one `passed`; the rungs are extras. Say "the ladder's record
has `passed` `None` and its `withheld` says the ladder is a reading". The working tree's test
already asserts it that way. Pin the one-rung tuple `(0.7,)` too, since `learners()` passes it
below `n = 800` and the plan's "any rung" covers it.

## Review 10 findings: status

| finding | status |
| --- | --- |
| M1 | resolved. The decision is made now and stated in 2.2, test 13 and cell 2, and the code changes are named. The scalar default's status is stated. Leftover wording in 2.2 and section 7 is m1 and m2 here, and the scalar sentence is m3 |
| M2 | resolved. The screen uses point values and passes an L1-like candidate 0.55 to 0.60 of the time. Confirmations and retries are stated and budgeted (N2 here for P-mem) |
| m1 | partly resolved: the cap and fail-0.9 rate are to be declared and L1 figures are quoted. The quoted caps are at the point `q` (m4 here) |
| m2 | resolved for the threshold. The action above it is N1 here |
| m3 | resolved |
| m4 | resolved |
| m5 | moot, as the remediation says |
| N1, N2 | not rechecked (outside the lines rev 11 touched) |

## Commands

```
git -C /home/user/cleverly-beta-plans diff 5e9699fc f6e7a957 -- rows/X130/plan.md

cd /home/user/cleverly-tmle
.venv/bin/python -I /tmp/claude-0/x130-review11/screen11.py    # rev 11's L2 screen applied to L1's P-ok and P-mis (M2 check)
.venv/bin/python -I /tmp/claude-0/x130-review11/pins_power.py  # cell 2's P-ins separation rule: power against P-ins's rho centre and spread
.venv/bin/python -I /tmp/claude-0/x130-review11/r20.py         # R = 20 and R = 120 rates at L1's spread (m3); caps at q (m4); control (b) at 0.7 and 0.85
```

Each script runs in under 3 minutes. `pins_power.py` models P-ins's `rho_D`, because no P-ins
subsample rows exist yet. The pilot measures it.

## Remediation (rev 12)

| finding | decision | section changed | note |
| --- | --- | --- | --- |
| m1 | adopted | 2.2, 5 cell 2 | "verdict rung" becomes the top rung or the 0.7 rung; `rho` at the top rung reads the hypothesis; the "small excess" sentence is removed |
| m2 | adopted | 2.2 (Docs), 7 | `refutation.md:72-75` added and rewritten; `validation-methods.md` reads "a reading, and the separation cell 2 measures" |
| m3 | adopted, superseded by a measurement | 2.2, 3, 4 (test 13) | a pilot found an in-scope configuration on L1 (T1: GLM nuisances on L1's basis columns, five folds, `n >= 2000`): valid pipeline, licensed verdict rejects 165 of 1,200 (0.14) against a study-law size of 0.025 to 0.045 and a 0.15 claim. The point `subset` verdict becomes a reading (recommended to Eric, decision card open); longitudinal and survival rows wait for their own pilot |
| m4 | adopted | 5 cell 1 | caps labelled as at the point `q`; the upper-bound cap (about 10 at 1.089) and 2,000 bootstrap resamples stated; the rule's `delta`-size limit stated |
| N1 | adopted | 5 cell 1 | above 0.7, control (b) is printed and not read; parentheses merged |
| N2 | adopted | 5 budget | P-mem's direct simulation named, at negligible cost |
| N3 | adopted | 4 (test 13) | the ladder's record has `passed` `None`; the one-rung `(0.7,)` is a ladder |
