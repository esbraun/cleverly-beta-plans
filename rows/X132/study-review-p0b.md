# Study design review: X132 Part B, pilot P0-B

Harness `tests/studies/inverse_weight_calibration_longitudinal_pilot.py` and laws
`_inverse_weight_longitudinal_laws.py` (branch `claude/project-thread-nzzhpp`), against plan-B 5.1-5.2.
Evidence: the smoke records in `scratchpad/p0b-merged/` (2 keys per group), plus exact binomial
arithmetic and law simulations (`scratchpad/rev_p0b.py`, `rev_p0b2.py`).

## Verdict: fix first

LB4 cannot show its target failure with the harness's learner (finding 1). Fix 1 and re-smoke LB4
before the run. Fixes 2 to 5 are cheap and belong in the same change.

## Findings

**1. Blocking. LB4 is correctly specified for the learner it is fitted with.** The node-2
treatment design is `history_design(2) = [W, L1, L2, A1]`, because `markov_order=None` gives the full
history. LB4's node-2 logit is `beta_0 + beta_1 L2 + 0.6 A1 + c L1`, which is linear in that design,
so the main-terms `GLM(family="binomial")` is the true model. It is not the projection
`E[g2 | L2, A1]` that 5.1 requires ("omits L_1"). In the smoke, none of the 12 LB4 fits
(`c` in {-1, -1.5, -2}, n up to 4000) gave a cumulative finding. The smallest cumulative p was 0.017,
against `alpha/23 = 0.0022`, and the node-2 slopes were 0.95 to 0.996. Review B2 expected power
0.998 at `c = -2`, n = 2000, but its probe used an oracle binned projection, not this learner. So
`chosen_lb4()` will return `None`, decision (d) returns `None`, and the 5.3 LB4 cells have no rung to
be sized at. **Fix:** on the LB4 groups (and in 5.3), use a node-2 treatment learner that drops
`L1` and is flexible in `L2` interacted with `A1`. One way is a wrapper that, at design width 4,
drops column 1 and fits a logistic on `[W, spline(L2), A1, A1*spline(L2)]`, and fits main terms at
every other width. Width 4 is unique to treatment node 2: treatment designs have widths 2/4/6, and
censoring designs have 3/5/7 because they include the current arm. Add a design-test assertion on
the widths the wrapper sees. Then re-smoke about 20 keys of `fit-LB4--2-2000` and check that
cumulative findings appear and that the node-2 per-node members stay quiet. P0-B (b) then measures
per-node size on the learned projection, as the plan intends.

**2. Should-fix. The joint pass probability is 0.93, not the plan's 0.96.** The plan counts four
gates: (i) and (ii) on each of LB0 and LB3. `gate_oracle` gates every `cumulative*` member, which is
both regimens, so the harness has six gates.

- Gate (ii) at `R = 2000 m = 22,000`, `alpha' = 0.05/11`, true rate `alpha'` (expected 100): the gate
  passes iff k is in [56, 121], so P(pass) = 0.9821. The redraw's discrete rate at B = 4400 is
  `20/4401 = 1.000 alpha'`, which gives the same figure.
- Gate (i) at R = 22,000: P(pass) = 1.0000 at a family-wise rate of 0.05, 0.9998 at 0.065, and 0.70
  at 0.07.
- Joint: about `0.9821^4 x 1 = 0.930`, treating the always and never members as roughly independent.
- Also, `replicates >= 2000*family` with exactly 22,000 keys leaves no margin: a single untested
  replicate fails the gate.

**Fix:** use `R = 2500 m = 27,500` keys per law. Per gate this gives 0.9959 at `alpha'` and 1.000 at
0.87`alpha'` (the redraw's heavy-weight rate); jointly about 0.984. It costs about
`2 x 5,500 x 3 s = 9 CPU-h`. Keep the `>=` check against the declared count, and restate the
probability in the plan.

**3. Should-fix. Which m the cumulative gate certifies.** The oracle family is m = 11, because
declared scores carry no slopes. On these laws a learned fit's family is 23 (smoke: family 23,
B = 9200). Plan 2.3 justifies the redraw by "the tail that matters is near 0.002". Gate (ii) reads
the tail at 0.0045, so it does not cover 0.05/23 = 0.0022, the tail where review B2 found the
chi-square liberal and the redraw conservative. **Fix (minimum):** the row thread states m = 11 in
the plan. The harness also records each cumulative member's rate at `0.05/23` on the same keys
(expected count 48 at R = 22,000), and the reading reports that rate. Do not gate it: gated at that
R, it would pass with probability only 0.86 at the discrete rate 0.94`alpha'`. **Fix (strong):** gate
at m = 23 by calling `longitudinal_members(result, slopes=12)` (B = 9200), with R = 46,000 per law.
That costs about 120 CPU-h for the oracle part.

**4. Should-fix. The flex learner breaks a design rule, and its smoke result is expected, not a
defect.** `guide/studies.md`: "A bare `HistGradientBoostingClassifier` propensity or density is
miscalibrated below 10,000 rows. Use a shallow regularized booster or a degree-2 logistic
mechanism." X130's slope reading is independent of the member code, and on the same two flex fits
it gives node treatment slopes of 0.47 to 0.52 and censoring slopes of -0.10 to 0.17. The GLM fits
give 0.98 to 0.99 and 0.83 to 0.94. Almost every member p sits at the floor `1/9201`, and the GLM
cell rejects nothing. So the members are reading real out-of-fold overconfidence, as Part A
describes. As set up, though, the cell will read about 1.0 and carry no information. **Fix:** use a
shallow regularized booster (for example `max_depth=2`, `learning_rate=0.05`, `min_samples_leaf=50`,
early stopping) or a degree-2 logistic. Smoke 2 to 5 keys to confirm that the X130 slopes come back
near 1.

**5. Should-fix. Items plan 5.2 records that the harness does not.**

- LB5 and LB6: no laws and no groups. Either add oracle groups (this needs law code for a censoring
  model that omits `A_t`, a competing cause, and a policy node), or record in the brief that they
  are deferred to 5.3.
- The chi-square's rates for the fallback line: `_members` drops `test.statistic` and `test.df`.
  Record both, and compute `chi2.sf` in the summary. This costs nothing.
- The bands' per-row rates: the records hold them, but `summarize` prints only the family-wise rate.
  Add per-row rates.
- 5.2 (e): the over-time family size and the fallback share on LB0 **and LB1** at n in
  {1000, 2000, 4000}. The harness runs `bal-LB0` and `bal-LB3` at n = 2000 only. Add about 20 keys
  each for LB0 at 1000 and 4000, and LB1 at 1000, 2000 and 4000. That is roughly 1 CPU-h.

**6. Note. Decision (d) is decided before the data arrive.** Once LB4 is fixed, its node-2 learner
is calibrated on the followers by construction. Both the per-node treatment members and the pooled
member should then read near size, so "the pooled form detects at least 0.10 more often on both
laws" cannot hold, and the decision will be `per_node`. Separately, the size criterion applies the
family ceiling 0.075 to the pooled members' any-finding rate in `fit-LB0-glm` (R = 1000). That is
lenient compared with a per-member tolerance. The oracle pooled rates are computed but not used.
Say both things in the reading, or have the plan define the pooled member's size tolerance (for
example, the (ii) form on the oracle keys).

**7. Note. The LB1 ladder.** The rule (node-2 slope interval holds 1 in at least 90% of fits at
n = 2000, then the highest cumulative power) is coded faithfully. The smoke suggests `d = -2` will
fail the slope rule (slopes 0.43 to 0.91). At `d = -1` the per-node members reject at the p floor
while the cumulative member is weak. The plan sets no power floor for LB1, which is acceptable
because 5.3 sizes detection at the measured power. Optionally, seed the rungs with common random
numbers (sample seed by n and index, not by group name) to sharpen the comparison between rungs.

**8. Note. The LB3 tail.** On review B2's metric (median of the per-data-set 99th percentile of
`1/S` on node-3 followers, n = 2000), `beta_0 = -1.5` gives 87, or 117 with the censoring factors.
Both are above 50 and consistent with B2's probe, and node 3 keeps a median of about 118 followers.
Record each replicate's 99th percentile in the oracle payload so the reading can state it.

**9. Note. Seeds are separated correctly.** Sample and fit seeds come from SHA-256 digests of
distinct labels ("sample" or "fit", stream, group, index), passed as `SeedSequence` spawn keys. The
pilot and smoke streams are distinct, and each law and rung has its own name, so its data are
independent. The pooled member reuses `fit_seed`, but under a different member name. The
declaration must use a stream label other than `x132-p0b`.

**10. Note. Gates are read by code; timing.** Every gate and decision is computed in
`summarize`, and `stop` lists failing laws. Add explicit per-kind fields (cumulative numbers-only,
inverse-weight family numbers-only) so the consequence in 5.2 (a) is read by code too. In
`fit_record`, `seconds_reading` times `learners()`, which reads the cached facade. The following
`nuisance_models()` call is not timed, so record its time separately or state the caching. Budget
after fixes 2 and 5: about 62 + 9 + 1 = 72 CPU-h, against the plan's estimate of about 60.
