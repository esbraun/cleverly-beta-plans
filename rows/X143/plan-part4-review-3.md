# X143 part 4 plan review, round 3 (adversarial)

**Verdict: APPROVE** (0 blocker, 0 major, 2 minor, 2 nit). The minor findings should be fixed
in the plan text or the shipped code. Neither changes a gate line or the closing claim.

Plan: `rows/X143/plan-part4.md` rev 3. Plans branch `claude/x143-part3-plan` @ 6167027321d
(plans PR #1628). Prototype: `scratchpad/p4/proto3/`, byte-identical to
`rows/X143/evidence/part4/proto3/`; it reuses `proto2/blockstack3.py`. Compared against main
`5535a74b` (`scratchpad/p3base`).

This review was read-only: I edited no repository file, used only small fits, and ran nothing at
100k. Probes are in `scratchpad/review-p4/r3/`:

* `countplug.py`: headplug3 plus call counters;
* `stale.py`: a fold-editing wrapper.

## Re-run of the suite check

**Result: 504 passed, 0 failed.** I ran the four plug-in modules with the rev 3 prototype
installed (`-p countplug`, 4 workers, one BLAS thread). That matches `suite3.out`.

The counters show the head code ran rather than main's. Totals over the four workers:

| function | calls |
| --- | ---: |
| `plugin_mechanism_term` | 847 |
| `_stacks` | 669 |
| `LogisticStack.information` | 1,176 |
| `_engine` | 788 |
| `truncation_refusal` | 630 |
| the streamed `bias` (`StreamStack._stream_bias`) | 760 |

I also re-ran `floors3.py`. Its output is identical to `floors3.out`. Every failing minimum is
equal on main and the head to the digits shown (M1 to M4, M6 to M10), and M20 behaves the same
on both commits.

## Round 2 rows

| finding | done? | evidence checked |
| --- | --- | --- |
| R2-M1, six blind controls | **yes** | The four seams are kept. `_stacks` calls `stack.information(train, weights)`; it is the only code that forms J_k. `_stacks` returns main's `_FoldStack` list. `_engine` returns a `PluginStack` subclass, and `bias` is dispatched through the class, so a patch of `PluginStack.bias` acts. `truncation_refusal` is called through the module. Suite and floors as above. |
| R2-M2, refusal key above `CONDITION_LIMIT` | **yes** | κ comes first, from `eigvalsh`. At κ > 1e8 (`ROUTE_LIMIT`), at deficient rank, or when Cholesky fails, the fold calls main's own `ms._pseudo_inverse`. `test_singular` passes in my run. Below 1e8 the routing argument is sound: every eigenvalue ratio is then at least 1e-8, so it is far from `_RANK_CUTOFF` = 1e-12 and from `CONDITION_LIMIT` = 1e10, and the decisions cannot flip. |
| R2-M3, κ domain | **yes** | Section 3 now uses κ <= 1e4. `scaled3.out` reproduces review 2's readings to the digit (5.9e-12 at κ = 1.01e4; 1.3e-10 at 9.13e4). The replay witness asserts κ <= 1e4 and does not widen its tolerance. |
| R2-m1, D4's exponents | **yes** | Recomputed from the rev 3 times (2.43, 16.0 and 90.0 s): fitted 1.32, local 1.17 and 1.57. The n exponent over (1.73, 4.56, 16.0, 49.6 s) is 0.99. All agree with the plan. D4's question now carries every number. |
| R2-m2, engine class and texts | **yes** | The two tests that failed in round 2 (`PluginStack.bias` and `treatment_design`) pass. |
| R2-m3, D3 rationale | **yes** | W6 now tests the J_k that production uses. |
| R2-n1, LAPACK driver | **yes** | Named in section 3, and closed by the routing above. |

**The gate is still honest.**

* Every line is fixed: A1 to A5, B1, C1 to C7, the S suite cell and the D cell.
* The expected values were re-measured on the final prototype.
* A2 sits at 46.2 s against its 65.0 s line.
* A4 sits at 90.0 s, which is 0.62 x the fit, with its line fixed under each answer to D4.
* The closing claim still requires both the gate and Eric's decision on D4.

## Minor

**R3-m1. Section 2.5 contradicts sections 3 and 8.**

* 2.5 still says the contract's domain is "largest fold condition at most 1e5" and the
  mismatch band is "between 1e5 and 1e10".
* It still prints rev 2's `scaled2` table, whose `psi_nu2` row has main against the head at
  3.5e-8 to 7.4e-7 for s >= 1e4. It also says the shipped `psi_nu2` "moves with it".
* Under rev 3's routing that is no longer true. At κ > 1e8 the head forms the term from main's
  pseudo-inverse. `scaled3.out` reads `psi_nu2` main against the head at 6.6e-16 to 3.5e-15 for
  every s >= 1e4. Section 3, item 2, and D1 say this correctly.
* Fix: rewrite 2.5's closing bullets to κ <= 1e4, and replace the table with `scaled3.out`'s.
  The method-evidence page is written from these sections, so the stale figures must not reach
  it.

**R3-m2. The engine's reuse of the shared J_k is keyed on too little.**

* `_engine` reuses `f.information` when `f.train is f.checked_train` and
  `f.stack.penalty is f.checked_penalty`.
* A wrapper on `_stacks` that edits the fold's `theta`, `probabilities` or `design` but keeps
  the train and penalty objects therefore gets a stale J_k. Main's engine forms A at the folds
  it receives.
* `r3/stale.py` shows it on the 5-fold wiring fit, with theta shifted by 0.05 through
  `replace(f, stack=replace(f.stack, ...))`. Main's correction is 0.100370, the head's is
  0.097205: a relative difference of 3.2e-2.
* No existing test edits a fold this way, and production never edits folds. So this is a latent
  hazard for a future mutation control.
* Fix: key the reuse on the identity of the whole `LogisticStack` (`f.stack is checked_stack`)
  together with `train`. Then any `replace` of the stack recomputes J_k through `information`.
  Add one more control in `floors`: a theta-editing wrapper, with the head equal to main.

## Nit

- **R3-n1.** Section 3 says "c measured at most 9.8". `scaled3.out` also prints c = 12.4 and
  34.2, but only at s = 1, where κ is about 1.3 and c = deviation / (eps x κ) is rounding noise.
  Say the 9.8 is taken over κ >= 1e4.
- **R3-n2.** D1's sentence "the head is the accurate side" covers only the correction between
  κ = 1e8 and 1e10. There `psi_nu2` deliberately carries main's eigh error, which keeps the
  term's decisions main's. Name the trade-off once in D1: in that band the term follows main and
  the correction is exact.

## Remediation (rev 3.1)

Every finding is accepted and applied in `plan-part4.md` rev 3.1. Readings are in
`scratchpad/p4/proto3/`.

| finding | disposition | where in rev 3.1 | evidence |
| --- | --- | --- | --- |
| **R3-m1** section 2.5 still says 1e5 and prints rev 2's `scaled2` table | Accepted. 2.5's table is replaced by `scaled3.out`'s (s = 1 to 1e5, in sample and 5 folds, ATE and ATT), with `psi_nu2` split by fit. The closing bullets use κ <= 1e4 and 1e4 < κ <= 1e10. The text states that `psi_nu2` is routed per fold: on folds above 1e8 it is formed from main's `_pseudo_inverse` and equals main's within 4e-15 when every fold is above 1e8. The 5-fold fit at s = 1e4 is mixed (largest fold 1.05e8) and reads 5.2e-9, main's error on its folds below the route. Section 3 item 2 now says the same | 2.5, 3 (item 2) | `scaled3.out`: `psi_nu2` 6.6e-16 to 3.5e-15 in sample from s = 1e4 and 5 folds from s = 3e4; 5.2e-9 on the mixed 5-fold fit at s = 1e4 |
| **R3-m2** the shared J_k is reused on too narrow a key | Accepted. The engine reuses a fold's J_k and factor only when `f.stack is f.checked_stack and f.train is f.checked_train`. The `LogisticStack` carries theta, the probabilities, the design and the penalty, so any `replace` of it forms J_k again through `information`. The prototype is changed to match (`stream3.py`; rev 3's file kept as `stream3-rev3.py.bak`). `floors3.py` gains your `stale.py` wrapper as a control: theta + 0.05 with recomputed probabilities, wiring fit, in sample and 5 folds, ATE and ATT. The PR adds it to the limits suite's mutation tests, head equal to main within 1e-9 | 2.8 (two places), 2.12 (seam table, the control), 4 (path seams), 8 (D3) | `floors31.out`: head equal to main within 1.2e-14 on all four; every other floor identical to `floors3.out`. `floors31_oldkey.out`: under rev 3's key the head misses by 3.2e-2 to 7.4e-2 (your 0.097205 against 0.100370 reproduced), so the control has teeth. `suite31.out`: 504 passed with the change installed |
| **R3-n1** c = 9.8 is the maximum only over κ >= 1e4 | Accepted. Section 3 (both items), the summary at the top and D1 say "over κ >= 1e4", and item 2 explains that c at s = 1 (κ about 1.3: 12.4 and 34.2) is rounding noise divided by eps | top, 3, 8 (D1) | `scaled3.out` |
| **R3-n2** "the head is the accurate side" covers only the correction | Accepted. D1 gains a bullet naming the trade-off: between 1e8 and 1e10, on a fold above 1e8, `psi_nu2` deliberately carries main's `eigh` error so that the term's decisions stay main's, while the correction stays exact. 2.5 and section 3 now say "for the correction the head is the accurate side" | 8 (D1), 2.5, 3 (item 2) | by construction (2.8) |

No gate number moves: the change alters only which folds reuse J_k, and production never edits
a fold. Nothing was run at 100k.
