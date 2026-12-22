# X310: review of the study declaration

Reviewed: cleverly-tmle `claude/x310-two-fold` at `59fad23b`, plan rev 8 and `declaration.md`.

**Verdict: run after fixes.** One blocker: the driver stops on a refusal that `blip:ad` is known to
return. The blocker's fix and most others change no gate, margin, law, size or seed. Three fixes change
the declaration's text (S5, S6, S7), and S5 also drops one calibration reading.

Counts: 1 blocker, 8 should-fix, 4 nits.

## Cells

Pass probability is "every gate passes and every estimand reads calibrated", from `sizing.json` (400
simulations; standard error up to 0.007), at a true excess of 0 and of 0.02. Control power is the lowest
power of the controls read on that cell, by my own normal approximation from the pilot rows.
Cell sizes are expected rows out of 250 training rows.

| cell | pass at 0 | pass at 0.02 | control power | smallest cell |
| --- | --- | --- | --- | --- |
| `tmle:cs` | 1.000 | 1.000 | > 0.999 | about 125 an arm |
| `ltmle:cs` | 1.000 | 1.000 | > 0.999 | 7.2 (outcome) |
| `sdr:cs` | 1.000 | 1.000 | > 0.999 | 7.2 (outcome) |
| `ipsi:cs` | 0.995 | 0.995 | > 0.999 | 7.2 (outcome) |
| `blip:cs` | 1.000 | 0.983 | > 0.999 | 6.4 (outcome) |
| `tmle:ad` | 1.000 | 0.985 | 0.999 | about 115 treated |
| `ltmle:ad` | 0.998 | 0.995 | none of its own | 52 follow "never"; 17 censored at node 2 |
| `sdr:ad` | 1.000 | 0.985 | none of its own | as `ltmle:ad` |
| `ipsi:ad` | 0.995 | 0.998 | none of its own | 17 censored at node 2 |
| `blip:ad` | 1.000 | 0.995 | none of its own | 32 on the rarest path; 5 censored at node 2 in the rarest arm pair |

**All together, with controls:** 0.985 at an excess of 0, 0.978 at 0.01, 0.932 at 0.02. The last has a
simulation standard error of 0.013, so its one-sided 95% lower end is about 0.91. The 0.90 rule holds.
The 18 controls were simulated only 100 times each, which alone bounds each miss at 3%; my
approximation puts all their misses together at about 0.002, so the product stands.

## Blocker

**B1. A known refusal stops the run.** `two_fold_run.py`, `draw_rows`, records an exception only when
`recordable` allows it and raises it otherwise. `recordable` (`src/cleverly/validation/_failures.py:71`)
rejects a plain `ValueError` whose innermost frame is in `cleverly`. The pilot met exactly that twice in
1,500 two-fold `blip:ad` fits (draws 31 and 125): "cannot cross-fit: the rarer class has only 1
member(s)", raised in `cleverly.learners.crossfit`. I refitted draw 31 through `two_fold_laws.fit`: the
error returns, `recordable` is False, and `draw_rows` raises. At that rate the first look alone meets
about 40 such fits. Seeds are fixed, so a resume fails at the same draw and the cell never finishes.
- *Fix:* record this refusal as a failed fit, either by raising `DataError` there or by a named case in
  the driver. Add a test that replays data seed 795595086 with fit seed 1453534123.
- *Changes the declaration:* no. It already counts a failed fit as withheld, and the pilot's share is
  0.13%, under the 1% limit.

## Should-fix

**S1. A defect kept from look 1 can lose its coverage clause.** `read_look` computes the clause only when
its own look returns a two-fold `excess` or `shift` defect. If look 1 returns the defect with the clause
undetermined, and look 2 does not repeat the defect, `keep_first` keeps the defect and takes look 2's
clause, which is `None`. I ran that state: `outcome` returns `not_shown_to_cover`, which recommends
refusal, though coverage was never read on the full draws. A first-look `excess` defect that look 2 does
not repeat occurs in up to 0.9% of runs at a true excess of 0.05 (`tmle:ad`, 1,000 simulations).
- *Fix:* tell the second look which defects are kept, and read the clause whenever one is. Test that state.
- *Changes the declaration:* no. The plan already asks for this.

**S2. A failed or missing control does not hold back an outcome.** `read` writes `outcomes` whatever
`instrument_holds` says. With no control inputs at all it returned `no_k_defect`, `at_least_2` for `IPSI`
and `BlipProjection`. The declaration says the study then decides nothing, and `guide/studies.md`
requires declared gates to be read by code.
- *Fix:* leave `outcomes` empty unless `instrument_holds`; refuse look 2 and the conditional stage on
  such a reading.
- *Changes the declaration:* no.

**S3. The run key misses code that decides the numbers.** The key hashes `src` and `tests/studies` only.
`two_fold_laws.py` also imports `tests/discrete_law_blip.py`, `tests/discrete_law_longitudinal.py` and
`tests/discrete_law_longitudinal_ipsi.py`, and the controls read `pilot/readings.parquet`. Shards or a resume from two
commits that differ there would mix silently; `HEAD` is in `run.json` but nothing compares it. `read`
also records the draws' code and not its own, so a gate edited after the draws would leave no trace.
- *Fix:* add those paths to the key, and have `read` refuse a dirty tree or a `tests/studies` hash other
  than the draws'.
- *Changes the declaration:* no.

**S4. `read` accepts draws with fits missing.** `_complete` checks that all draws have the same number of
rows, not the declared number. An input without two-fold splits 3 and 4 was read and passed every gate.
An input without the five-fold fits, or without one estimand, ends in a `KeyError`. A cell whose two-fold
fits all fail also ends in an unexplained error.
- *Fix:* compare each draw's `(folds, split, estimand)` set with the declared one.
- *Changes the declaration:* no.

**S5. The conservative reading of `blip:ad` is not supported.** `declaration.md` says learned nuisances raise
the estimated curve's variance "by more than they raise the error's" (also `two_fold.py`, comment on
`CONSERVATIVE`). Its table gives an SE ratio of 1.03 with no standard error, from 80 draws at two folds,
while the reading is declared for a departure seen at ten folds. I reproduced it as 1.024 with a standard
error of 0.034. The error SD column matches an adjustment for the exact curve that the table does not
mention; the raw ratio is 1.11 (0.044). The same adjustment on all 300 pilot draws at ten folds gives ratios of 1.019,
1.028, 1.011, 1.018 and 1.033 (standard errors 0.018 to 0.026). The mean SE is 7% to 10% above the exact
curve's SD, but the error's SD is above it too. So the pilot's 2% to 9% is mostly chance, as the plan
found for `ipsi:ad`. "No defect found" holds.
- *Fix:* remove the reading, or keep it and state these numbers. At a ratio near 1.02 the cell should read
  *calibrated* without it.
- *Changes the declaration:* yes.

**S6. Readings that are expected not to be *calibrated* are not declared.** The sizing's right method has an
SE ratio of 1. The guide wants a predicted shortfall diagnosed, owned and stated, with the chance with it
and without it. The declaration mentions only `blip:ad`.

| cell at ten folds | evidence | likely reading |
| --- | --- | --- |
| `ltmle:cs` | adjusted ratio 1.074 and 1.058 (0.010, 0.008; 1,000 draws) | over-conservative |
| `sdr:cs` | adjusted ratio 1.055 and 1.063 (0.009, 0.008; 1,000 draws) | over-conservative or calibrated |
| `blip:cs`, A1 intercept | coverage 0.924 on 700 draws (plan, section 5.1) | n defect if it stops at 12,000 draws |

I probed the first two at n = 2,000 on new draws: 1.010 and 1.015 for `LTMLE` (555 draws), 1.004 and 1.016
for `SDR` (276 draws), against 1.080 and 1.061, and 1.072 and 1.056, at n = 500. The conservatism fades
with n and shows no code defect. I accept that diagnosis, and the plan's for `blip:cs`. These readings do
not touch a K gate. They do set `claims_n500` to False, so the study may not support a claim at n = 500
for these estimators even if every K gate passes.
- *Fix:* state each cell's expected reading, its chance, the diagnosis and the owner.
- *Changes the declaration:* yes, text only.

**S7. Publication policy and failure bound are not declared.** `declaration.md` says the results are
packaged as a registered study after the run. That order is acceptable, because the gates are frozen.
But `docs/development/method-benchmarking.md` requires the route for a red result before the run, and a
registered study needs a `publication_policy` and a failure bound. The declaration names neither. The
pilot predicts defects, so the choice matters.
- *Fix:* declare `publication_policy="reporting"`, the failure bound (the 1% withheld rule or a named
  alternative) and the finite-sample-red reading. List the row files the registered record will hold.
- *Changes the declaration:* yes, text only.

**S8. The design test does not cover the parts of the driver that broke.** No test runs `_load`, `read`,
`read_controls`, `read_reported`, `read_conditional`, `read_cell(stopped=True)`, or a fit that raises.
B1, S1, S2 and S4 all pass the current test.
- *Fix:* one test that walks control, `cs`, `ad`, reported and conditional inputs made of fabricated rows,
  with the refusals, plus the B1 and S1 cases.
- *Changes the declaration:* no.

## Nits

- N1. `two_fold.py` says no two fits share a seed. Seeds have 31 bits, so about 0.5 pairs of equal data
  seeds are expected within a 48,000-draw cell. This is harmless; correct the sentence.
- N2. The docstring of `population` says each interval keeps its own critical value. The code uses 1.959964.
- N3. The test of the exact curves checks only a zero mean, which a wrong curve can also have. Compare the
  law S curves with their closed form, as below.
- N4. The control chances rest on 100 simulations each. Raise that number or commit the analytic power.

## The nine checks

1. **Law: no finding.** I recomputed the four law S and present-law truths and static curves from closed form
   (largest difference 4e-15), both point-law truths by Monte Carlo, and all four continuous-law means by
   inverse weighting (all within 1.3 standard errors). Mean-zero checks of the continuous curves on four
   seeds gave one value of 2.5 standard errors and no pattern. The smallest cumulative probability on law S
   is 0.13. A smallest outcome cell is empty in 0.07% of 250-row samples.
2. **Controls: no finding on power.** Each fails in its direction. The A/A pairs miss with chance at most
   0.0004 on any one gate. Pseudo-splits stay closer to ten folds than real two-fold fits do, so they test the
   instrument and not a gated cell's power; the 0.08 scenario covers that (every estimator non-clean).
3. **Pass probability: holds** (above). Resampling the pilot's own draws moved the 0.02 `excess` pass chance
   between 0.93 and 1.00 for `sdr:ad` and between 0.96 and 1.00 elsewhere, with means of 0.984 or more. False
   verdicts of the two-fold `excess` gate at a true 0.04, both looks, 1,500 simulations a cell: pass at most
   0.012, defect at most 0.014, each against a nominal 0.01 and within simulation error. With t(6) errors:
   0.005 and 0.013. The blow-up test gave at most 0.0103 on either side at its margin.
4. **Something to measure: no finding.**
5. **Statistics: S1.** Split averaging, the bootstrap, the calibration order and the fold ordering are right.
6. **Declaration: S5, S6, S7.** The outcome table is total and matches the plan.
7. **Nuisances: no finding.** No cell gates or labels a learner.
8. **Driver: B1, S2, S3, S4.** On fabricated inputs the whole path otherwise worked. It refused duplicate,
   unfinished, smoke and mixed-library inputs, an incomplete look, `ad` before `cs` was done, and a second
   look at the wrong folds. The repeated fit ran on the four `cs` cells that take it and realized two folds.
9. **Design test: S8, N3.**

## Differences from the plan

| difference | judgement |
| --- | --- |
| exact blow-up test on split 0 | accept; it holds its level |
| shift over the SD of the ten-fold error | accept |
| `ipsi:ad` first look at 4,000 draws, `tmle:ad` controls at 6,000 | accept |
| fold-ordering level 0.001 | accept; it only restricts an extension, so state its lower power in the limits |
| whole-study chance of 0.90 | accept |
| new law S pilot rows | accept |
| definition of a right method | accept for the K gates; S6 for calibration |
| conservative `blip:ad` SE | not accepted as written (S5) |
| registration after the run | accept once S7 is declared |

Probe scripts: `/tmp/x310/rev-design/`.
