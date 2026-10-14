# X16 pre-queue design review 2: `canonical-ctmle-sequences` at d3c0ff0

Opus high review of the plan rev 2.2 implementation. Emulation: `reviews/x16/design-review-2-sims/`
(Python replay on 200 learners and 160 lasso study replicates, R arrays stood in by package fits).

**Verdict: not ready to queue.** Fix B1 and S1. Then queue, provided the R smoke confirms replay
flag rates and that every unflagged gap is below 1e-7.

## BLOCKING

**B1. The `clip` flag misses the low bound; the `binary_learners` replay gate is red on correct code** (`harness.py:44,46,641`; `ctmle_sequence_replay.py:26-29,269`).
- The package clips targeted fits to `[1-0.995, 0.995]` (`iterative.py:686`). `1-0.995` is 0.0050000000000000044 in floating point, above `Q_INTERIOR[0] = 0.005`, so `interior()` accepts a low-bound clipped value. R does not bound candidate `Qstar`s.
- Learners: 124/200 replicates clip at the low bound; flag fired on 0. 81/196 unflagged replicates have a candidate-estimate gap above 1e-6 (max 7.7e-5); exactly 0 where no clip binds. Expect about 330 `est_failures` of 800.
- Lasso: 2/160 clip, no gap above 1e-6.
- Flag-only fix leaves about 300 unflagged learners replicates against `MIN_UNFLAGGED = 400`.
- Fix: R writes bounded candidate estimates and losses for learners from `fit$candidates$results.all$Qstars` (`detailed=TRUE`) with `bound(., c(1-alpha, alpha))`; the flag includes the bound itself (`<= 1-ALPHA`, `>= ALPHA`) for the lasso path and final options; a design test for the share of initial Q at the alpha bounds per law; the Python pre-flight joins the smoke.

## SHOULD-FIX

**S1. A red replay gate reaches no owner.** `red_cells.py:507` excludes this study's hook; `test_red_cell_ledger.py:340` checks hooks only for `gated` studies. Under `reporting`, a red replay gate is published while the fast suite stays green; `RED_CELL_OWNERS["replay"]` (`canonical_ctmle_sequences.py:151`) is never enforced. Fix: make a red replay gate fail the run, as a reconstruction mismatch does, or a fast test that `replay-summary.csv` passed or an `X16-sequence-reading` ledger row exists.

**S2. Some pass-probability inputs cannot fail** (`test_ctmle_sequences_design.py:607-617`). `DECLARED_GATES` holds stand-ins (multi-arm 0.005, 2.76; treatment-correct -0.075). Fix: write the smoke-measured biases there before the declaration.

## NIT

- N1. `run_ctmle_sequences.R:343` writes `adapter_error_matched = adapter_used`; write the `grepl` result.
- N2. Learners accepted only the terminal on 200/200; its replay checks first-round fluctuations only. The update chain is checked through lasso (2+ candidates on 78/160). Say so in page Limitation 3.
- N3. `rebuild_check.R:32,34` hard-codes `set.seed(20261612)` for every seed; harmless (folds given) but misleading.

## Other answers

- Laws: identified; positivity 8-11% of g outside bounds, justified; uncalibrated part is Q at the alpha bound (B1).
- Controls: both-wrong 4.48 and 4.27 SD, necessity 5.81 SD, B2 mutation 3.70 SD. Lasso `no_final_step` 0.255 SD: power 0.997 (0.87 at the 95% bound), backed by the structural invariant and about 380 replay final-step comparisons.
- Pass probability: lasso 0.9995 point, 0.956 at bound, 0.995 averaged; learners 0.99998; family 0.999. Plan's 0.95 is all-bounds-at-once; accepted.
- Measure: near-tie flags lasso 18% (about 650 of 800 unflagged), learners 2%; about 380 final-step comparisons. Zero-compared handled and tested.
- R code: no crash or mis-record found (coefficient order, glmnet reconstruction within 3.4e-14, quirk-7 matching, column order). Budget about 4-9 CPU-h for 800 lasso replicates.
- Python-only split: not supported (`--skip-reference` refused with `extra_artifacts`, `regenerate.py:1055`); total Python part about 50 min wall on 4 cores; splitting breaks run-once for about 1 h saved. Not recommended.
