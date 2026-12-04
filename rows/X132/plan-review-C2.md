# X132 Part C plan review, C2

Reviewed: `rows/X132/plan-C.md` rev C2 (2026-12-04), against review C1 (`plan-review-C1.md`), Part A
(`plan.md` rev 13.3), Part B (`plan-B.md` rev B2, only where Part C reuses its 2.2, 2.3, 2.7 and
5.2), and cleverly-tmle `db62f9e780` (main). Probes are in `rows/X132/review-C2/`
(`gate_power.py`, `band_floor.py`, `skip.py`, `endpoints.py`, each with its `.log`; numpy/scipy,
each under two minutes).

## Verdict: amend then implement

The rework resolves most of C1. The mediation identities are right for the block they target. The
tie rule now matches `engine.py`. The skip sampler is exact. The telescoping and monotone-`Omega`
claims hold. The IPCW censoring variance is unbiased where the floor does not bind. The two-phase
two-term variance is right for the augmented form. The Hotelling `F` statement is correct. Four
amendments remain, three of them major, and all are local to 2.1, 2.3, section 4 and 5.2:

- **MA1.** As written, most pilot gates in 5.2 cannot pass, even for an exact reference, at the
  stated `R` and the family's `alpha'`. The fallbacks would then ship whatever the references'
  real size.
- **MA2.** The floor rule for the 2.3 band is wrong. Dropping the censoring term on floored rows
  understates the variance, so the band rejects too often. The plug-in centre on those rows also
  needs values the record does not hold.
- **MA3.** Two of the five mutations in the section-4 table relabel the member consistently, so
  their mean is zero at the truth. Neither has a nonzero witness, and their study controls cannot
  reject on an oracle law.

---

## C1 findings: status

| C1 | status | note |
| --- | --- | --- |
| M1 mediation weights | resolved, with one scope error | the `h`, `r`, compatibility and incremental identities check against `_Clever.y` (`_mediation_targeting.py:269-284`), `_b_column` (`:751-765`) and `_jd` (`:704-707`). But the static fit's blocks are `(1,1), (1,0), (0,0)` (`mediation.py:955`), and `H_Y` divides by `h` only when `a' != a*` (mi1) |
| M2 storage and cost | resolved | the streamed sums are exact (telescoping, monotone `Omega`), and the skip sampler is exact (`skip.py`). The `PAIR_CAP` arithmetic and the storage site need fixing (mi2, mi3). Above the cap, a better reference exists (mi4) |
| M3 tie convention | resolved | `u_k < X_i` for an event row and `u_k <= C_i` for a censored row match `engine.py:14-16` and the `own` index (`:1697-1699`). The censored row's own step must stay in, because it carries the observed zero label, and the plan keeps it. Its stated reason ("the step at its own event time is not a factor of its weight") applies only to event rows. That is a nit |
| M4 independent censoring | resolved | 2.2 null and "cannot show"; 2.3 states the assumption |
| M5 blip | resolved | Part B 1.1 item 6 |
| M6 case-control and replicate | resolved in structure | the gates themselves fail MA1. Smaller points are in mi7 and mi8 |
| M7 two-phase | resolved | the augmented moment and its two terms are right (see 2.6 below). Its augmentation needs a witness (MA3) |
| M8 two-phase test | partly | the test now separates the two terms, but it quotes the *unaugmented* probe values, and the cross-fitted `G_hat` must be held fixed for the conditional check to be exact (mi6) |
| M9 compatibility refusal | resolved | |
| M10 pilot and mutations | not resolved | the gates are unpassable (MA1), and two mutations have no witness (MA3) |
| m1-m11, nits | resolved | m5 was adopted in a wrong form (MA2). m4's "replaces the within-cluster term" is ambiguous (mi8). m7's learned-fit cells are incomplete (mi9) |

---

## Major

### MA1. 5.2: at the stated `R`, the gates fail an exact reference at the family's `alpha'`

**Problem.** A reference passes when the 99% upper Clopper-Pearson bound of its member-level rate
is at most `1.5 alpha'` and the 99% lower bound is at least `0.4 alpha'`, with `alpha' = 0.05/m`.
The table uses `R = 10,000` for the member references and `R = 4,000` for the bands. The pass
probability of a reference whose rate is exactly `alpha'` (`gate_power.log`) is:

| `m` | `alpha'` | `R = 4,000` | `R = 10,000` | `R = 40,000` |
| --- | --- | --- | --- | --- |
| 4 | 0.0125 | 0.783 | 0.997 | 1.000 |
| 10 | 0.005 | 0.141 | 0.782 | 1.000 |
| 20 | 0.0025 | 0.000 | 0.302 | 0.982 |
| 50 | 0.001 | 0.000 | 0.000 | 0.650 |
| 200 | 0.00025 | 0.000 | 0.000 | 0.000 |

The `m = 4`, `R = 10,000` cell reproduces A's own figure (0.997, A's P0-d row), so the computation
matches A's.

These families are not small:

- The mediation, ATMLE and continuous-survival calibration families count X130's slope reports
  plus the new members.
- 2.3's band family is "every banded row of the call". That is covariates × (1 + 3 × horizons)
  rows, about 50 at five covariates and three horizons.
- B 2.7 puts an over-time band family near 200.

So the band rows (`R = 4,000`) fail with certainty, and the mediation, survival and design rows
(`R = 10,000`) fail more often than they pass once `m >= 15`. Each fallback then ships: empty bands,
numbers only. That outcome is decided by `R`, not by the reference. The table also does not say
whether "member-level rate" counts data sets (as A's P0-d did, for one member) or member × data set
indicators pooled over the family. The second gives more counts, but they are correlated, and a
Clopper-Pearson bound on them is not valid.

**Fix.**

- Size `R` per row by A's rule. Give each gate's pass probability at an exact `alpha'` and at a
  stated tolerable rate, as A's 5.x table does. A pass probability of at least 0.95 at exact size
  needs `R` of about `100/alpha'`, so 40,000 at `alpha' = 0.0025`.
- Where that is too expensive, gate in A's B2 form instead:
  - the family-wise finding rate on oracle scores, upper bound at most 0.075 at nominal 0.05;
  - each member's rate at 0.05;
  - the `alpha'` tail as a recorded, ungated rate.
- For bands, use the family-wise form. A per-row gate at `alpha' = 0.05/50` is not attainable.
- State the counting unit.
- Part B's 5.2 uses the same gate at `R = 10,000`. Flag it to B's reviewer.

### MA2. 2.3: the floor rule understates the band variance, and the centre on floored rows is not computable from the record

**Problem.** 2.3 says: "where the floor binds, the weight does not move with `K`, so those rows'
linearized perturbation is zero and their censoring term is dropped. Keeping it would overstate
the variance." That is backwards. A floored known row carries `K/floor`. Only the denominator is
fixed, and `K` still varies. Given `(A, L, T)`, the row's censoring variance is
`w_f^2 S (1 - S) X^2`, with `w_f = 1/floor`, and it is not zero. Its IPCW estimate is
`sum_known K w_f^2 (1 - S) X^2`. The row's treatment part also stops being A's null form, because
`E[1{A = a} K w | A, L, T] = 1{A = a} S(tau-)/floor` depends on `T`.

The centre has the same problem. "K replaced by `S_c(tau-)` and the arm by `p1`" needs:

- `tau = min(T, h)` on rows censored before `h`, whose `T` is unobserved;
- `S_c(T-)` at the arm the row did not receive. `retention_at_time` holds only the received arm
  (`engine.py:343`, `:1803`).

Off the floor these terms cancel, since the weighted indicator has conditional mean one, and nothing
is needed. On the floor they do not cancel.

**Evidence.** `band_floor.py`: censoring draws given `(L, T)` with `S` correct, floor 0.05, and the
floor binding on 0.5% of rows. The Monte Carlo variance is 3,413, and the exact
`sum w^2 S (1 - S) X^2` is 3,423.

| estimate | mean | ratio to MC | rate of `|z| > 1.96` |
| --- | --- | --- | --- |
| the plan's rule (floored rows dropped) | 2,757 | 0.81 | 0.095 |
| floored-weight IPCW `K w^2 (1 - S)` | 3,438 | 1.007 | 0.070 |

The second rate is above 0.05 because the law is deliberately heavy. The point is the first
estimate's 19% shortfall from half a percent of rows.

**Fix.**

- Use `sum_known K w^2 (1 - S) X^2` with the floored weight on every known row. It is unbiased for
  any floor.
- Write the centre on floored rows in IPCW form over the known rows. This replaces
  `1{A = a} K w` by its received-arm conditional mean, reweighted by `K/S`, and so needs no
  unobserved `T`.
- Either derive the floored rows' treatment term from the received-arm quantities, or print the
  floored share and leave the band empty above a stated share, with the reason.
- Add a floored row to test 4.2's IPCW Monte Carlo (the current test is blind to this rule), and a
  floored-share cell to P0-C's band row.
- Delete the sentence "keeping it would overstate the variance".

### MA3. Section 4 mutation table: the censoring-step and tilt mutations have mean zero at the truth

**Problem.** CLAUDE.md requires a nonzero witness for each component that can vanish at the truth.
The table maps each mutation to a witness, but two of them are consistent relabelings:

- **Censoring step, "label censored, score `lambda_k`".** The ratio becomes
  `rho = (1 - Y)/lambda_k`, and `E[rho] = lambda_k/lambda_k = 1` under the null. It is still a
  martingale difference. The study's mutation control on an oracle law does not reject, and no test
  in 4.2 is named that fails on it. The only test that would catch it is a pin of the member's `M`
  against the engine's `1/(pi S_c)`, and that test reads the storage, not the member's ratio.
- **Tilt, "`delta` and `1/delta` swapped".** If `Y = delta_A` and `s~ = 1 + (delta - 1) g` are both
  swapped, `E[Y'/s~' | W] = 1` at the truth. 4.1's "the incremental tilt and `g_delta`-weighted `h`"
  states no law and no value.

Two components the rework adds also lack a witness:

- **The two-phase augmentation.** `E[(C/pi* - 1) G_hat | V] = 0` when `pi*` is correct, so 4.5's
  "keeps mean zero with a fitted `pi*`" cannot see a sign or a missing `G_hat` term.
- **The compatibility member's arm.** Reading `g(a')` for `g(a*)` also has mean zero at the truth.

**Fix.**

- Choose mutations that are nonzero at the truth, as A's `1/(1 - s)` is:
  - censoring: label "not censored" with score `lambda_k`, so `rho = Y/lambda`, whose mean is
    `(1 - lambda)/lambda`;
  - tilt: swap `delta` in `s~` only.
- Alternatively, keep the current mutations and give each one an exact-law witness on a
  miscalibrated law with the two values stated, plus a study cell that gates the difference (B 5.3's
  unit-weights control).
- Add an augmentation witness: an enumerated law with a wrong `pi` and the true
  `G(V) = E[xe | V, C = 1]`. The shipped sign has mean zero there, and the flipped sign or a dropped
  `G` term does not.
- Add an exact value for the compatibility arm on an incompatible law.
- Add the tie mutation to the table. It is in 4.2 and 5.1 but not in the table.

---

## Minor

### mi1. 2.1: the `h` member and the compatibility member apply only to block `(1, 0)`

The static fit runs blocks `(treated, treated), (treated, control), (control, control)`
(`mediation.py:955`). In `_Clever.y` the `h` factor is `view.h[:, control]/h_clipped[rows, index]`
(`_mediation_targeting.py:280-284`). It is exactly 1 when `a' = a*` (up to the clip), so `H_Y`
divides only by `g(a')` and `r` there.

For those blocks, the plan's "`h` at arm `a'`, for each block" reduces to
`(1{A = a'} - h(a'))/g(a')`. That tests something the weight does not divide by. It also adds
members to the Bonferroni family. The compatibility condition likewise matters only for `a* != a'`.

Fix:

- restrict both members to blocks with `a' != a*`;
- say that the equal-arm blocks are A's `g` member and the `r` member;
- add the `has_z = False` case (no `q/r` ratio, no `r` member);
- name the `r` member's groups (on `q/r`, the size of the factor), which the plan leaves unstated.

### mi2. 2.2: `PAIR_CAP` is stated two ways

The plan says "when `n M <= PAIR_CAP = 10^7`" and then "about 100 MB at the cap, which is `n` near
4,500". At 10 bytes per pair, 100 MB is `10^7` *pairs*. Pairs number about `n M/2`, which gives
`n` near 4,470. A cap of `10^7` on `n M` gives `n` near 3,160 and about 50 MB.

The difference decides which path P0-C's `n = 4,000` survival row takes. State the cap on pairs.
Count the storage in the engine's memory model (`check_max_memory_bytes`). Have P0-C's above-cap
row force the fallback by patching the cap, as A's S1N did.

The per-pair record can also be one `float64` per pair (`Omega_k`, see mi4): `lambda_k` and
`M_{k-1}` follow from consecutive `Omega`, and the group follows from `Omega`.

### mi3. 2.2: the storage site and the "two-pass count"

`_counted` is not a two-pass count. It is a per-block once-only flag inside `_weight`, which runs
on every walk visit to a block (`engine.py:2144-2164`, called from `problem`, `:2206`). The record's
censoring readers are already computed in a separate first pass over the blocks, before the walk:
"One pass over the blocks: … the censoring readers the record stores" (`engine.py:1690-1805`). That
pass recomputes the full-grid `retention` per block.

The edges need every row's target-time retention, which that pass produces. So the sums need a
second pass, either:

- a second loop over the blocks after the first pass, or
- the walk's first visit to each block, guarded by `_counted`.

State which. Write the fields with the existing censoring readers, not "where the weight is
computed". Also say that 2.2's first paragraph is wrong to say `S_c` is computed "inside the walk"
only.

### mi4. 2.2: above the cap, a redraw from run endpoints alone is available

`skip.py` confirms the plan's skip sampler: the KS test between direct Bernoulli draws and skip
draws gives `p = 0.97`, and the variances agree with the predictable variation. It also confirms
an identity that removes most of the per-pair need. On the observed path:

- the run's cumulative `-log(1 - lambda)` is exactly `log(Omega_k/Omega_start)` (maximum gap
  `3.6e-15`);
- a zero draw contributes exactly `Omega_k`;
- `A_run` equals `Omega_end - M_start`.

In the continuous-time limit, the zeros are a unit-rate Poisson process in `log Omega` over each
group's interval `[Omega_enter, Omega_exit]`. The only discrepancy is the grid overshoot.
`endpoints.py` compares this with the exact discrete redraw:

| run | variance ratio | KS `p` |
| --- | --- | --- |
| 2,000 steps, `lambda <= 0.002` | 0.995 | 0.23 |
| 400 steps, `lambda <= 0.03` | 1.006 | 0.46 |
| 40 steps, `lambda <= 0.25` | 1.085 | `3e-12` |

In the first two runs the 0.9975 quantiles agree.

This redraw needs only an `(n, G, 2)` array of entry and exit `Omega`. Add it to P0-C as the
above-cap candidate ahead of the chi-square, which B's own probe found at 2.2 times nominal in the
0.0025 tail. Keep "numbers only" as the last fallback.

### mi5. 2.2: grouping and edge cases

- Edges from deciles of `1/(pi S_c)` at the target times depart from B 2.3's equal-count edges over
  pairs. Most pairs sit at early, small `Omega`, so the lowest group can absorb most of the moment.
  Say that this is a departure, or take the quantiles from the first pass's pair values. The first
  pass already loops over every pair.
- `censoring_jumps` is clipped to `[0, 1]`. At `lambda_k = 1`, `Omega` and the null variance are
  infinite. State the rule: the row exits with its step counted in the bound share, or a refusal.

### mi6. 4.5: the two-phase test quotes the unaugmented values, and `G_hat` must be fixed

The values "conditional 135,018 against total 164,321" are review C1's *unaugmented* moment. The
shipped member is augmented. Its sampling term is on `x e - G_hat`, so its values differ, and the
population term is a larger share.

With `G_hat` cross-fitted on the same phase-two draw, the fixed-cohort Monte Carlo includes
`G_hat`'s own variation. The conditional check is then not exact. Run the unit test with a fixed
`G` function, either oracle or fitted once outside the loop, and compute its own expected values.
Leave the cross-fitted `G_hat` to P0-C's fitted-`pi` row.

The variance formulas should also carry the user weights that 2.6 names as part of `d_i`. The
population term then becomes `sum (C/pi*) user^2 (1 - s)/s e e^T`, and likewise the sampling term.

On the question asked: the two-term variance is right for the augmented form.

- `E[m | cohort] = sum x e`, so the cohort term is the null form.
- `Var(m | cohort) = sum (1 - pi)/pi (x e - G)^2`, whose IPW estimate is the stated sampling term.
- With a fitted or tilted `pi*` and a consistent `G_hat`, estimating `pi` does not change the
  first-order variance.
- With an inconsistent `G_hat`, the formula is conservative.

Say so in 2.6.

### mi7. 2.6 case-control: the bootstrap-t is a valid construction, with two gaps

The construction is valid: resample within outcome strata (sets in design II), hold the score and
groups fixed, centre at the observed moment, and studentize per replicate. It matches the
fixed-count design, and the claim of second-order accuracy is the usual one for a studentized
statistic, now gated. Two gaps remain:

- **Estimated prevalence.** For a design-I prevalence estimated in an independent sample, the
  estimator adds the Appendix variance term (`two_phase.py:31-33`). The bootstrap must also draw
  `q0*` from its sampling law each replicate, or omit those fits with a reason.
- **Singular replicates.** A replicate can leave a group's sandwich singular, because low-score
  groups are sparse. State the rule: a pseudo-inverse with the rank recorded, or count the
  replicate in the tail as A does for empty arms.

### mi8. 2.6 replicates: state that `V` is the whole variance, and give `nu` per type

- "It replaces A's within-cluster term; it is not added to it" can be read as keeping A's
  null-form diagonal and replacing only the cross term. That would double-count, and it breaks the
  Wishart reading of section 0. Say that the replicate variance replaces A's whole variance, both
  the null-form and the cluster term.
- `nu` is `replicate_df` per type: BRR and Fay by rank minus 1, JK1 by groups minus 1, JKn and
  bootstrap by groups minus strata (`replicates.py:873-889`). It is not "PSUs minus strata"
  throughout.
- P0-C's replicate row covers JKn (`nu = 30`) and bootstrap (`nu = 60`) only. BRR and Fay usually
  have small `nu`, where `G <= nu - 10` bites hardest, and the study cells include them. Add a BRR
  row at `nu` about 16, or say why JKn covers it.

### mi9. 5.1: learned-fit size cells are still missing for three families

C1's M10 asked for "learned-fit size cells for every new reference". 5.1 has them for mediation
(GLM false alarm), the bands and the designs. It has none for:

- the continuous-survival cumulative member, oracle size only;
- continuous longitudinal, oracle size only;
- ATMLE, where "size and detection" does not say whether oracle or learned.

Add a correct cross-fitted fit cell for each.

---

## Nits

- **n1.** 2.2 says the censored row's steps run to `u_k <= C_i` because "a row's weight uses
  `S_c(u-)`". For a censored row the step at `C_i` is not a factor of its weight either. It is in
  the member because it is in the censoring hazard's risk set and carries the zero label. Say that
  this is the reason.
- **n2.** 2.1 incremental: `g_delta` for the `h` weight should be computed from the initial
  out-of-fold `g`, the same `g` the tilt member reads. Say so, since `_b_column` computes it from
  the targeted `g1`.
- **n3.** The skip sampler's cost "`O(rows × runs × (1 + zeros))`" leaves out the binary search per
  zero. Write it as `O(rows × runs + zeros × log M)`, and say that it is vectorized over rows.
- **n4.** 5.2's two-phase row fits a full two-phase TMLE per data set (`R = 10,000`). The member
  statistic needs only `g`, `pi*` and `G_hat`. Say whether the pilot runs the shipped fit or the
  statistic alone, as A's P0-d states.

---

## Spot-check record

These anchors match `db62f9e780`:

- `_mediation_targeting.py:14-16, 262-284, 580-588, 650, 704-707, 751-765, 1192-1199`;
- `_mediation_nuisance.py:252-256`;
- `engine.py:14-16, 323-343, 1476, 1690-1805, 2144-2177`;
- `balance_time.py:1052-1218` (the known set, the joint weight `1/floor(pi S_c(tau-))`, the
  censoring weight `1/max(S_c, floor)`);
- `longitudinal.py:291-304, 377-393, 1083-1086`;
- `atmle.py:993, 1048-1049, 1766, 1868, 2342-2350`;
- `_weight_refusals.py:111-136`;
- `two_phase.py:15-25, 1617-1680`;
- `replicates.py:24-28, 873-889`.
