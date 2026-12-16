# X143 part 4 evidence

Gate of `plan-part4.md` section 5 (rev 3.1; row S as amended in rev 3.2), run 2026-12-16 00:55-03:00Z on a 4-core cloud
session. Nothing else ran, and the 1-minute load stayed at or below 1.12. The runner is
`gate4.sh`, with the probe `p4_gate.py` (promoted from `proto2/measure2.py`). It compared main
`5535a74b` (`p3base`) with the head `479592f3` (`p4gate`). Both were pinned, clean, detached
checkouts. Every out file records their commits and a sha256 of the probe.

**Run settings.**

- **Threads:** one, with OMP, OpenBLAS, MKL, vecLib and numexpr all set to 1. `nproc` prints 1
  because it honours `OMP_NUM_THREADS`; the machine has 4 cores.
- **Timing:** each timing process makes one cold call and 3 warm calls. The verdict is the warm
  median.
- **Memory:** each memory process makes a warm-up call on the 2,000-row fit, then one measured
  call. It gives two readings: the psutil peak above the pre-call RSS, sampled every 0.05 s, and
  `VmHWM` after a `clear_refs` reset.
- **Copies:** a design copy is n d 8 bytes, with d counting the intercept.
- **Fits:** the pickles of the thread's `p4/pk`; their sha256 sums are in the out files.
- **Judging:** `judge4.py` applies the plan's lines to the out files.

**Verdict: pass.** A1 to A5, B1, C1 to C7, C-scaled and S pass. A4's time passes the D4-yes
line (144.5 s) and misses the current 72.2 s line, which D4 decides. The run first stopped at S
on the clause "with none edited". The ruling `../../plan-part4-gate-s-ruling.md` found that clause
a drafting error against section 4, and rev 3.2 amended the line. D was then recorded.

| cell | line (plan section 5) | measured | expected (prototype) | verdict |
| --- | --- | --- | --- | --- |
| A1 R0 two-arm, 100k x 100 | <= 60 s; <= 1.0 copy and 3 GB; VmHWM within 0.1; corrected | 18.75 s (18.66, 18.75, 19.25); 0.54 copy (153 MB); VmHWM 0.54; correction 0.06572 | 16.0 s; 0.52 copy | pass |
| A2 R0 three-arm, 100k x 100 | <= 65.0 s; <= 2.0 copies and 3 GB; VmHWM within 0.1; corrected | 52.69 s (52.97, 52.69, 51.61); 0.88 copy (251 MB); VmHWM 0.88; correction 0.19904 | 46.2 s; 0.90 copy | pass |
| A3 n ladder, 10k to 300k x 100 | each <= 8 copies; peak line <= 8 GB at 1M; n exponent <= 1.3 | copies 2.67, 1.19, 0.54, 0.39; 70 MB + 0.88 KB per row, so 951 MB at 1M; exponent 0.94 | 2.77 to 0.37; 894 MB; 0.99 | pass |
| A4 p ladder, 100k x 20, 100, 300 | p exponent <= 1.5; at p = 300 <= 1.25 copies and 3 GB, VmHWM within 0.1; time under D4 | 2.71, 18.75, 104.62 s; exponent 1.34 (local 1.20, 1.56); 0.43 copy (366 MB), VmHWM 0.43 | 2.43, 16.0, 90.0 s; 1.32; 0.44 copy | pass on growth and memory |
| A4 time under D4 | D4 yes: <= 144.5 s. D4 no: <= 72.2 s | 104.62 s, 0.72 x the fit | 90.0 s, 0.62 x | **pass**: Eric answered D4 yes on 2026-12-16, so the line is 144.5 s (it would have missed 72.2 s by 1.45 x) |
| A5 clustered, 2,000 clusters | <= 60 s; <= 1.25 copies and 3 GB | 31.29 s; 0.60 copy (170 MB) | 27.4 s; 0.62 copy | pass |
| B1 100k x 300 `lbfgs` | head <= 0.25 copy; head time <= main; key and bounds digest equal | head 3.03 s and 0.10 copy (86 MB); main 15.00 s and 3.73 copies (3,141 MB); `score_not_zero`; one digest | head 2.55 s, 0.10; main 13.24 s, 3.64 | pass |
| B1 100k x 100 `lbfgs` | head <= 8 copies and 3 GB; head time <= main; key and digest equal | head 0.58 s and 0.20 copy (57 MB); main 3.11 s and 3.76 copies (1,072 MB); `score_not_zero`; one digest | head 0.46 s, 0.20; main 2.83 s, 3.74 | pass |
| C1 to C6, 14 keys | keys and whole texts equal; values within 1e-10; kappa <= 1e4; head time <= main, or both under 0.5 s | keys and texts equal on every key; worst 1.3e-14; kappa 993 to 8.8e3; head 0.02 to 0.52 s, main 0.25 to 200 s | worst 9.4e-14; kappa 993 to 8.8e3 | pass |
| C7 separated fit | `singular` and its text equal on both | `singular`, one text, both commits | the same | pass |
| C-scaled, s = 3e4 and 6e4 | head within 1e-10 of s = 1; 1e4 < kappa <= 1e10 | head drift at most 1.4e-13; main drift 3.7e-9 to 9.5e-7; kappa 9.1e8 to 3.8e9 | 1.4e-13 | pass |
| S suite | every test passes; the only edits are section 4's, each keeping main's value assertions at the same tolerance and floor (rev 3.2) | 506 passed at the head; two modules carry section 4's edits (below) | 504 passed, none edited | pass (ruling `plan-part4-gate-s-ruling.md`) |
| D, 4 threads | recorded, not judged | A1 14.51 s (0.77 of one thread), A2 30.86 s (0.59), A4 55.67 s (0.53); OpenBLAS and OpenMP at 4 (`gateD.out`, run after the stop on the coordinator's request) | A1 9.5 s (0.59), A2 24.2 s (0.52), A4 44.4 s (0.49) | recorded |

**C, per key** (`gateC.out`, `gateCk.out`).

| cell | key | refusal | worst | kappa | head s | main s |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| C1 8k x 20, 10 folds | ate | none | 2.5e-15 | 2.09e3 | 0.260 | 92.8 |
| C2 20k x 20, 3 folds | ate | none | 1.4e-15 | 2.62e3 | 0.201 | 20.8 |
| C3 4k x 20, three arms | ate[1.0 vs 0.0] | `truncation_active` | 0 | 5.92e3 | 0.235 | 59.5 |
| C3 | ate[2.0 vs 0.0] | `correction_unstable` | 0 | 5.92e3 | 0.287 | 199.9 |
| C4 2k x 20, in sample | ate | none | 4.3e-15 | 993 | 0.021 | 0.247 |
| C5 20k x 20, three arms | ate, att, atc of both contrasts | none on all six | 1.4e-14 | 8.78e3 | 0.38 to 0.47 | 89.5 to 112.8 |
| C6 8k x 20, `C=np.inf`, rank 72 of 73 | ate, att, atc | none | 4.8e-15 | 6.35e3 | 0.45 to 0.52 | 97.4 to 102.8 |
| C7 separated, 200 rows | ate | `singular` | 0 | 2.3e133 | 0.002 | 0.002 |

kappa is the number `_stacks` computes per fold. On the Cholesky route that is the `eigvalsh`
ratio of J_k. On a rank-deficient fold it is `_pseudo_inverse`'s condition over the expected
rank. `gateC.out`'s first probe took the `eigvalsh` ratio on every fold. On C6 that ratio
includes the null eigenvalue the rank already excludes, so it read 5.5e16. `gateCk.out` re-reads
kappa with the `_stacks` definition and gives 6.35e3 for C6, which matches section 2.11's
6.4e3. It leaves the other cells unchanged. This change touches only the probe's `kappa` mode,
so the `call` mode that produced `gateC.out`'s values and times is unchanged.

**S: the first stop and its diagnosis** (`gateS.out`, `gateS_main_modules.out`). The four modules pass
at the head: 506 tests, about 22 s. Two of them differ from main:

- `test_omitted_variable_plugin_second_order.py` has 36 insertions and 14 deletions. W10 runs on
  the frozen dense engine, `_parts` reads Q through the block operator, and M16's mutation wraps
  the per-fold `_sandwich`.
- `test_omitted_variable_plugin_limits.py` has 62 insertions, all of them the theta-edit control.

Section 4 of the same plan asks for each of these changes. It says "W10 moves to the oracle",
"`_parts` and M13-M17 are rewritten against it", and it adds the theta-edit control. Both
implementation reviews checked the edits as necessary and not gamed. The S line ("none edited",
taken from the prototype run `suite3.out`) and section 4 therefore cannot both hold.

As a diagnosis, main's four modules were run unedited against the head:

- 437 tests pass and 67 fail, all in the second-order module.
- 64 of the failures are W10's closed-form tests (`test_the_jacobian_vector_product`,
  `_second_directional_derivative`, `_rows_are_complex_analytic`,
  `_information_is_the_summed_jacobian`, 16 each). They call `PluginStack.rows`, `jvp` and
  `second_directional`, which the dense engine had and the block engine removes.
- One failure is `_parts` (`test_every_in_sample_term_is_of_order_one`), and two are M16, which
  patch the old `_sandwich` signature.
- Main's unedited limits module passes in full, so the theta-edit control only adds to it.

No failure is a wrong value. Each one is a removed method or a changed hook signature.

**Fit times** for the lines are those of section 1.3 (`proto2/fitq2.out`, `fit_A1_st.out`); the
gate did not refit. The head's times read 1.08 to 1.17 x the prototype's on the A cells, inside
every line. A4's time ratio to the fit moves from 0.62 to 0.72.

**Files.**

- `gate4.sh`, `p4_gate.py`, `judge4.py`: the runner, the probe and the judge.
- `fitbench.py`, `fitc.py`: the fit scripts that made the pickles.
- `gateA.out`, `gateB.out`, `gateC.out`, `gateCk.out`, `gateCs.out`, `gateS.out`,
  `gateS_main_modules.out` and `gateD.out`: the raw records.
- `proto/`, `proto2/`, `proto3/`: the prototypes the plan measured.
