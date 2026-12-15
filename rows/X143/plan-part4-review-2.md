# X143 part 4 plan review, round 2 (adversarial)

Plan: `rows/X143/plan-part4.md` rev 2 (plans branch `claude/x143-part3-plan` @ fe3a34f9013).
Prototype: `scratchpad/p4/proto2/`, which is byte-identical to `rows/X143/evidence/part4/proto2/`
in every committed file. It is checked against main `5535a74b` (`scratchpad/p3base`). This was a
read-only review: I edited no repository file, used only small fits, and ran nothing at 100k.

What I ran:

* `compare2.py` and `mutations2.py`, with `ENGINE=3` and one thread;
* a variant of `scaled2.py` at s in {200, 300, 400}, which puts κ near 1e5;
* the four existing plug-in test modules, with the rev 2 prototype installed as the term through
  a pytest plugin (`scratchpad/review-p4/r2/headplug.py`);
* the failing singular case on its own (`r2/sing.py`).

**Verdict: REVISE** (0 blocker, 3 major, 3 minor, 1 nit).

## What holds

**The new mathematics is right.**

* **The joint factor (2.9).** With J + Pi = C C', G = C^{-1} S C^{-T} = U Λ U' and
  W = C^{-T} U:
  * W W' = C^{-T} U U' C^{-1} = M;
  * W Λ W' = C^{-T} G C^{-1} = M S M = V_kk;
  * Y_m = X_B W^(m) gives x' M^(ml) x = Σ_j Y_m Y_l and x' V^(ml) x = Σ_j λ_j Y_m Y_l.

  Under D = diag rescaling, C becomes D C and G is unchanged. So the scale invariance follows,
  and `scaled_k5.py` confirms it: head against its own s = 1 value within 1.4e-13.
* **The row-local first order (2.4).** With unclustered rows and no strata, Zt_i = c_i ⊗ x_i.
  So t_i,l = Σ_m c_im x_i' M^(lm) x_i, and the test rows have c = 0 in their own fold. This is
  correct, and clusters and strata keep the unit route.
* **The truncation SE.** SE² = c' Ω c matches main's gradient' V gradient.
* **m5's proof.** Γ_i = diag(g_-0) - g_-0 g_-0' is positive definite for an interior g, so a null
  direction is orthogonal to e_m ⊗ x_i on every training row. Every vector that Q_kk multiplies
  lies in that span, so M - Pi and M act the same. The proof is sound.
* **Reproductions.** `compare2.py` gives 88 cases, worst 1.08e-14. `mutations2.py` reproduces
  `mutations2.out` byte for byte.

**Round 1 remediation, row by row.**

| round 1 finding | rev 2 | done? |
| --- | --- | --- |
| M2, threads | one-thread verdict cells, warm medians, re-timed fits, default threads recorded but not judged | yes |
| M2, A2 at one thread | redesigned before the gate: 43.3 s against 65.0 s, the line unchanged | yes |
| M3, p ladder | 100k x 20 cell added; fitted-exponent line fixed at 1.5 | yes |
| M3, D4 | an explicit amendment question, with the A4 line fixed under each answer; closing requires a decision | yes |
| m1 | 10k cell, clustered cell, 3 GB and VmHWM lines on A2 and A4 | yes |
| m2 | C5 (three arms, six keys, all corrected) and C6 (unpenalized QR rank 72 of 73) in `agq.out` | yes |
| m3 | the replay witness uses the frozen `_stacks`, at one thread | yes |
| m4, m6, n1 to n3 | all three nits applied | yes |
| M1, the reachable-size restatement of D1 and the production witness | restated, witness added | yes |
| M1, the contract's κ domain | the domain now uses κ, but its edge is wrong | **no**: R2-M3 |

**Gate honesty.**

* The lines are fixed in section 5.
* The fit times are one-thread warm medians: A2 0.5 x 129.9 = 65.0 and A4 0.5 x 144.5 = 72.2.
* Memory runs use a symmetric warm-up on both commits (`memq.sh`).
* D4 is pending with both answers' lines fixed. The closing claim requires the decision.
* The "yes" line was proposed after the 0.60 x reading, and the plan says so.

## Major

**R2-M1. Six existing mutation controls go blind on the rev 2 design, and the plan says the
opposite.**

Section 4 says that M2, M7 and M9 still reach the engine through the shared J. It says M3, M10,
M5 and M11 "keep their hooks", and that the refusals module's `PluginStack.bias` patch is
unchanged.

Ran with the prototype as the term, at one thread. On main these all pass. On the head:

* `test_omitted_variable_plugin_limits.py::TestTheWitnessHasTeeth`: **m2, m3, m7, m9 and m10
  FAIL**. Under M9 the W1R deviations are 2e-14 to 7e-14 against a floor of 0.0048. Under M10
  the W5 ridge deviations are 1.5e-10 to 1.8e-9 against 0.0036. The mutation never reaches the
  computation.
* `test_omitted_variable_plugin_second_order.py::TestTheWitnessHasTeeth::test_m20` **FAILS**.
  The head runs its own clipped check and margin check, so the patch of `ms.truncation_refusal`
  is bypassed.

The causes, in `stream2.py`:

* `stacks()` accumulates J in `GramAcc` and never calls `LogisticStack.information` (the
  M2, M7 and M9 seam).
* `stacks()` has a new signature, returns `(folds, engine)`, and builds the engine inside
  itself. The wrappers that M3 and M10 put on `ms._stacks`, which `replace` the train mask or
  the penalty on the returned folds, can no longer reach the engine or the training-row term.
  The term now rides on the engine's pass 2.

These are the controls that give the W5, W1R and M20 witnesses their teeth. Rev 2 has to
specify the seams:

* **The information.** Route J through a patchable hook with main's semantics. For example, a
  per-block `information_block(rows, weights)` with the penalty added once, and M2, M7 and M9
  rewritten onto it.
* **M3 and M10.** Keep a fold-list seam that both the engine and the term consume after it, or
  re-target the two mutations to new seams.
* **M20.** Keep `truncation_refusal` as the function that `plugin_mechanism_term` calls.

Then re-measure each floor and list the hook-to-mutation map in section 4.

**R2-M2. A refusal key flips above `CONDITION_LIMIT`.** This contradicts section 3, item 3
("κ > 1e10: both commits refuse `singular`") and the gate's "every refusal key is equal".

* `test_omitted_variable_plugin_refusals.py::TestEveryFoldClauseCarriesNoRoadmapItem::test_singular`
  FAILS on the head. Its fit is a separated design with `LogisticRegression(C=1e12,
  tol=1e-14)`.
* Main returns `singular` (condition number 2.3e+133).
* The head returns `score_not_zero` ("the largest Newton step is 1.13e+41 standard errors";
  `r2/sing.py`).

At full expected rank, the head takes the Cholesky inverse whenever the factorization succeeds,
and runs the score check on it before the condition check. At κ = 1e133 that inverse is noise.
Main's score check uses the eigh pseudo-inverse.

Fix: take the condition and the count from `eigvalsh` first. When κ > `CONDITION_LIMIT` or
above < expected, use main's eigh route for the score check, so the order and the key are
main's. Add this fit to the whole-path keys test, and add a κ > 1e10 C cell to the gate.

**R2-M3. The contract's domain κ <= 1e5 does not hold at 1e-10, against the plan's own probe
(M1 is only partly remediated).**

Section 3.1 says κ <= 1e5 "leaves about a decade of margin". Main's deviation grows linearly in
κ: about 6e-16 x κ on the in-sample ATT. So at κ = 1e5 the expected deviation is about 6e-11.
That is a factor of 1.7, not a decade. Measured with `scaled2.py` at s in {200, 300, 400}, wiring
fit, unpenalized:

| s | κ | in sample ATT, main vs head | in sample ATE | 5 folds, worst |
| --- | ---: | ---: | ---: | ---: |
| 2e2 | 4.06e4 | 4.8e-11 | 5.9e-12 | 3.0e-12 |
| **3e2** | **9.13e4** | **1.3e-10** | 7.1e-12 | 2.8e-12 |
| 4e2 | 1.62e5 | 3.5e-10 | 1.0e-10 | 7.3e-12 |

At κ = 9.1e4, inside the domain, the contract's 1e-10 fails. The constant also depends on the
design, and this is a two-covariate fit. Two fixes would work:

* move the rounding edge to κ <= 1e4 (measured 5.9e-12, a margin of 17);
* or state the tolerance as max(1e-10, c x eps x κ) with a measured c.

Apply the same edge to the replay witness's κ assertion and to the method-evidence page.

## Minor

**R2-m1. D4's question shows only the fitted p exponent (1.31).**

* The local exponents are ln(13.9/2.37)/ln 5 = 1.10 from p = 20 to 100, and
  ln(86.5/13.9)/ln 3 = **1.66** from 100 to 300.
* The pass rests on the p = 20 cell, where fixed costs dominate. Asymptotically the law is
  r^2, an exponent of 2.
* The audit's line is the fitted exponent, so the gate line is right. But Eric's question should
  show both numbers, and say that the fit's own exponent from 100 to 300 is 1.49.

**R2-m2. The engine class and the refusal texts must keep main's seams.**

* `test_a_correction_beyond_the_moment_is_nonpositive` patches `_second_order.PluginStack.bias`.
  It fails on the prototype, whose engine is `BlockStack3`.
* `test_treatment_design` fails on a truncated refusal text in `stream2.py`.

Both are prototype artifacts. The plan should say that the shipped engine stays
`PluginStack.bias`, called by `_corrected`, and that refusal texts are main's verbatim. The
whole-plugin-suite run with the prototype installed (8 failures in 395) belongs in the evidence
once R2-M1 and R2-M2 are fixed.

**R2-m3. D3's rationale now leans on controls that R2-M1 shows are blind.** "That information
is tested directly (W6, M2, M7, M9)": W6 calls `LogisticStack.information` itself, which the
head no longer calls in production. W6 becomes a test of dead code unless the hook of R2-M1
routes production through it.

## Nit

- R2-n1. `eigvalsh` (no-vector driver) and main's `eigh` can return different last digits. The
  condition and the count above `_RANK_CUTOFF` are threshold decisions, so section 3's list of
  discrete decisions should name "eigenvalues from a different LAPACK driver" as a source.

## Requested for rev 3

1. R2-M1: specify the seams (information, `_stacks` fold list, `truncation_refusal`), map each
   existing mutation (M2, M3, M7, M9, M10, M20, the `PluginStack.bias` patch) to its seam, and
   show the whole plug-in suite green with the prototype installed.
2. R2-M2: put the condition before Cholesky in the score check. Add the separated fit as a
   C cell and to the whole-path keys test.
3. R2-M3: κ <= 1e4 (or a κ-scaled tolerance), with the measured table above as its evidence.
4. R2-m1 to R2-m3 and R2-n1.



## Remediation (rev 3)

Every finding is accepted. Section numbers refer to `plan-part4.md` rev 3. Readings are in
`scratchpad/p4/proto3/`.

| finding | disposition | where in rev 3 | evidence |
| --- | --- | --- | --- |
| **R2-M1** six mutation controls blind; the plan said the opposite | Accepted. Rev 3 keeps every seam that an existing test patches, with main's names and signatures. **(1)** `LogisticStack.information(rows, weights)` is the only code that forms J_k: streamed, called once per fold by `_stacks`, and shared with the engine (M2, M7, M9, W6). **(2)** `_stacks(fits, nuisance, data)` returns main's fold list. The term and `_engine` read the folds after it returns. A fold edited after `_stacks` (another `train` or `penalty` object) makes the engine form J_k again through `information` (M3, M10). **(3)** `_engine` returns a `PluginStack`, whose `bias()` `_corrected` calls (the `PluginStack.bias` patch, and the spy in `elements_and_engine`). **(4)** `truncation_refusal(clipped, columns, bounds, engine)` is called through the module (M20). No seam moved and no test is edited, so no test has to be re-targeted. Cost: two more design passes per fold, measured in the gate cells | 2.8, 2.10, **2.12** (seam table, floors, suite), 4 (path seams, existing tests), 5 (cell S), 7, 8 (D3) | `suite3.out`: 504 passed on main; **504 passed with the rev 3 prototype**; 17 failed with rev 2. `floors3.out`: every floor is equal on main and the head to four digits (M2 0.0233 and 0.009111; M3 0.786; M7 0.1917; M9 0.004843 and 0.03973; M10 0.003676). M20 passes under its mutation and refuses `truncation_active` without it, on both commits |
| **R2-M2** a refusal key flips above `CONDITION_LIMIT` | Accepted. The condition comes first, from `eigvalsh`. At κ > 1e8, deficient rank or a failed Cholesky, the fold calls main's own `_pseudo_inverse` (eigh) and main's null vectors. So the score check, `singular`, and their texts are main's value for value near both limits. The separated fit is gate cell C7 and joins the whole-path keys test | 2.8, 2.11, 4 (`_stacks` tests, whole-path oracle), 5 (C7) | `sing3.py` and `compare3.out`: both commits refuse `singular` at condition 2.3e+133, with the same text; `test_singular` passes in `suite3.out` |
| **R2-M3** κ <= 1e5 does not hold at 1e-10 | Accepted: the rounding domain is now **κ <= 1e4**. Above it the deviation is stated as c x eps x κ, with c measured at most 9.8 on review 2's ladder, which `scaled3.py` repeats on rev 3. A κ-scaled tolerance was considered and not used for the tests, because c depends on the design and is measured, not derived. The replay witness asserts κ <= 1e4 on every study fit: a fit above the edge fails the witness rather than widening the tolerance. The method-evidence page states the same edge | 3 (item 1 with the ladder table, item 2), 4, 6, 7, 8 (D1) | `scaled3.out`: 5.9e-12 at κ = 1.01e4 (a margin of 17), 1.3e-10 at 9.13e4. The agreement cells have κ at most 8.8e3 (C5) |
| **R2-m1** D4 shows only the fitted p exponent | Accepted. D4's question now gives the fitted exponent, both local exponents, the asymptotic r^2 law, and the fit's own 100-to-300 exponent | 8 (D4) | rev 3 readings: fitted 1.32; local 1.17 (20 to 100) and 1.57 (100 to 300); the fit's own is 1.49. Review 2's 1.66 was the local exponent of rev 2's times; rev 3's seams move it to 1.57 |
| **R2-m2** the engine class and the refusal texts must keep main's seams | Accepted. The shipped engine stays `_second_order.PluginStack`, rewritten in place: its `bias()` returns `SecondOrderBias`, and `_corrected` calls it. Every refusal text is main's, verbatim. Two prototype gaps are fixed: the `bias` dispatch and the `treatment_design` text. `compare3.py` now compares whole refusal texts, not only keys | 2.12, 2.11 | `suite3.out`: `test_a_correction_beyond_the_moment_is_nonpositive` and `test_treatment_design` pass. `compare3.out`: every key and whole text is the same on its 26 rows, 13 directly against main and 13 against rev 2 (which is within 1.5e-14 of main on the corrections) |
| **R2-m3** D3 leaned on controls that were blind | Accepted. D3 is re-argued on the information seam. Production now forms J_k only through `LogisticStack.information`, so W6 tests live code, and M2, M7 and M9 reach both the term and the engine with main's floors. The engine's independent second computation of J_k is replaced by the oracle comparison (W10b), which forms A by `jvp` | 8 (D3), 2.12 | `floors3.out` |
| **R2-n1** `eigvalsh` against `eigh` | Accepted. Section 3 names "eigenvalues from a different LAPACK driver" among the sources of discrete decisions. The routing at κ > 1e8 closes it: near `CONDITION_LIMIT` (1e10) and the rank cutoff (1e-12) the decision uses main's `eigh` values | 3 (item 1), 2.8 | by construction; C7 |

Rev 3 also re-measured every gate cell on the seam-keeping prototype, because two more design
passes per fold move every time (1.02 to 1.15 x rev 2's on the cells at 10k, 100k and 300k; 30k read 0.87 x):

* A1 16.0 s (line 60);
* A2 46.2 s (line 65.0);
* A4 90.0 s, 0.62 x the fit: under the D4 "yes" line of 144.5 s, and 1.25 x the current line of 72.2 s;
* A5 27.4 s;
* B1, head at 100k x 300: 2.55 s and 0.10 copy (main 13.24 s and 3.64 copies).

The copies rise by 0.01 to 0.22 against rev 2 (p = 300: 0.44, line 1.25), because `_stacks` returns every fold with J_k and its factor before the engine runs. The rest are in the plan's section 2.10.
