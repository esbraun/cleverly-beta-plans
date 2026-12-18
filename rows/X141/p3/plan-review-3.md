# X141 part 3 plan review, round 3

Plan: `rows/X141/p3/plan.md` rev 3 (plans commit `87cfb5cdc85`). Code read at `/tmp/main-wt`
(`f1be1d38`). Probes ran on an archive of it in
`/tmp/claude-0/-home-user/f935d3b4-3588-519d-b6a5-621bd462ab68/scratchpad/p3r2/`: round 2's
`prefprobe.py`, plus `grad.py` (new). Neither repository was touched.

## Verdict: REVISE

The design is now right: the blip family is built phase by phase, its range is `BLIP_RANGE` alone,
the centre is K = 10, the reductions are flat and the C1 and C2 definitions are concrete. Two
items still need a text fix before implementation:

- One term table contradicts the measurement it cites (M1).
- One planned test cannot pass (M2).

Neither needs another full review round. The rest are minors.

## Round-2 findings

| finding | status |
| --- | --- |
| B1 | resolved: own family, `D_t` only as a covariate, range `BLIP_RANGE` alone (plan.md:237-339) |
| B2 | resolved in structure. `R_pref` is wrong (M1 below), and several counts use `q_t` where the code holds `k_t` (m1). |
| M1 | resolved: K = 10 centre, K = 2 and 5 cells, range from every fitted bound |
| M2 | resolved, but `Rp` is my round-2 error; see m2 |
| M3 | resolved in Layout. The section 4 bitwise test is wrong (M2 below), and plan.md:175 is stale (m3). |
| M4 | resolved: band from the paths' gap, full statistic list, two fits per replicate |
| M5 | resolved: increment above entry, predictions from `P_run` |
| m1-m6 | resolved; two caveats on m5 and on the resident-set mode (m6, m7) |

---

## Majors

### M1. `R_pref` counts transient arrays as retained, against the probe it cites

The plan has `((2K + 2)(s - 1) + K + 3) q_s + (s - 1) q_s` (plan.md:286). What a `PrefixFit` keeps
(`_prefix.py:577-580`, `:655-670`):

- `fold_initial`, `K (s - 1) q`;
- `initial` and `targeted`, `2 (s - 1) q`;
- `target` and `curve`, `2 q`;
- each node's `Fluctuation.targeted`, `(s - 1) r`.

`outcomes`, `pool` and `jobs` are locals of `target_prefix` and are freed when it returns.
`lower` and `upper` are `(q,)`, not pool-sized.

The probe confirms it. `PrefixFit` 2 (s = 2, q = 9, K = 5) holds 140.3 units: 51 of
`absolute_score_weights`, 8 of `targeted`, and 81 for the rest. 81 = `(K + 2) * 9 + 2 * 9`
exactly. The plan's formula gives 189.

**Fix.** Use `R_pref = sum over prefixed s < t of [((K + 2)(s - 1) + 2) q_s + (s - 1) r_s]`. The
transient arrays belong in `P_run` alone, where they already are.

### M2. The section 4 bitwise test cannot pass as written

plan.md:506-507 asks for bitwise `loglik` and `score` after one Newton iteration. The step comes
from the gradient and Hessian sums, which section 2 itself keeps as the one rounding difference.
`grad.py` shows `x.T @ v` on the indicator design differs bitwise from both `sum(axis=1)` and
`cumsum` in 30 of 30 trials, and the Hessian diagonal does too. So `epsilon`, the moved values,
`loglik` and `score` all differ after one step.

**Fix.** Test bitwise equality where the inputs are identical:

- `score_initial`, `score_scale`, the initial `quasi_loglik` and `total_weight`, at
  `max_iter=0` or by calling the reduction helpers on shared arrays;
- a line-search `quasi_loglik` at a shared `epsilon`.

Keep the post-step fields under the rounding bound.

---

## Minors

- **m1. Counts with the wrong shape.** Several counts use `q_t` (about `k^2/2`) where the code
  holds about `k` columns:
  - `E_phi`: `phis` is `(n_t, k_t)`, so the term is `(n_t / n)(k_t + 1)` (`blip.py:1311-1331`).
  - `R_piece`: `_NodePieces.curve` is `(n, H C k)` on the full panel (`blip.py:673-681`,
    `:717-731`). It holds no kappa.
  - `F_curve`: the estimates copy `H C k` curves per node (`blip.py:1505-1516`).

  At k = 8 these overstate by about 5x, which costs the `<= FACTOR * peak` upper bound. Use
  `H_t C_t k_t`.
- **m2. `Rp` is `sum p_t`, not `R * sum p_t`.** I was wrong in round 2. The dict comprehension
  (`structural.py:2619-2622`) builds one regimen's `_regimen_inputs` per iteration and frees it,
  keeping only `(value, curve)`. `Rg` (the curves, about 3R) stays as written.
- **m3. Stale text.** plan.md:175 still says `total_weight` "is `r * sum(loss[mask])`", against
  plan.md:145. Section 7 still says "composed prediction".
- **m4. Phases missing.**
  - The retention phase (`fit_prefix_retention`, `blip.py:1142-1167`), which has K-fold
    learners and is not a term. Add it as a phase or show from the pilot that `A_1` dominates it.
  - In `P_run`: the per-node loop transients (`start`, `outside`, `outcome`, `result`,
    `carried`, `after`) and the curve loop at the end (`_prefix.py:603-653`). That is about 5 to
    8 q, not proportional to `(t - 1)` or K. Add `P_tmp = c q_t`.
  - The `(t - 1) r_t` of `Fluctuation.targeted` that a running call holds.
  - Say whether `workers` is the largest per-phase share or a sum.
- **m5. Where the kron code lives for C1.** C1's `_prefix._STACKED` switch keeps the kron path
  as dead code in `src/`. Put the kron solve in the C1 runner or a `tests/` helper that patches
  `target_prefix`. The unit tests build the kron design themselves. A "replicate with a recorded
  near tie" should mean a decision that differed between the paths and has a recorded tie, not
  any statistic that fell within its band.
- **m6. The 1M memory cap.** `prlimit --as 14G` caps virtual address space. Allocator and
  OpenBLAS reservations count toward it, so a `MemoryError` can fire well below 14 GB of RSS.
  Use a cgroup cap (`systemd-run --scope -p MemoryMax=14G`, or a child cgroup) instead, or check
  the headroom on the 300k run under the same cap. The main k = 8, 100k C2 cell (about 10 to
  11 GB, from the allocation bound) must run alone; say so.
- **m7. Resident-set and process-tree modes.**
  - `VmHWM` includes the interpreter and imports. Record peak RSS above the RSS at start of fit,
    as `x169_f2_memory/p08.py:46-52` does.
  - cgroup `memory.peak` counts page cache, so drop caches before the cell or read `anon` from
    `memory.stat`.
- **m8. C2's "within its prediction on both commits".** Main's kron constants (3.75 and 0.85)
  come from one probe at n = 20k and r = 20. Give main a band, for example ±25%, rather than
  `<=`, so that the diagnosis row cannot fail on a constant.

## Checked against the code

- **`P_run` reconciles with the probe at unit constants.** At node 2 the terms give 205 against
  207 measured once the kron part is removed. At node 3 they give 170 against about 200; `P_tmp`
  in m4 covers the gap.
- **The stage-A and pre-node terms match the arrays the code builds:**
  - `A_ff` is `K L H`.
  - `A_msm` is `L^2 k H^2` (`blip.py:486-507`).
  - `P_cur`, `P_slot` and `P_tgt` match `_read_node` (`blip.py:650-690`, slimmed at `:1190`).
  - `P_jobs` is `K q` (`_prefix.py:566-571`), and `P_fold` is `2K (t - 1) q` (`:572-580`).
- **SNMM.** `Rg`, the band (`structural.py:1469`), `draw_resident` and the guard position
  (`:1651`/`:1670`) are correct.
- **The pre-pass.**
  - `preview=False` and `_at_node` are right.
  - Reading the weight without kappa matches `_plan_prepared` (`blip.py:1888-1891`).
  - With `_check_memory=False`, `_preflight` computes no counts (`estimator.py:8582-8597`), so
    the shared count helper is needed.
  - Skipping the prediction under a preview inside a fit matches `estimator.py:8583`.
- **Layout.** The flat `quasi_loglik`, flat-weight `total_weight` and `cumsum` scores are
  bitwise right on identical inputs (`sums.py`, `sums2.py`).
