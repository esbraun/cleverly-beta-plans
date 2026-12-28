# Design review: learned-rule-optimal-regret (X331), declared at a64fb690

**Verdict: queue after fixes.** 0 blockers, 4 should-fix, 7 nits. No law, size, seed, margin or gate has to change. S1 and S2 must land before the run: S1 changes the declaration, S2 a published column. S3 is a unit test and S4 a commit.

## Gated cells

Chances are my own, from the raw per-draw pilot parts: a beta-binomial at the declared draws, so the pilot's error is averaged in. I rebuilt every interval by hand (logit limits plus the allowance); it equals `ci_upper` to 2e-16 and gives the same coverage. At 8,000 draws the band passes a coverage from .9279 to .9758, and a control passes at .9120 or less.

| cell | pilot coverage | chance to pass | coverage without the allowance (its power as a control) | smallest cell: n; least rows per arm in a validation fold; least outcome events per arm in training, per coefficient |
| --- | ---: | ---: | --- | --- |
| P1 covariates_2 | .9580 | 1.0000 | .9505 (none: passes without it) | 2,000; 71; 112 |
| P2 covariates_20 | .9653 | .9995 | .8853 (fails, chance 1.0000) | 2,000; 75; 16 |
| P3 covariates_30 | .9610 | 1.0000 | .8335 (fails) | 2,000; 73; 11 |
| P4 covariates_20_5_folds | .9625 | 1.0000 | .8810 (fails) | 2,000; 153; 14 |
| P5 covariates_10_500_rows | .9636 | 1.0000 | .9105 (fails) | 500; 13; 6.7 |
| P6 covariates_40_10000_rows | .9700 | 1.0000 | .9027 (fails, .9995) | 10,000; 430; 45 |
| N1 no_allowance | .8853 | 1.0000 | control power 1.0000 | P2's draws |
| N2 wrong_side | .8888 | 1.0000 | control power 1.0000 | P2's draws |
| primary (2,000 draws) | .9580 | .9998 | none, as P1 | as P1 |

Rows per arm are the minimum over 30 samples.

Primary legs at 2,000 draws: coverage at or above .90, 1.0000; bias (-.096 error SDs against .25), .9998; SE ratio (.98; range .92 to 1.04 over 4,000 resamples) inside .8 to 1.2, 1.0000.

**All gated cells and the primary together: at least .999** (one minus the sum of the misses).

## Should-fix

**S1. Some red results have no declared reading. Changes the declaration (text only).**
- `learned_rule_optimal_regret.py`, "Red cells", and plan section 5 read the primary only when it is "below the floor". It also gates bias and SE ratio (`evidence/performance.py`, `_cell`), and every phase gates failed fits at 1%. None of these has a reading. The sibling study declares the bias and SE-ratio legs.
- "Below the floor" does not say whether the estimate or the lower end of the interval is meant. The gate reads the lower end, so at 8,000 draws an estimate of .925 is red while it is above .92. The sibling says so in words.
- No precedence is stated when two readings apply, for example N1 red (void) with P3 red (ships).
- P3 to P5 red, and red by over-coverage alone, both say "the allowance ships", while the record is `publication_policy="gated"`. `method-benchmarking.md`, "Red cells", publishes a red cell with no defect under `reporting` with an owner row. The declaration does not name that route.
- Smallest fix: add to the module text and to section 5a: (a) red means that the gate fails, so the lower end is below the floor; (b) a primary red on bias or SE ratio, or a cell or primary past the failure bound, waits for a diagnosis; (c) void comes first, then "does not ship", then "waits", then "ships with a stated limit"; (d) a cell that ships red is diagnosed, then registered under `reporting` with an owner row.

**S2. `missed_above` and `missed_below` are wrong on both control rows. No declaration change.**
- `learned_rule_optimal_regret_properties.py`, `describe`: a miss counts as above only when the truth exceeds `ci_upper`. On a control's row `ci_upper` is the upper end of the *reported* interval, not of the altered one that `covered` reads (`draw_rows`).
- On the pilot, N1 publishes .0305 above and .0843 below. The truth is .1105 above and .0043 below. N2 publishes .0305 and .0808; the truth is .1105 and .0008. The table would say that the controls miss on the wrong side, against the study's own claim. The committed pilot file already has these numbers.
- No verdict reads the columns, but `properties.csv` is written by the run.
- Smallest fix: in `describe`, `above = missed & (truth > estimate)`. An interval here always holds its estimate, so this is right on every row. Correct the two pilot rows, and add a control row with a miss above to the design test. The present test builds a miss above only on a positive cell.

**S3. No unit test recomputes the fold effects of the route that every gated cell uses. No declaration change, and no effect on the run.**
- The gated cells fit one pooled outcome model per fold (`estimators/_nuisance.py`, `_pooled_rule_arm`). `test_a_model_for_each_arm` refits by hand only the `outcome_by_arm=True` route. The other tests start from the stored spread.
- I changed `_pooled_rule_arm` in a scratch copy and ran `test_optimal_rule_regret.py`: effects 10% larger in every other fold, 99 of 99 pass; effects 1.3 times too large, one failure, in the negative-control test, which is about something else; effects given to the next row, one failure, in the strata test.
- The study does not close this. An allowance 1.2 times too large still passes P2 with chance .67 and P4 with .99, and one given to the wrong rows has the same mean.
- Smallest fix: a pooled twin of `test_a_model_for_each_arm`.

**S4. Section 5a, which is the declaration, is not committed.** `rows/X331/plan.md` is modified and uncommitted in the plans repo. Commit and push it, with S1's text, before the first shard. Otherwise nothing shows that the red-cell reading came before the run.

## Nits

- N-1. The primary cannot see the allowance: .9505 without it. The module gives the reason for the move but not this cost. Add one sentence, so that no page quotes the primary as evidence for the allowance. (Text only.)
- N-2. P6 has no ceiling, so it finds an allowance that is missing or far too small, never one that is too large: half the allowance passes with chance .99, and three times passes with 1.00. Read its red as "too small at 10,000 rows". The size at that n is only reported (`allowance_in_se`, .66).
- N-3. The design test sums the misses of the property cells only. `guide/studies.md`, "Sizing", also counts the primary. It adds .0002.
- N-4. The pilot's `fit_part` says that a draw whose check raises counts as failed "as it does in the declared run". A `HarnessMismatch`, or a `RuntimeError` raised by `reading`, is not recordable and stops the run. None occurred in 29,500 pilot fits.
- N-5. A contrast whose rule copies the comparator has SE 0: 56% of `bic_learner__none`, 14% of `small_constant_effect__all` (100 draws each). The summary does not say so. Add a `copied_share` column.
- N-6. The quadrature of the `weights` truth is off by 1.0e-5, not the "about 3e-6" of `share_value`'s text. That is under .001 SE.
- N-7. P2's band has little room for a *better* allowance: with the true regret in its place P2 covers .975 and passes with chance .61. This matters only if the estimate is improved later and the study is run again.

## The ten checks

1. **Law: no finding beyond N-6.** I recomputed every truth of the 19 settings by adaptive quadrature. The largest difference is 1.0e-5 (`weights`); all others are 2e-9 or less. `contrasts_reversed`: -.0649359 (no one) and -.0454991 (everyone). Learned target of one 20-covariate fit, with my own refits and 400,000 simulated rows: regret .02500 (SE .00007) against the harness's .02492.
2. **Controls: S2 only.** Both fail on the side they target, with power 1.0000.
3. **Size: no finding.** The thinnest is P5, with 13 rows per arm in a fold and 6.7 events per coefficient. All 8,000 pilot fits ran, and the SE ratio is .985.
4. **Pass probability: no finding.** Table above.
5. **Something to measure: S3, N-1, N-2.** The coverage above .95 is real: the estimate sits .7 SE low, so the lower end almost never misses (.004), and the allowance brings the upper miss to .030. Mutations:

   | allowance | what the gates do (chance that the cell passes) | unit tests |
   | --- | --- | --- |
   | none, or on the other end | caught by P2 to P6, N1 and N2 | caught (24 failures for the side) |
   | half | caught by P3 only (.0003); P2 .84, P4 .77, P5 1.00, P6 .99 | caught by hand values |
   | 1.2 and 1.3 times | mostly missed: P2 .67 and .20, P3 .86 and .35, P4 .99 and .80, P5 .97 and .61 | caught if in the formula; S3 if in the pooled route |
   | 1.5 times | caught: P2 .004, P3 .001 (P4 .10, P5 .09) | as above |
   | twice | caught by P2 to P5 (0); P1 and P6 pass | caught (13 failures) |
   | (V - 1)/V in the variance (approximated by .95 to .9 times the allowance) | missed | caught by hand values |
   | another draw's, or its mean over draws | missed: P2 .9605 | does not apply |
   | another fold's or row's effects | missed: the mean does not move | caught (2 failures); pooled route 1 failure |
   | one fold left out of the spread | not measured | caught (1 failure) |
   | side not reversed for a reversed contrast | only reported cells read it | caught (4 failures) |

   So the gates test the average size of the allowance to about -40% and +40%, and the unit tests its construction.
6. **The primary's move: sound, with S1 and N-1.** With 20 covariates the bias is -.71 error SDs against a margin of .25, by design. P2 still gates the 20-covariate claim, with a higher floor (.92 against .90) and four times the draws. The table is not complete.
7. **Declaration: S1, S4.** Cells, draws, seeds, gates and the policy field agree between the module, the plan and the code.
8. **Properties code: S2 only.** The flags read `reported_inference`, which is the package's interval. The swap, the reversed side, the failure rules and the seeds do what their text says. I ran the driver's own property phase on all 19 settings with 6 draws each, which the smoke skips. It completed. With one planted numerical failure in P2 it charged P2, N1 and N2 one draw each and turned them red.
9. **Nuisances: no finding.** The gated arms are correctly specified, the BIC and ridge learners only report, and no label or gate reads a learner.
10. **The run: no finding.** Module list complete. I measured 31 CPU-hours for the property cells (EP 14.5, P6 5.7) and .2 for the primary, against 33 declared: about 2.7 h on three 4-core shards. 100 draws of each reported setting except EP ran with no failure.

## Repeat review: the fixes at 046d0880 and section 5a

**Verdict: queue as is, once section 5a is committed and pushed.** 0 blockers, 0 should-fix in the code, 1 new nit.

| finding | state | what I checked |
| --- | --- | --- |
| S1 | closed | The module and 5a list the same five readings in the same order. Every way a gate can go red has one: controls, each primary leg, the floor and the ceiling of P1 to P5, P6, and the failure bound. Both say that red means the 99% interval misses the gate, that the first reading holds, and that a cell shipped red goes to `reporting` with an owner row. 5a says that it replaces the table of section 5 |
| S2 | closed | `describe` reads the side from the estimate. N1 is .1105 above and .00425 below, N2 .1105 and .00075, equal to my values. `summarize` on the raw parts gives the committed pilot file byte for byte. The control in the design test now has a miss above that lies inside the reported interval, which the old rule fails |
| S3 | closed | `test_one_model_for_both_arms` passes on the shipped code. It fails under all three pooled-route mutations: 10% in every other fold (it is the only test that fails), 1.3 times, and the next row's effects |
| S4 | open | 5a is still uncommitted. The author commits it before the run starts |
| N-1, N-2, N-4, N-6 | closed | The texts now say what the code does |
| N-3 | closed | The design test adds the primary's bias and coverage legs and asserts its SE ratio. The coverage leg is read at .92, stricter than its gate of .90. So the test's total is .994; with the real floor it is .999 |
| N-5 | closed | `copied_share` counts standard errors at the floor of 1e-12, and is 0 in all pilot rows, as it should be |
| N-7 | stays, by choice | |

The merge of main touches no TMLE nuisance, targeting or inference module, but it does touch data loading and `learners/_fitting.py`. I refitted 12 pilot draws at 046d0880, two of each gated setting; estimate, standard error, allowance, upper end and learned target all equal the pilot's exactly. The module list is still complete, and the two test files pass (133 tests).

**New nit, N-8.** "The first of this list holds" also covers readings 4 and 5, which can both be true: P3 red at the floor and P4 red above .98. Read strictly, the over-coverage is then not stated on the page. Add "4 and 5 can both hold". Text only.
