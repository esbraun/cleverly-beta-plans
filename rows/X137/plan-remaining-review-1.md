# Review 1 of `plan-remaining.md` rev 1

2026-12-24. Plan at plans commit 18631734, code at cleverly-tmle eccc61e2. Stage: plan review.

**Verdict: NOT READY.** 0 blockers, 8 majors, 6 minors. The algorithms are sound: parts A, C and E
gave the present results in every check below. The majors are gaps in part B's formula, in what the
change does to other code, and in the gates. All can be fixed in the plan; none needs a new design.

All runs: `OMP_NUM_THREADS=1`, `/home/user/cleverly-tmle/.venv/bin/python`, at most two processes.
"Part A prototype" is `remaining/glmpatch.py` installed over the library by a pytest plugin, with
the old code for multinomial fits. Review scripts were scratch and are deleted; each finding gives
what is needed to repeat it.

## Majors

**M1. Part A makes the existing `LTMLE`/`SDR` memory guard over-predict about 5 times, and the
plan does not mention it.** `_memory_guard.py:171-189` counts `GLM.fit`'s several copies on the
binned density route (`GLM_ALLOWANCE` 15.55 and 15.69), with a tested bound `GLM_FACTOR = 1.75`. The
refusal tells the user that the prediction "can exceed the true peak by up to" `max(FACTOR,
GLM_FACTOR)` = 3.5 times. Command: X166's `probes/p14_mtp_memory_guard.py N 10 1 glm`, without and
with the part A prototype:

| N | predicted | traced peak now | with part A | predicted / peak |
| --- | --- | --- | --- | --- |
| 5,000 | 0.56 GB | 0.39 GB | 0.11 GB | 1.41, then 4.99 |
| 10,000 | 1.76 GB | 1.28 GB | 0.30 GB | 1.37, then 5.84 |

The stated bound becomes false, and an explicit 15 GB budget refuses fits that need about 3 GB (audit
section 4, "guards"). The tests read committed records, so none fails. `StructuralNestedMean`'s
`width` constant (4.0) was also fitted with `GLM` learners. Fix: re-measure and refit the `GLM`
allowance (and check the structural constants) in part D, or give a measured reason to leave them.
Correct the text at `longitudinal-tmle.md:4781` ("`GLM.fit` holds several copies").

**M2. Part B's IPW formula is wrong for a multinomial mechanism.** The plan gives `_factor` and
`_Means` one scalar residual `r`, and says only of the g-formula that "the multinomial path keeps its
rows". A treatment node with three or more levels has a `(n, K - 1)` residual and a `(K - 1)p`
information. On a three-label factor (n = 400, 3 covariates) the scalar form gives a slope of shape
`(4,)` against an `(8, 8)` information and raises `ValueError`. The matrix form
`sum_k R_k (X c_k)`, with `slope = -vec((R m)'X)/n`, agrees with the shipped term to 4.4e-16.
`test_w5_w6_hold_on_multinomial_nodes` covers this route. Fix: state the matrix form, or keep the
rows. Define `score_residual`, `design_dot` and `design_tdot` for multinomial fits, and let
`design_dot` take a matrix (`curve_blocks` passes `(P, k)`).

**M3. One listed mutation control cannot fail, and another is ambiguous.** Section 5 says that dropping
the factor `1 - Y` must fail. It cannot: the later derivative is zero off the risk set of `t + 1`,
which excludes every row with an event at `t` (`baselines.py:307-309` says the factor is redundant).
Largest change of any curve when `stacked_gcomp_curve` is mutated, on `_random_case(kind, 600, 3)`
for binary, gaussian, survival and competing:

| mutation | largest change |
| --- | --- |
| drop `1 - Y` | 0.0 on all four |
| `weights` for `fit_weights` in the chain | 0.0 on all four |
| `weights` for `fit_weights` in the node score | 18.1, 54.4, 10.6, 15.1 |

Fix: drop the first control, or test the factor through a helper given a nonzero later slope. Aim the
`fit_weights` control at the node score. Add controls for what can vanish: the `s_later` term (drop
the chain), one policy level, and one multinomial column.

**M4. Part E breaks a committed bitwise pin that the plan does not name.** With the plan's formula
installed in `_score_block` (J = 1 and 2; other states keep the loop):

`pytest tests/unit/test_hazard_walk_blocks.py -k "golden or one_block"` gives 1 failed, 6 passed;
unpatched, 7 passed. `test_the_one_block_walk_is_the_golden_walk` reports 10 moved records, among them
`single_node.score_parts`, `full_cell.scores`, `full_cell.walk` and `slot_weighted.score_parts`.

The golden file `tests/unit/golden/hazard_walk.json` may be regenerated "only from that commit"
(`_hazard_walk_support.py:5`), and the test skips on CPUs with other primitives, so CI may stay green
while it is broken here. Seven other hazard test modules pass (315 passed in the joint run, the
golden test the one failure). Fix: say how the pin is kept, for example by comparing with the loop
scale installed, plus a tolerance test of the closed form. Do not re-record it without saying so.

**M5. The equivalence runs miss most of the fits part A changes.** Section 6 runs studies that fit "a
baseline, the g-formula or a one-step hazard walk". Part A changes every `GLM` fit.
`grep -rlE "\bGLM\(" tests/studies/*.py` lists 19 files, among them the structural nested mean, blip
projection, few-cluster floor, clustered in-sample, design width, `survival_ctmle` and both
refuter-calibration modules. Fix: list the registered studies by name, from that grep plus the
defaults, and run at least one of each engine that takes a `GLM`.

**M6. The near-collinear exemption has no definition.** Section 4 compares "a fixture whose design is
near collinear" with ten times the baseline's own permutation change, not 1e-9. Nothing says which
fixtures those are, so a fixture that fails at 1e-9 can be reclassified after the run. The exemption
is wide: on `fuzz.py`'s designs it admits changes near 3e-2. Fix: name the fixtures now, or give a
rule computed on the baseline alone, such as a limit on the scaled condition number of the active
design. Say that decisions (aliasing, refusals, labels) get no exemption.

**M7. Part D cannot be implemented or judged as written.**
- The two rules conflict. With predicted over peak at least 1.2, any cell that peaks above 12.5 GB is
  refused at 15 GB although it completes. At the allowed 3.5, so is any cell above 4.3 GB.
- The peak is traced, but "completes in 15 GB" is resident. A floor of 1.2 is under the guards' own
  margin of 1.35 (`_memory_guard.MARGIN`). The structural records show a resident peak up to 1.29
  times the unmargined prediction. A fit could pass the 1.2 gate and still be killed.
- The grid is not given, so it is not fixed in advance.
- The counts omit the expanded width of `GLM(interactions=k)`, treatment levels (multinomial
  information), policy levels, causes and horizons, bootstrap replicates with `n_jobs`, and the band.
  At 155 columns `interactions=2` gives P = 12,091, and one block of `4 P` rows is then 4.68 GB.
- Nothing is said on learners that are not a `GLM`, which all three estimators accept.

Fix: list counts, phases and grid cells. Use a resident floor of at least 1.0 with margin 1.35. State
the 15 GB rule for named cells whose peak lies under 15 GB / margin. Say which learners are not
counted.

**M8. The closing claim is not supported.** Section 7 says that after the merge every chokepoint is
"fixed, measured under its line, or owned by another row".
- `gcomp` and `ipw` take 473 and 466 s, which the plan itself puts over the 2-minute line. The gate of
  0.7 allows 331 s, and the prototype ratio of 0.57 gives about 270 s.
- The walk still grows as about T^3 to T^4 after part E, or is unchanged if E is dropped.
- `scope.md`'s hazard and `SurvivalDRTMLE` copies (survival.md C-7) have no line in section 1. The
  hazard evidence is in `evidence-2bc.md` (4.6 to 5.1 designs at p = 100) and should be cited.
  `SurvivalDRTMLE` needs its own figure or owner.
- C1 is closed on `LTMLE` at 10k. `SDR` and `IPSI` have part 4's evidence, which should be cited; MSM
  and learned regimens have none in the plan.

Fix: add the rows. State the time residuals as residuals, with the reason each is accepted (the
method's own model fits; the step count is the user's `step_size`), instead of "under its line".

## Minors

- **m1. Part E is not equal to the loop at very small survival.** The loop subtracts nearly equal
  incidences, so below about `S = 1e-15` its `c` is rounding noise. Mean scale, J = 1, hazards near
  0.9 clipped at 0.995, every row at risk: relative difference 2.7e-13 at T = 6, 6.4e-7 at T = 12
  (min S 6e-15), 0.76 at T = 20 (min S 4e-24). The closed form is the accurate one, and few units stay
  at risk there. A stop could still move, so the plan's "2e-9" is not a bound. State the limit, and
  what happens if a step count differs for this reason.
- **m2. The timed walk was not the planned formula.** `walkproto.py` computes
  `base + (J - 2)(F(t) a - b)`, the subtracting form the plan rejects. Only `scale.py` checks the
  planned one, on synthetic hazards. My run of the planned form is M4's. Say so in section 3.
- **m3. Notation in parts A and B.** In the chain, `w` must be `fit_weights`; the plan uses one letter
  for both. For the alias relation "columns" must be the active count, as `lstsq` sees today;
  `glmpatch.py` uses all P. The two differ when positive-weight rows are fewer than P.
- **m4. Block size.** `max(4096, 4 P)` rows costs `32 P^2` bytes a block. State the choice for
  `interactions > 1` (see M7).
- **m5. Places the plan misses.** Code: `methods.py:1207-1217` (`Runtime` text), `1572-1582` (the
  guarded list must gain the three), `1699` and `3560` (the drop of the keyword). Tests:
  `test_method_engine_options.py:604` asserts "baselines run no memory guard";
  `test_sequential_baselines.py:1143` calls `_Factor.unit_scores`. Docs: `scope-and-refusals.md:866`,
  the `TypeError` row at `parametric-gformula.md:358`, `sequential-baselines.md:153`,
  `user-guide/settings.md:161`, `user-guide/longitudinal.md:284`.
- **m6. Acceptance and study wording.** The 10k and 30k cells have no rule. "Any verdict change" cannot
  be read from ten replicates; the tolerance is the gate. The PR must classify each study on the path
  as rerun, stands or unaffected (method-benchmarking.md, "Who decides"); say which class a
  rounding-level shift takes, and whether it needs a `recorded-before.md` row.

## Checks

1. **Code claims.** Every cited line holds. The growth exponents follow from the listed times.
2. **Not statistical.** True for A, B, C and E up to rounding, with m1's limit. Part D adds a refusal
   at the default budget to three estimators that never refused, which the plan states.
3. **Part A.** No finding on the algorithm.
   - The rcond statement is right: `glm.py:222` passes all rows (zero weights kept), `:586` the rows of
     positive weight.
   - `fuzz.py`: no aliasing flip; new against old 2.2e-3 (median 1.2e-8), old against its row
     permutation 3.2e-3 (1.5e-8), as the plan reports.
   - My 1,500 designs with two near-collinear columns, then exact combinations of them, half with
     weights over 12 decades: 0 flips, old against new and under row order.
   - `test_glm`, `test_sequential_baselines`, `test_parametric_gformula`, `test_learner_input_refusals`
     under the prototype: 258 passed, 3 skipped (no CatBoost). Twelve more modules (structural,
     blip, bootstrap, design width, R comparators): 610 passed.
     `test_known_mechanism_weights_longitudinal`: 31 passed.
   - 1,000 x 10 binomial 0.83 to 0.97 ms, Gaussian 0.56 to 0.41 ms: the small-fit limit is reachable.
   - Multinomial and `interactions > 1` were not prototyped, so they rest on section 5's tests.
   - `frequency_exact` holds to rounding, as today. No caller was found that needs bitwise `GLM` output.
4. **Part B.** Label, clip, survival, competing and policy formulas agree with my derivation. A
   constant node must still end the chain. The factors do not depend on regimen, cause or horizon, so
   hoisting is right. Findings M2, M3, m3.
5. **Part C.** No finding. First value, `-0.0`, infinity (read as missing), bool and `float32` agree. An
   `int64` pair `2**53`, `2**53 + 1` would clash in the array path and not in the loop, but every
   numeric column arrives as float64 (`frames.py:210-223`), so it cannot occur. 100k x 5 x 100: 32.3 s
   to 4.5 s, so 0.4 is reachable.
6. **Part D.** M1, M7, m5.
7. **Part E.** The derivation holds. Without node bounds `_state_arrays` makes the hazards and the
   no-event mass one softmax, so `F(t) - F(k) <= S(k)`; a held cell gives `S = 0`, where the dead term
   is needed (93% error without it, reproduced). Empty cells, a modified-policy walk (`weight` is
   `None`, `q` is one) and a partial horizon set are covered. The listed condition is right.
8. **Tests.** M3, M4.
9. **Acceptance.** Reachable: at 20k x 100, `gcomp` 6.20 to 3.23 and `ipw` 5.02 to 2.98 designs; the
   walk at T = 6 15.8 to 12.7 s with 2,364 score calls in both; at T = 3 2.02 and 1.89 to 1.67 and
   1.75 s. Dropping E below a floor fixed now is sound. Not run here: the 100k and 300k cells and
   T = 12. Findings M6, M7, m6.
10. **Studies and docs.** "No rerun" is right: a performance change with float drift is not a reason.
    Findings M5, m5, m6.
11. **Section 1.** M8. Reading 1M x 100 by designs, not by the 8 GB line, follows the recorded
    treatment of X164-F6 (`progress.md`); no finding.

## Remediation (plan rev 2)

| finding | answer | where |
| --- | --- | --- |
| M1 | adopted: refit the density, structural and blip guards after part A | 2.D1, 4 |
| M2 | adopted: matrix form for multinomial factors; the three block methods defined for them | 2.A.7, 2.B |
| M3 | adopted: the two controls that cannot fail are dropped, with the reason; five that can are listed | 5 |
| M4 | adopted: the golden file stays and runs with the loop selected; a both-ways tolerance test runs on every CPU | 5 |
| M5 | adopted: 20 studies named, and the grep repeated at implementation | 6 |
| M6 | adopted: a condition-number rule read from the baseline; decisions have no exemption | 4 |
| M7 | adopted: phases, counts, learners and grid listed; resident peak; band 1.0 to 3.5 with margin 1.35; the 15 GB rule names its cells | 2.D2, 4 |
| M8 | adopted: rows for SDR, IPSI, MSM, learned regimens, hazard LTMLE and SurvivalDRTMLE; the two times stated as residuals | 1, 7 |
| m1 | adopted: the limit is stated, and those cells compare with a 50-digit sum | 2.E, 4 |
| m2 | adopted: the walk was retimed with the planned formula | 3 |
| m3 | adopted: `w_fit` is separate from `w`; the alias `rcond` uses the active count | 2.A.4, 2.B |
| m4 | adopted: the block is capped at 64 MB or P rows | 2.A.2 |
| m5 | adopted: every place listed | 2.B, 2.D2, 6 |
| m6 | adopted: rules for 10k and 30k; the gate is agreement, not a verdict; study classes defined | 4, 6 |
