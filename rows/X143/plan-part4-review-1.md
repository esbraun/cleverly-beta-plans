# X143 part 4 plan review, round 1 (adversarial)

Plan: `rows/X143/plan-part4.md` rev 1 (identical to the scratchpad copy). Prototype:
`scratchpad/p4/proto/` (identical to `rows/X143/evidence/part4/proto/`), against main `5535a74b`
(`scratchpad/p3base`). Read-only review. Probes are in `scratchpad/review-p4/`:
`cond.py` (fold condition numbers of `cutoff.py`'s stacks), `scaled.py` (the whole production
path with one covariate scaled by s, main against the streamed prototype), and `mut/`
(nine extra mutations of `blockstack.py`, plus a null-direction group). I re-ran `cutoff.py`
and `mutations.py`, ran one 30k x 100 call at default and at single BLAS threads, and reread
the committed `realfits.out`, `queue3.out`, `trimmed.out` and `rank.out`. Every run was at
n <= 30k.

**Verdict: REVISE** (0 blocker, 3 major, 6 minor, 3 nit).

## What holds

- **The block structure (2.1).** I re-derived it. In the order (theta_1..theta_F, p, nu),
  A - Pi is block lower-triangular, with diagonal blocks -(J_k + Pi_k), -W and -W, and nu row
  (rho', a, -W). Inverting gives Q_kk = M_k - Pi_k, Q_pp = Q_nunu = 1/W,
  Q_{nu theta_k} = rho_k' M_k / W and Q_{nu p} = a / W^2, with every other block zero. That is
  main's `_q` formula exactly, null projector included. Only V_kk, V_kp and V_pp enter beta and
  the curvature: theta rows read only theta_k, the p row is linear, and the nu row is linear in
  nu.
- **The trace curvature (2.5).** E d^2 g_c = g_c(Omega_cc - 2(Omega g)_c + 2 g'Omega g -
  diag(Omega).g) is right. So are E dalpha^2 and E d^2 alpha, including the e, b_p, alpha_p and
  alpha_pp terms. Main's eigen sum equals the trace when every eigenvalue is kept, because V is
  PSD and the dropped negative eigenvalues are rounding.
- **First-order term, clusters, strata, mass.** The prototype handles the own-fold t in
  general: it stores `t_own` from each fold's pass and does not take the "t^(k(i)) = 0"
  shortcut. So it is right under strata centring and under clusters that span folds.
  `compare.py`'s 46 cases (W10 clustered included) reproduce at a worst deviation of 1.1e-14.
- **StandardScaler.** `ScalerStep.transform` is elementwise (`(x - mean) / scale`), so a row
  block of `_design` equals main's full-design rows bit for bit. `data.covariates` is a stored
  `FloatArray` field.
- **Rank (2.8).** Under L2, `expected = stack.dimension` never reads `design_rank`, so skipping
  it gives the same decision. `rank.out` reproduces as stated: QR matches 14 of 14 designs, the
  Gram matches 9.
- **Mutations.** `mutations.py` reproduces its table exactly. My nine extra mutations are all
  seen by at least one group, except the one in m5: the e term (1.4 to 2.0), alpha_pp V_pp
  (0.65), alpha_p^2 V_pp (0.33), the b_p cross term (0.69), the penalty in the bracket (1.3 on
  W12), the factor 2 on g'Omega g (1.0), the sign of Q_{nu p} (0.38 on W10 clustered, but
  2e-15 on W12), and the penalty dropped from J_k (0.22 on W10, 1.2e-6 on W12 laws).
- **Refusal path.** `queue3.out` shows main and the prototype with equal bounds and an equal
  key on the 100k x 300 lbfgs cell (0.11457001731738617 / 0.174226331654843 on both).

## Major

**M1. The eigen-cutoff "correctness fix" (2.5, 3.2, D1, Risk 1) describes a regime that the
production path refuses. The fix that does reach users is real and of order 1e-10 to 1e-6, and
it breaks the 1e-10 rounding contract on realistic covariate scales.**

- `_stacks` refuses `singular` when a fold's information condition exceeds `CONDITION_LIMIT`
  = 1e10. On `cutoff.py`'s stacks the fold condition is 1.3e8 at s = 1e4, 1.2e9 at 3e4, 1.3e10
  at 1e5, 1.3e12 at 1e6 and 1.3e14 at 1e7 (`cond.py`). So every s >= 1e5 refuses before the
  engine runs. That covers all the 1.7e-2 to 0.19 deviations in 2.5's table, the "up to 19%"
  in Risk 1, and the "raw covariate in the 1e6-1e7 range (a count, a date in seconds)"
  example. A date in seconds, with mean about 1.7e9 beside an intercept, refuses even sooner.
- On the production path (`scaled.py`: `wiring_frame`, W1 scaled by s, C = inf, newton-cholesky
  tol 1e-12, in sample and 5 folds, ATE and ATT), main against the prototype:

  | s | 1 | 1e2 | 1e3 | 1e4 | 3e4 | 6e4 | 1e5 |
  | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
  | rel. diff, in sample ATT | 1.5e-14 | 5.9e-12 | 6.1e-10 | 8.4e-8 | 2.0e-7 | 9.5e-7 | both `singular` |
  | rel. diff, 5 folds ATE | 1.5e-15 | 3.7e-13 | 6.7e-12 | 8.3e-9 | 3.5e-8 | 6.2e-8 | both `singular` |

  The head is the accurate side. Its 5-fold ATE correction is 0.085826911969290 at every s
  from 1 to 6e4 (to 1e-13). Main's drifts to 0.0858269089 (s = 3e4) and 0.0858269173
  (s = 6e4). Main's error tracks eps x cond(J), which `CONDITION_LIMIT` caps at about 1e-6.
- Consequences for the plan:
  - Section 3.1's contract ("every reported float within 1e-10 on every well-scaled fit")
    fails at s = 1e3, which is a covariate with standard deviation 1,000, such as income in
    dollars or a count. "Well-scaled" is never defined.
  - Section 3.2's regime (s >= 1e4, 1e-10 to 19%) is half unreachable.
  - D1 asks Eric to approve a 19% correction that no user can see, and it does not mention
    the 1e-10 to 1e-6 shift that users will see.
  - The invariance witness at s = 1e7 checks the engine on stacks that production refuses.
    That is fine as an engine test, but it does not witness the production regime.
- Fix:
  - Restate D1 and Risk 1 with the reachable magnitude: at most about 1e-6 relative, bounded
    by `CONDITION_LIMIT`. Say that s >= 1e5 refuses `singular` on both commits.
  - Define the contract's domain by a checkable quantity: the largest fold condition, about
    1e5 or below, where main's eigh error is under 1e-11.
  - Add a production-path invariance witness in the reachable band (s = 3e4 to 6e4, both
    commits pass `_stacks`). The head should hold 1e-10 there and the oracle should fail.
  - Add one well-posed scaled cell to the replay or whole-path test, so that the contract's
    boundary is exercised rather than assumed.

**M2. The gate measures absolute time at default BLAS threads. The audit's verdict cells fix
BLAS at one thread, and at one thread A2 probably fails.**

- Audit section 4: "verdict cells run with n_jobs=1, the BLAS and OpenMP variables fixed as in
  `guide/studies.md`", and `guide/studies.md` sets OMP, OpenBLAS, MKL, vecLib and numexpr to
  1. Part 3 used default threads, and said why that was safe there: it compared head against
  main, not against an absolute line. Here the gate's lines are absolute (60 s,
  max(60 s, 0.5 x fit)), and the call is GEMM-bound.
- Measured: 30k x 100, 10 folds, the prototype took 5.9 s at default threads and 10.4 s
  single-threaded, a factor of 1.77.
- Applied to the plan's readings: A1 goes from 24 s to about 43 s, which passes. A2 (three
  arms) goes from 47 s to about 84 s, against a line of max(60 s, 0.5 x the single-thread fit).
  The fit was 68 s at default threads and would be under 168 s single-threaded, so the line is
  under 84 s and A2 likely fails or sits on the edge. A4 goes from 92 s to about 160 s.
- Fix: run the verdict cells (A1 to A4) with BLAS threads fixed at 1, as the audit says, and
  time each cell's fit under the same setting. Also record default threads, and
  `thread_limit(4)` if that is what "default" means here. Take warm medians, as the audit asks:
  each call now runs cold in a fresh process. Re-derive the expected values. If A2 misses, the
  plan needs a cut (for example the D3 sharing or the single design build of D4) before the
  gate is fixed, not after.

**M3. D4 and the A4 cell are not a fixed gate. The plan argues the wrong threshold breach, and
the closing claim leaves a known breach of the time line open.**

- **The p exponent is argued from theory, not measured.** The audit judges growth with p by
  the fitted exponent on its p ladder (20, 100, 300 at n = 100k). The gate has no p ladder cell
  and no p = 20 cell. The plan's own readings give 24.2 s at p = 100 and 91.6 s at p = 300
  (`trimmed.out`), an exponent of log 3.79 / log 3 = 1.21, under the 1.5 line. So D4 asks Eric
  to waive an exponent breach that the audit's measure may not register. Add a 100k x 20 cell
  and pre-fix the line: fitted exponent over (20, 100, 300) <= 1.5.
- **The real breach is the time line at p = 300.** The call takes 92 s (about 160 s
  single-threaded, M2), against max(60 s, 0.5 x 67 s) = 60 s. That is a major under the audit
  table, and the plan's own D4 says no planned cut gets under 60 s.
- **The row may not resolve it.** "Thresholds (fixed before any run; a later plan review may
  amend them, a row may not)." D4's "record it as intrinsic cost rather than as a finding" is a
  row-level amendment. The audit's "Intrinsic cost is otherwise not a finding" sentence covers
  analyses whose design multiplies refits, not a no-refit sensitivity analysis.
- **The gate is open, not fixed.** "Time recorded, judged under D4" means the gate has no pass
  line for A4 time. Yet the closing claim says the row "closes when section 5's gate passes".
- Fix: state D4 as an explicit request to Eric to amend the threshold, in the form of the
  existing Eric amendments in the README. For example: for a no-refit analysis whose floor is
  O(F n r^2), the time line at p = 300 is c x the fit's time. Pre-fix A4's time line
  (single-threaded) under each answer. Say that the row does not close until D4 is decided. If
  Eric declines, the row closes only with the A4 time breach filed as an open major against
  the criterion.

## Minor

**m1. The gate omits audit cells and lines.**
- It has no 10k cell of the audit's n ladder (10k, 30k, 100k, 300k). Extrapolating
  `trimmed.out` (a fixed part of about 125 MB plus about 1 KB per row) puts 10k x 100 near
  135 MB, about 4.7 copies, the highest copy count on the ladder. It is under 8, but it should
  be measured.
- It has no clustered cell. The audit's data spec has a clustered variant with 2,000 clusters,
  and the clustered code path (sort, `reduceat`, `repeat`, cluster-aligned blocks) has its own
  memory and time.
- A2 and A4 do not state the 3 GB R0 line or the VmHWM check, which only A1 carries.

**m2. The agreement evidence never compares a corrected multi-arm value end to end, and has no
multi-arm ATT or ATC on the whole path.**
- In `queue3.out` the three-arm 4k x 20 contrasts refuse on both commits (`truncation_active`
  and `correction_unstable`), so the gate's C3 compares only keys.
- Multi-arm ATT and ATC are covered at engine level (W10 K3) only.
- Add a three-arm fit that corrects (for example the 100k-law design at a smaller n, or the
  study's `multinomial_logistic_crossfit` law with `att_2v0`) to the whole-path oracle test.
- Add an unpenalized, rank-deficient fit to the C cells. Every C cell is `nc` with C = 1, so
  the QR rank branch never runs in the gate. The plan's whole-path unit test has one, but the
  study runs C = inf on every fit.

**m3. The replay witness must substitute the frozen `_stacks` too, and say so.**
- "With the frozen engine and term substituted" is ambiguous. If `_stacks` stays at head on
  both sides, the witness cannot see a flip in the rank, `singular`, `score_not_zero` or
  mismatch decisions.
- The study is unpenalized (`LogisticRegression(C=np.inf, max_iter=2000)` on 7 of 8
  scenarios), so the new QR rank runs on every study fit.
- State that the substitution is the frozen `plugin_mechanism_term`, which resolves the frozen
  module's `_stacks`. Run the replay at BLAS threads = 1, as the study runs.

**m4. The registered-evidence table misses some readers of the path.** Add
`tests/canonical/asymmetric-refit/omitted-variable-bound-plugin-se/` (`capture.json`,
`refits.csv` with a `replay` column; 1,920 refit rows of the plug-in limits) and say why it does
not move. Also note that the study is in `VERIFICATION_BUDGETS` (stride 7). Touching its modules
triggers the `verification` workflow, so the handoff should expect that job.

**m5. The null-direction cases do not witness the `- Pi` in Q_kk.** Setting Q_kk = M_k instead
of M_k - Pi_k leaves every group, both null cases included, at rounding (4.1e-16; `mut/run.py`).
Every bracket and meat vector is orthogonal to the null space, so the subtraction is
unobservable by construction. Section 2.1's "checked ... including two null-direction cases"
overstates what those cases test. Say that Pi enters only through M_k's invertibility, or
drop the subtraction with that argument.

**m6. W12 does not see two of the plan's own controls.** The sign of Q_{nu p} gives 2e-15 on
the W12 laws and off-law, and the penalty dropped from J_k gives 1.2e-6 on the W12 laws.
Both are seen on W10. The "further controls" list does not name the witness each one pairs
with. Pair them with W10b, as the table does for the wrong-fold V.

## Nit

- n1. Section 2.10's memory line "O(F r^2 + n F K + B r)" omits the prototype's (n, K, K)
  `om_own` and several n-vectors. Write O(F r^2 + n (F K + K^2) + B r).
- n2. The "head is faster" clause on C4 (2k x 20 in sample, main 0.18 s) is a noise-level
  comparison. Give it a floor, for example "or both under 0.5 s".
- n3. Section 1.1 quotes 1.53 copies for A2 and 0.91 for A4 from `trimmed.out`. An earlier
  untrimmed run in `queue3.out` read 1.91 copies (543 MB) and 1.04 (875 MB). Say which
  prototype state the expected figures come from, since A2's 2.0 line is close to the untrimmed
  reading.

## Requested changes for rev 2

1. M1: correct D1, Risk 1 and 2.5/3.2 to the reachable regime (main's error at most about 1e-6,
   capped by `CONDITION_LIMIT`). Define the contract's domain by fold condition. Add a
   production-path invariance witness at s in [3e4, 6e4].
2. M2: single-threaded verdict cells with single-threaded fit times, warm medians, and
   re-derived expectations. Settle A2 before fixing the gate.
3. M3: add the p ladder (20, 100, 300) with a fitted-exponent line. Turn D4 into an explicit
   amendment request on the A4 time line, with a pre-fixed line under each answer. Make the
   closing claim conditional on D4.
4. m1 to m6 as above.


## Remediation (rev 2)

Every finding is accepted. Section numbers refer to `plan-part4.md` rev 2. Readings are in
`scratchpad/p4/proto2/`.

| finding | disposition | where in rev 2 | evidence |
| --- | --- | --- | --- |
| **M1** eigen-cutoff fix at an unreachable size; 1e-10 contract fails at s = 1e3 | Accepted. The fix is restated at its reachable size: at most about 1e-6 relative, bounded by `CONDITION_LIMIT`. Every s >= 1e5 refuses `singular` on both commits. The contract's domain is now the largest fold condition κ: at most 1e5 is rounding; 1e5 to 1e10 is main's own rounding error; above 1e10 both refuse. A production-path invariance witness at s in {3e4, 6e4} is added (unpenalized wiring fit, 5 folds and in sample, ATE and ATT; κ asserted). Rev 1's 19% stays only as a labelled engine-level test. | 2.5, 3 (domain), 4 (invariance witnesses), 5 (C-scaled), 7 (risk 1), 8 (D1) | `scaled2.py` in `agq.out`: the head holds within 1.4e-13 of its s = 1 value; main moves by up to 9.5e-7 at s = 6e4 (κ 3.7e9); s = 1e5 refuses `singular` on both. |
| **M2** gate at default threads; A2 likely fails at one thread | Accepted. Every verdict cell runs at one BLAS/OpenMP thread, warm median of 3, and every fit is re-timed at one thread (warm medians). At one thread the rev 1 design missed A2 (103.3 s against a 65.0 s line). **The design was changed before the gate was fixed, and no line moved.** The changes: J_k shared with `_stacks` (D3 reversed); pass 1 merged into `_stacks`; a joint Cholesky-eigen factor that gives both quadratic forms from one GEMM per block; the test-row pass reused by the truncation check; numpy's BLAS only. Mixing scipy's and numpy's OpenBLAS oversubscribed the cores at default threads. Default threads are recorded as cell D, not judged. | 1 (threads), 1.3 (fits), 2.8 to 2.10, 5 | fits: A1 28.1 s, A2 129.9 s, A4 144.5 s (`fitq2.out`); calls: A1 13.9 s (line 60), A2 43.3 s (line 65.0) (`finq.out`); rev 1 A1 39.5 s, A2 103.3 s (`agq.out`); default threads A1 9.7 s, A2 24.3 s, A4 40.2 s |
| **M3** no p ladder; D4 a row-level waiver; gate open at A4 | Accepted. A 100k x 20 cell is added, and A4 is the p ladder (20, 100, 300) with the pre-fixed line "fitted p exponent <= 1.5". D4 is now an explicit amendment request to Eric, with A4's time line pre-fixed under each answer: yes, max(60 s, 1.0 x fit) = 144.5 s; no, 72.2 s, with a miss filed as an open major. The closing claim now requires both the gate and a D4 decision. | 0 (closes when), 2.10, 5 (A4 and its lines), 7, 8 (D4) | p ladder 2.37, 13.9 and 86.5 s, fitted exponent 1.31 (`callq2.out`); A4 86.5 s = 0.60 x fit |
| **m1** no 10k cell, no clustered cell, no 3 GB or VmHWM lines on A2 and A4 | Accepted. A3 is the four-cell n ladder (10k, 30k, 100k, 300k), with copies per cell, the 1M extrapolation and the n exponent. A5 is the 100k x 100 fit with 2,000 clusters (`id=`), which takes the unit route. A2 and A4 carry the 3 GB and VmHWM lines. | 2.10, 5 | 10k: 2.67 copies (the ladder's highest, under 8); clustered: 26.7 s, 0.57 copies; A2 0.80 copies, A4 0.30 copies (`memq.out`) |
| **m2** no corrected multi-arm value end to end; no multi-arm ATT/ATC on the whole path; no unpenalized rank-deficient C cell | Accepted. C5 is a 20k x 20 three-arm fit with 3 folds and all six keys (ATE, ATT, ATC of both contrasts). All six correct on both commits. C6 is an unpenalized 8k x 20 fit with a covariate equal to x001 + x002 (QR rank 72 of d = 73), with ATE, ATT and ATC. The whole-path unit test gains the three-arm corrected case. | 2.11, 4, 5 (C5, C6) | `agq.out`: C5, worst correction 1.4e-14 (all six keys corrected, 0.228 to 0.292) and worst `psi_nu2` 3.4e-14; C6 (QR rank 72 of 73): ATE, ATT and ATC all corrected, corrections within 5.2e-15 and `psi_nu2` within 3.4e-14 |
| **m3** replay witness must substitute the frozen `_stacks`, at one thread | Accepted. The substitution is the frozen `plugin_mechanism_term`, which resolves the frozen module's `_stacks`, `LogisticStack`, `truncation_refusal` and engine. So rank, `singular`, `score_not_zero`, mismatch, truncation and correction flips are all visible. It runs at one thread, on 50 replicates of each of the 8 scenarios, with the tolerance and the κ bound declared before the run. | 3 (study disposition), 4 (frozen oracle), 6 | specification |
| **m4** asymmetric-refit reader; `VERIFICATION_BUDGETS` | Accepted. The registered-evidence table now lists `tests/canonical/asymmetric-refit/omitted-variable-bound-plugin-se/`. Its rows are committed capture records, which no fast test refits. A future capture replays at `REPLAY_TOLERANCE` = 1e-9 x max(1, abs(v)), which is looser than the contract. A note says the study is in `VERIFICATION_BUDGETS` with stride 7, so the handoff expects the `verification` job to run. | 3 | specification |
| **m5** the null cases do not witness `- Pi` | Accepted, with a proof. Null directions of J_k are orthogonal to e_m (x) x_i for every training row. Every vector that Q_kk or Q_{nu theta_k} multiplies (bracket, penalty, meat, first-order directions) lies in that span. rho_k can have a null component, but it only multiplies such vectors. So M_k - Pi_k and M_k act identically on everything the bias reads, and no witness can exist. The head uses M_k. The frozen oracle keeps M - Pi, and W10b compares against it on both null families. | 2.1 | `mutations2.out` "with-minus-Pi": 7.9e-16 on the null group (baseline 7.9e-16), while the training-only family has rho . N / abs(rho) = 0.45 (ATE) and 0.32 (ATT) |
| **m6** W12 blind to the Q_{nu p} sign and to the penalty dropped from J_k | Accepted. The mutation table now names, for each control, the witness the test pairs it with. The Q_{nu p} sign pairs with W10b clustered (0.38). The J_k penalty pairs with W10b random (0.21). Each test also asserts its witness's floor. | 4 (mutation table) | `mutations2.out` |
| **n1** memory formula | Fixed: O(F r^2 + n (F K + K^2) + B r), with each term named. | 2.10 | |
| **n2** C4 noise-level speed comparison | Fixed: "head time <= main's, or both under 0.5 s". | 5 (C) | |
| **n3** provenance of the copy counts | Fixed. Rev 2's expected copies all come from `memq.out`: the final engine (`blockstack3.py`, `stream2.py`), one measured cold call after an import warm-up on a 2,000-row fit, at one thread. Rev 1's `trimmed.out` and `queue3.out` figures are retired. | 1, 2.10, 5 | A2 0.80 copies against the 2.0 line |

Two further changes came out of the rev 2 measurements, not out of the review:

* **Shared penalty matrix (2.8).** The 100k x 300 refusal cell read 0.26 copy, against its
  0.25 line, because every fold held its own dense penalty matrix. The folds now share one,
  and the cell reads 0.13. The line did not move.
* **B1's 100k x 100 cell** is new in rev 2. It carries the audit's memory lines rather than the
  0.25-copy line of part 3's cell. Its head reads 0.26 copy, against main's 3.74. The n-length
  work vectors are a fixed 75 MB, which is about a quarter of a copy at d = 356.
