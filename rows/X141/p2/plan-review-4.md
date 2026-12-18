# X141 part 2 plan review 4 (plan rev 4)

Review stage: plan review, under `external-review/scaling-assessment-2026-11-14/review-procedure.md`.
Plan: `rows/X141/p2/plan.md` rev 4 (plans `2f5aa32c8b2`). Earlier rounds: `plan-review-1.md` to `-3.md`.
Code: cleverly-tmle main `f1be1d38` (checked `git log -1`). Every finding below was checked in the code.
One timing was measured: `np.linalg.eigh` at one thread on this 4-core machine took 1.0 s, 2.3 s and
6.3 s at `p` = 1,729, 2,402 and 3,376.

**Verdict: IMPLEMENT (no blocker, no major).** All three round-3 majors are resolved. So are the
round-3 minors m1 to m11 and the nits. Rev 4 introduces seven minors and three nits. Fold them in as follows:

- m1 (golden tolerance) belongs to step 2.
- m2 to m5 belong to steps 2b and 3.
- m6 and m7 belong to the C1 brief.

None of them changes the section 2 design.

| component | verdict |
| --- | --- |
| Streamed moments, shared Gram, row-wise loss, lockstep appendix | READY |
| Dense module and golden records | READY with m1 |
| Block cache rule | READY with m2 |
| Guard shape, calibration grid, R-D4 order | READY with m3, m4, m5 |
| Tests (section 4) | READY with m1, m6 |
| C1 | READY with m6, m7 |
| C2 | READY |

## Round-3 findings: resolution check

| round 3 | rev 4 | status |
| --- | --- | --- |
| M1 small-block and cache-off C1 arms | Section 5 adds a second streamed arm: 97 rows per block, appendix cache forced off, judged by the same rule. `riesz_direct` has a `D-appendix` arm (`tests/studies/riesz_direct.py:101`), so C1 does run the uncached appendix path. | Resolved |
| M2 three end-to-end pipelines | Streamed, dense and permuted-dense, each feeding targeting. Rev 4 also adds a reversal permutation on sweep-rule or near-`PASS_TOL` endings, and the gap definitions. | Resolved in design. The hook seam is unnamed (m6). |
| M3 guard shape | Persistent `16 p^2` per live problem, plus `(K+1)` triangles, plus one transient of `60-90 p^2`. Live count is `6m` on the appendix route and 1 on the theorem route. | Resolved |
| M3 calibration grid | `d_c = 4` at `n_train` = 16,807 gives `J = 7` exactly (`_fifth_root` is integer-exact, `dictionary.py:72-79`), so 2,402 columns. A declared `UserBasis` (`bases.py:1515`, `n_terms` declared) gives 1,729 and 3,376 at `n` = 20,000. The grid covers both tunings and one and two members, so the live-count and transient coefficients are separable. | Resolved. Feasible; see m4 and m5. |
| M3 recorded predictions | `evidence/c2-predictions.json` is written before any C2 run. | Resolved |
| M3 R-D4 first | The guard calls `dictionary_size_refusal` first on both routes. Tests cover both routes and `planned_fits`. | Resolved. On how the guard gets `p`, see m3. |
| m1 arm Gram normalization | Mutation added; section 3 states that the Gram divides by `W_f`/`N_f`. | Resolved |
| m2 cache rule | Quarter of budget, 2 GiB cap, decision made once, uncached bar at most 3x. | Resolved. New issues in m2 below. |
| m3 test wordings | "same formula, equal to rounding"; per-row and per-loss bounds; `c n eps s_i s_j`; `n` at most 4,000. | Resolved |
| m4 memory witness | Increment form, `fit_direct` on one fold, `p` = 126, 300-row block. | Resolved |
| m5 fixtures | Categorical plus two continuous columns; the loss mutation fails on values. | Resolved |
| m6 mechanism terms | Dropped on the direct route. | Resolved |
| m7 gaps and permutation | Normalizations defined; reversal; `units` permuted together with an assertion. | Resolved |
| m8 dense identity | One module, `tests/support/riesz_dense.py`, plus golden records. | Resolved. The comparison mode is wrong (m1). |
| m9 C2 measurement | Spread, data RSS, `VmHWM`, threads, quiet machine, fit markers, total-`VmHWM` 100k bar. | Resolved |
| m10 LTMLE fixture | Binary time-varying covariate. Node widths are recorded before the run. | Resolved. Node 1 is about 687 columns and node 2 about 1,373 at `J = 7`. |
| m11 evidence | `environment.md`, both profiles and `probe.py` are committed. Raw stdout was not kept, and the plan says so. | Resolved |
| nits | 1.165M crossover, `methods.py:4114` / `:4159-4162`, `m` for members, `_in_range` and the `sd > 0` mask. | Resolved (lines checked) |

## Minor

**m1. Golden records must be compared with a tolerance in CI, not bitwise.**

- Section 3: "a test checks the dense module against them bitwise".
- CI runs library tests on 3.11, 3.12 and 3.13, with `locked` and `latest` resolutions (`.github/workflows/ci.yml:256-270`).
- Rounding can differ between OpenBLAS builds and CPU kernels for three operations:
  - the `(b * w).T @ b` gemm (`min_distance.py:211`);
  - `eigh`;
  - `lstsq`.
- A bitwise check would turn main red. It also breaks the CLAUDE.md rule that a test tolerates library rounding.
- The repository's own golden precedent uses `assert_allclose(rtol=1e-12, atol=1e-13)` (`tests/unit/test_longitudinal_repeats.py:60-63, 125`).
- Fix:
  - Make the bitwise comparison once, at generation, in the generating environment. Record it with the goldens.
  - The pinned test then checks every discrete field exactly, on fixtures away from ties: penalty, flags, ranks and pass counts.
  - It checks the continuous fields (`rho` through the representer, `alpha`, `alpha*`, scales) at about 1e-10 relative.
  - The C1 first-shard bitwise check against pinned main stays as written. It runs in one environment.

**m2. The block-cache decision must not be stored as a boolean.**

The decision is "made once in the outer fit and stored ... so a refit reuses it". Three problems:

- **A refit can have a different `p`.**
  - `refit` re-learns on changed columns (`tmle.py:3678-3720`).
  - `random_common_cause` is a default refutation test (`refute.py:212`) and appends a noise column. That takes `d_c` from 3 to 4: at about 40k rows, `p` goes from 344 to 2,402, and the cache from about 0.2 GB to 1.4 GB.
  - The omitted-variable analysis drops a column (`omitted_variable.py:4608`).
  - A stored "keep" then applies to bytes the rule never saw.
  - Fix: store the threshold, `min(budget / 4, 2 GiB)` in bytes, on the estimator instance. Each fit applies it to its own cache bytes. This stays deterministic and uses no guard in the refit.
  - Say "the estimator's fitted state". `RieszTMLEMethod` is a frozen spec.
- **The budget can be absent.** When the platform reports no available memory, the point guard checks nothing (`tmle.py:5679-5683`, `budget is not None`). State the fallback; the 2 GiB cap alone is the natural one.
- **The LTMLE route is unstated.** There, the guard runs again in `refit` and is off in bootstrap replicates. Say which threshold each uses. The same "store the threshold" rule covers it.

**m3. The guard should get `p` from `plan_dictionaries`, not recompute it.**

- `plan_dictionaries` builds each fold's dictionary from that fold's training rows (`direct.py:226-248`):
  - `levels` from `np.unique(train[:, categorical])` (`dictionary.py:465`), so `L` can differ by fold;
  - `sieve.at(n_train)`, with the factors sized by `n_max`;
  - for a declared `Sieve`, `size_at(n_train)` (`dictionary.py:452-456`).
- A separate `default_columns` call in the guard can disagree with R-D4's own count, in either direction.
- Fix: the guard calls `plan_dictionaries` (point) and `plan_regimen_dictionaries` (LTMLE).
  - Both raise R-D4 themselves.
  - Both run before any learner.
  - Both cost one sort per fold and column.
  - The guard reads the maximum `n_columns`.
- The order fix then falls out, and `planned_fits` agrees by construction.

**m4. `MARGIN` and `FACTOR` are shared with the non-Riesz point guard.**

- Step 2b "calibrat[es] `MARGIN` and check[s] `FACTOR`, `_memory.py:117-123`". Those are the point guard's global constants, generated from the X136 records (`_memory.py:47-52`). `predict` applies `MARGIN` to every point fit (`_memory.py:450`).
- Raising them for Riesz records changes refusals of every point estimator. The X136 generator would then need a rerun.
- The longitudinal guard has its own margin.
- Fix: give the Riesz phase its own margin and factor constants, generated from the 2b records. Or state that the X136 generator absorbs the Riesz records and is regenerated, with the effect on non-Riesz refusals recorded.

**m5. The calibration grid never reaches `linprog`, and it has no time budget.**

- The default dictionary duplicates column 0, but the duplicated columns have equal `M`. So `_in_range` holds, and `Boundedness` never calls `linprog` (`min_distance.py:249-275`).
- A full-rank `UserBasis` never calls it either.
- The `A_ub`/HiGHS transient is therefore uncalibrated. Yet it can be the largest transient for a declared rank-deficient basis.
- Fix, either of:
  - add one grid fixture whose `M` lies outside the range of `G` (a duplicated column with a different intervention value);
  - bound that transient analytically: `2p x (rank+1)` doubles times a declared HiGHS multiple.
- Time: measured `eigh` at `p` = 3,376 is 6.3 s at one thread, and a two-member fit calls it 120 times (profile: 120 calls). That alone is about 13 minutes per fit. Python coordinate descent grows about 20x from `p` = 730.
- The 3,376-column fits at `n_train` of about 18,000 (only 5x `p` rows) may also sweep longer.
- State a wall budget and a per-fit cap for step 2b, as section 6 does for C2. My estimate is 3 to 6 hours.

**m6. Name the C1 hook's seam, and give the streamed diagnostics an equivalence witness.**

- Section 5 says each pipeline feeds its own representer to targeting. The plan does not say which function the hook replaces.
- The candidate solves every member of a fold together (shared `q`, lockstep). So the natural seam is a per-outer-fold solve that returns `{member: DirectFit}`:
  - the dense module builds main's `_columns(...)[rows]` and `_low` (`direct.py:369-405`);
  - it then calls dense `fit_direct` per member;
  - the permuted run permutes `observed`, `star`, `weights` and `units[rows]` at that call;
  - a `DirectFit` is row-order free, so prediction needs no un-permutation.
- State this seam.
- Below the seam, all three pipelines then run the candidate's streamed `_evaluate` and `direct_diagnostics`. Two consequences:
  - C1's `held_out_balance` and loss comparisons test only the fit, not the streamed diagnostics.
  - Section 4 has no streamed-against-dense test of `held_out_balance` (`diagnostics.py:288-314`: two passes, the `sd > 0` mask) or of the cell baseline (`diagnostics.py:380-396`).
- Fix, either of:
  - put main's `direct_diagnostics` in the dense module and run it in the dense pipelines;
  - add a section 4 test: balance and losses within the section 4 bounds, and the `sd > 0` mask identical, at block sizes 1, 7 and the default.

**m7. The reversal permutation needs its own end-to-end pipeline for the estimand gaps.**

- The reversal is triggered per solve, after the fact. Its stage-level gaps can be read in the hook.
- The per-estimand reference gap "the larger of the two", however, needs a fourth end-to-end run whenever any solve of a replicate triggers it.
- Say so in the C1 brief, or restrict the reversal to stage-level quantities.

## Nits

- Section 3, guard shape:
  - "(K+1) packed triangles per member and fold" should say "per member, for the current outer fold". Outer folds run one after another (`direct.py:477-505`).
  - On the theorem route, "one problem at a time per member ... so `1`" should read "one problem at a time, so 1 in total".
- On the LTMLE route, R-X4 and R-L1 also run after `super()._preflight` (`longitudinal.py:981-995`), so a memory refusal can still pre-empt them.
  - This is pre-existing, and outside the R-D4 ask.
  - It is worth the same treatment if the guard's hook is touched anyway.
  - The Riesz phase is meaningless for an in-sample fold.
- `environment.md`: the section 1 table ran at the default BLAS threads (4). So main's "3.4 GB" in the 100k bar is a 4-thread figure.
  - C2 measures main at one thread anyway, so the bar should cite that measured figure.
  - Or keep 1.5 GB as an absolute bar, which it already is.
