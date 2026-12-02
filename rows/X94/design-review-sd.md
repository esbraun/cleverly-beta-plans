# X94 part D: S-d design review (Opus medium, 2026-12-02)

Reviewed: cleverly-tmle `claude/project-thread-icanou` at 18eb2e7ef (S-d harness and pilot), and
plan-d section 5. The review text follows, then the resolutions (fixes at 87f38c927).

## Review

**Verdict: fix first.** The fixes are cheap, but the pilot costs about 110 CPU-h at 400 draws and about 440 CPU-h at 1,600. Its rows leave out per-node readings, and its reading rules don't yet cover bias or the conservative reading. Finding 5 changes what the rows record, so it must land before the run. Findings 1–4 can land after the run but must land before anyone reads the pilot. The design test passes (18 passed).

**Major**

1. **Bias is gated but never sized** (`deep_ltmle_stack_pilot.sizing`/`declare`). The family product counts the 12 SE-ratio cells and the X coverage cells, but no bias cells. `standardized_bias_verdict` passes only when the 99% Student interval sits inside ±0.25 SD. At R=3,600 the half-width is about 0.043, so a 0.95 pass needs |b| ≲ 0.18 SD.
   - Failure: JS's bias falls between K's (0) and J's (0.29–0.50), say 0.25 SD. `declare` then reports a family-wise 0.95 while JS's bias cells are almost certain to fail. That is about 1,000 CPU-h spent on a planned red.
   - A 400-draw pilot can't resolve this: the bias SE is about 0.05 SD.
   - Fix: add the 12 bias cells to the product, using the plug-in pass probability. Make a bias plug-in pass below 0.90 trigger the extension to 1,600 draws, and diagnose when a gated bias's 99% interval lies above about 0.21. Add a synthetic-row test.

2. **The conservative reading is in the docstring only, and S-c's rule misreads the predicted regime.** At R=3,600 the SE ratio's 99% half-width is about 0.03.
   - Failure: section 0 predicts a JS ratio between 1.03 and 1.07. A true 1.05 passes the two-sided band with probability about 0.2. At 1,600 pilot draws a 1.05 is not "confirmed", so `sizing` returns `declare` with failing plug-ins: a predicted red.
   - Below that range there is a gap. The conservative reading needs the lower end above 1, so true ratios of about 1.00–1.03 pass neither reading reliably.
   - Fix: write the choice into `declare()` before the pilot is read, for JS only (KS keeps the two-sided band, m-c). It should output:
     - each reading's designed chance at R, using the pilot's ratio and dispersion;
     - how often R reads a true 1.10 as conservative;
     - the probability of the gap zone.
   - Pre-state the trigger: JS's pilot ratio above 1, its two-sided plug-in pass below 0.90, KS calibrated, and no defect found. Allow R above 3,600. Add a test with synthetic rows at ratio 1.05.

3. **No gated check can see selection.** The declared S library, poly2 in (W, L_t), is exactly the set `law_q` conditions on, so the library knows the law's Markov structure. In the screen, S alone (JS0) has Q RMSE .068 against JS's .063.
   - Failure: a broken selector that returns w≡0 would probably pass every JS gate. XS2's shift gate only shows that the weights move the estimates.
   - Fix:
     - Pre-declare a paired per-draw q_error reading: JS against min(JI, JS0), non-inferior within `Margins.rmse_noninferiority` (1.10) and better than JI.
     - State the Markov-set choice in the row's limits.
     - Add a cheap reporting arm with a non-Markov S, e.g. poly2 in (W, L_{t-1}, L_t). It costs seconds per draw.

4. **XS2's "toward JI" premise (M7) is wrong on this law.** In the n=600 smoke, XS2's mean weight is 0.33–0.40. JS's weights are 0.6–0.95 at late nodes, so the worse candidate there is S; at node 1 it is the network. XS2's q_error (.12–.17) tracks JS0's (.13–.21), not JI's, so the sign of `toward_ji` is arbitrary.
   - Fix: drop the expectation. Report XS2−JS against both JI−JS and JS0−JS. Keep the two-sided shift gate in the pilot's sign (already coded). Update plan section 5 and the docstrings.

5. **The nuisance readings can't locate a miss** (`initial_errors`, `stack_weights`). Q error and weight are pooled over nodes. The candidates' per-node errors (which plan section 5 promises) and the `StackRecord` risks are not stored, and g error is pooled rather than cumulative.
   - Failure: JS's horizon-5 bias can't be traced to node 1 or node 5 without rerunning the pilot.
   - Fix (before the run):
     - per-node q_error for each arm (at least JS, JI, JS0);
     - per-node weights;
     - per-node network, recursion and stacked risks;
     - per-node error of the cumulative ĝ_{1:t}.
   - Also declare the paired JS−KS mean as the remainder reading; the existing rows already support it. KS has the same Q̃ and the true g. If KS is biased, that points to a construction defect. If KS is clean and JS−KS ≈ JS's bias, that points to a learner miss.

**Minor**

6. **KS can't fail on a stacking error.** With the true g, any Q̃ gives zero remainder, so even XS1 hosted on KS would pass. No control shows KS can fail. Restate KS's claim narrowly: SE calibration of the targeting with a stacked offset under a known mechanism.
7. **XS3 changes two things** (`mutated`, `one_step_target`). The patched `_pseudo_outcome` also rewrites the stacked `regression_target` (joint.py line 777), which feeds `boundary_cells` and `constant_nodes`. Restore the original before the `regression_target` loop, or document the second change. The cost is small because XS3 is gated only when powered.
8. **Seed hygiene.** Disjointness holds today, but `stream_seed` returns 32-bit values and the test checks only the pilot sample and fit streams against S-c's pilot. Extend it to the timing and law streams, S-d's future primary and confirm streams, and S-c's primary and confirm streams.
9. **The properties phase is still unwritten.**
   - `STUDY.replicates` is 1,000, but the at-target size is at least 3,600; the declaration must set it.
   - The phase must carry:
     - JS's chosen reading and KS's two-sided band;
     - the coverage cells and the bias cells;
     - the X shift gates in the pilot's sign, plus the X coverage gates (XS1 on the risk targets);
     - J, JI, JS0 and JSm as reporting arms;
     - the readings from findings 3 and 5;
     - a design test that computes the declared pass probabilities (plan section 8).
10. **Cost.** At about 1,000 CPU-s per draw: about 110 CPU-h for the 400-draw pilot, about 440 CPU-h if it extends to 1,600, and about 1,000 CPU-h for a 3,600-draw primary.
    - J costs about 165 CPU-s per draw (about 16%), and S-c already measured J on 1,600 draws. Keep J in the pilot and drop it from the primary.
    - The brief should budget the extension as likely, since findings 1 and 2 both need 1,600 draws.

**Checked, no issue:**
- XS1 is grossly detectable: in the smoke, risk estimates move from about 0.12 to 0.48.
- JS and KS share the same Q̃: their smoke q_error and weights are identical.
- Each draw shares one set of networks per configuration, and the fits are paired by fold.
- KS declares the retention probabilities the same way as S-c's K.
- The mutations restore the module afterwards, and XS3's unit-test fallback exists (`test_the_weight_minimizes_the_risk_against_the_common_target`).

Files: `tests/studies/deep_ltmle_stack.py`, `tests/studies/deep_ltmle_stack_pilot.py`, `tests/unit/test_deep_ltmle_stack_design.py`, `rows/X94/plan-d.md` (section 5).

## Resolutions (87f38c927)

| finding | resolution |
| --- | --- |
| 1 bias not sized | The twelve gated bias cells join the family at their plug-in `bias_pass` (`deep_ltmle_stack_pilot.bias_pass`); a bias plug-in below 0.90 extends to 1,600 draws, and at 1,600 a gated bias whose 99% interval lies beyond 0.21 SD is diagnosed. An unsized pilot below 1,600 draws extends rather than diagnoses. Synthetic test: `test_a_biased_gated_row_extends_then_is_diagnosed`. |
| 2 conservative reading | `js_readings` reports, per JS target at R, the two-sided chance, the conservative chance, and the gap (neither, with the overlap of the two readings subtracted by `both_pass`); how often R reads a true 1.10 as conservative; the pre-stated trigger (every JS ratio above 1, some JS two-sided plug-in below 0.90, every KS two-sided plug-in at least 0.90, no defect found); and the smallest R up to R_MAX at which the family with JS read conservatively reaches 0.95. KS keeps the two-sided band. Tests at JS ratio 1.06 and at 1.0. |
| 3 selection unseen | `q_readings`: paired per-draw `JS / min(JI, JS0)` with 99% upper bound against `rmse_noninferiority` (1.10), and `JS - JI` better than JI. New reporting arm JSn: S on (W, L_{t-1}, L_t). The Markov-set choice is stated as a limit in the study docstring and goes into the row's `limits`. |
| 4 XS2 direction | Expectation dropped. `select_gates` reports `toward_ji` and `toward_js0` as readings only; the shift gate stays two-sided in the pilot's sign. |
| 5 per-node readings | Rows carry `q_n1..5`, `w_n1..5`, `risk_network_n*`, `risk_recursion_n*`, `risk_stacked_n*`, `gcum_n1..5` (probability-scale RMSE of the cumulative treatment probability) and `wratio_n1..5` (RMSE of the relative error of the cumulative inverse weight with censoring, added after the re-review). `remainder_readings` declares the paired JS - KS mean as the remainder reading. |
| 6 KS claim | Narrowed: SE calibration of the targeting with a stacked offset under a known mechanism, and the JS - KS remainder reading. |
| 7 XS3 two changes | XS3 substitutes `_pseudo_outcome` only for the selection loop's `horizon` calls; `regression_target` is unchanged. |
| 8 seed hygiene | The design test covers the pilot sample, fit and law streams to 1,600 draws and the timing streams, against S-c's pilot sample, fit and law streams, its primary sample and fit seeds and property sample and fit streams (to 7,200), and its truth seed; and checks S-d's own streams do not collide with each other. S-d's primary and confirm streams join when the properties phase is written. |
| 9 properties phase | After the pilot, with the declaration (plan-d section 5, "After the pilot"). |
| 10 cost | Measured single-thread at n = 2,000: 778 CPU-s per draw (J 141 s, JI 640 s, each stack arm 0.3 to 0.5 s). Pilot about 87 CPU-h at 400 draws and 346 CPU-h at 1,600; the brief budgets the extension as likely. J stays in the pilot and leaves the primary (S-c measured J on 1,600 draws). |

## Re-review (Opus medium): verdict "run the pilot"

Two majors in the reading code (recomputable from the rows) and minors; all fixed before launch.

| finding | resolution |
| --- | --- |
| 1 biased cell inflates R without limit; dead-end diagnose | `sizing` sizes the calibration family and X controls without the bias cells, then raises R for the bias cells up to `BIAS_R_FACTOR` = 2 times that R and no further. If the family with bias still misses 0.95 (`bias_short`): extend below 1,600 draws; at 1,600 diagnose if a bias cell is confirmed beyond 0.21 SD, otherwise declare at the calibration R with the bias cells' designed chance stated, as S-c does for an unconfirmed failing row. Tests at b = 0.16 (R rises to 5,200), 0.22 (extend, then declare unconfirmed with family below 0.95) and 0.35 (diagnose). |
| 2 KS clause of the conservative trigger | The clause is now "no KS ratio confirmed off 1 at the pilot's 99% level"; the conservative family models KS at a ratio of 1. Tests with a noisy calibrated KS and with KS at 1.15. |
| 3 `gcum` label, no censoring | Relabelled (probability scale); `wratio_n<t>` added: RMSE of g_{1:t}c_{1:t}/(ĝ_{1:t}ĉ_{1:t}) - 1 on rows reaching node t (L, A, C, Y order, so node t's weight includes C_t). |
| 4 `bias_confirmed` per-cell z | One-sided z at 1 - 0.01/12. |
| 5 seed test gaps | S-c's primary sample seeds (`replicate_seed`), property streams and law seeds (`pilot_seed + 1`) added. |
| 6 readings outside the try | `law_reference`, `network_errors`, `initial_errors` and `stack_readings` each fall back to NaN. |
| 7 XS2 negated risks | Stated in the pilot docstring. |
| 8 `declare` raises on no shift | Reports `status = "diagnose"`, `shift_floor = False`, with the full report. |
| 9 | No change needed. |
