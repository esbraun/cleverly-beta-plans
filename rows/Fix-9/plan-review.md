# Fix-9 plan review (rev 1)

**Verdict: amend then implement.** Blocker 1, major 6, minor 12, nit 2.

Reviewed 2026-11-13 against `rows/Fix-9/plan.md` rev 1 and its probes. Code read at cleverly-tmle
`0ffb28e5` (HEAD of `claude/project-thread-3rxpsh`, clean). X70 read with `git show` at
`origin/claude/x70-part-c` (tip `953fe59`; the plan read `92036ad`, and the cited test lines still
match). I edited no repository file. My scratch checks are in `/tmp/claude-0/fix9-review/`. They
reuse the plan's `grids.py`, `mm.py` and `law.py` unchanged and import cleverly from the
`0ffb28e5` tree. Each check ran in one process, under 5 minutes.

The diagnosis is right, and so are the estimand, the EIF, the remainder and the linear-remainder
verdict. The combination of a refined grid and a log-linear reading is the right direction, and
the plan's own numbers check out. Four things go wrong. A single extreme dose undoes the fix.
The "exact for exponential pieces" property fails on the unequal widths the refined grid
produces. The grid specification contradicts itself when `n/K < 20`, which every `oracle_bins`
study hits. Some learned-hazard results that count against the chosen design are missing from
the plan.

## Verified plan claims

| claim (plan section) | verdict |
| --- | --- |
| Every `file:line` in section 0 and 3 (density.py 86-93, 220-252, 239-244, 372-396, 412-432, 553-580, 890-900, 1112-1160; policy.py 131, 1582-1650, 1633, 2884, 3004-3007, 4628-4641, 5100-5103, 5212-5220, 5682, 5721; joint_density.py 76, 1150-1208, 1376-1382; targeting.py 443-449; estimators/dose_response.py 643-667, 763-766; dose_response.py 357-388; validation/longitudinal.py 1180, 1199; _nuisance.py 2085-2089; sequential.py 2185-2186; methods.py 450-459; tmle.py 1536; known_mechanism.py 75; library.py 53; test_density.py 100, 196-209; discrete_law_shift.py 84-87; discrete_law_shift_cde.py 166; discrete_law_vector_density.py 48; test_vector_density_route.py 1012, 1033; test_oracle_shift.py 278; X70 test 513-518) | verified (opened each) |
| The list of src readers of the binned density (3.1-3.4) is complete | verified. `grep -rn "bin_probabilities\|\.widths\b\|_lookup\|mass_between\|density_at\|bin_edges" src` finds no reader beyond the plan's. X70's diff adds none |
| EIF, `R2 = E0[(r^ - r0)(Q0 - Q^)]`, capped-shift ratio (2.1) | verified by derivation; matches `probes/law.py:47-58` |
| Linear-remainder verdict: product, not linear (2.2) | verified. No regression is fitted on an estimated index. The grid uses only the marginal of `A` |
| 1.1 representation table (shipped, oracle K, refined histogram, equal-mass minmod, linear minmod, chosen, half width, double width, dyadic) | verified against `reprh_shift0.jsonl`, `reprl2_shift0.jsonl` (for example chosen `MM_hybrid20` 0.084, 0.0475, 0.0207, 0.0192) |
| 1.2 TMLE-level oracle numbers (G 0.037-0.072, median 0.045; 0.017, 0.021; T 0.030-0.038; 0.007, 0.007) | verified, `repro6.jsonl` |
| 1.2 learned-hazard table at n = 20,000 | verified, `repro9.jsonl`. Rows the plan leaves out are in finding 4 |
| Wrong-Q remainder proxy (-1.0, -2.1, -5.8 shipped; 0.06, 0.10, 0.03 chosen; T 0.015, 0.007, 0.003) | verified, `drproxy0.jsonl`, `drproxy1.jsonl` |
| "fails 38 tests in six files" under the reading-only patch | reproduced (38 failed, 186 passed, `six.log`). The list is incomplete (finding 13) |
| `B` = 32, 51, 87, 136 at the default core; outer widths 1.2-2.1 | consistent: my draws give B = 31 (n = 2,000), 73 (n = 20,000), widths 1.19-2.09 |
| Mass preservation, `integrated() == 1` unchanged | verified: `integrated()` sums `bin_probabilities`, which the reading does not touch, and the closed form integrates to `p_b` |
| "Exact for exponential pieces" (2.4) and W3b on unequal widths | **false** (finding 2) |
| "Core bins untouched", `K <= B <= 2K`, "every bin holds at least TAIL_ROWS" | **false when n/K < 20** (finding 3) |
| Rate `n^(-1/2+o(1))` on law G; `O(n^(-1/4))` general statement | **not derived as stated** (finding 7) |
| Calibration pass probability 0.991 per cell, 0.963 for the family of four, at R = 3,200 | arithmetic slip: 0.9975 and 0.990 (finding 8) |
| OQ3: "a floor of 10 (with dyadic quantile tails) read 0.073" | **misattributed**: 0.073 is the continuous interpolant `TI_loglin_refined`, not minmod (finding 6) |

## Findings

### 1. Blocker: one extreme dose undoes the fix

**Evidence.** I took law G and moved row 0's dose 25 units (about 17 SD) above its centre, then
measured the exact-mass error on every other row. The command was
`python /tmp/claude-0/fix9-review/outlier.py`; the gap is `||r_n - r0|| / SD(D0)`:

| n | chosen, clean | chosen, one extreme dose | shipped, clean |
| --- | --- | --- | --- |
| 2,000 (3 draws) | 0.069, 0.112, 0.117 | 0.533, 0.437, 0.500 | 0.452, 0.473, 0.459 |
| 20,000 (3 draws) | 0.018, 0.035, 0.042 | 0.261, 0.249, 0.263 | 0.424, 0.552, 0.553 |

At n = 2,000 a single row out of 2,000 brings the chosen design back to the shipped error. Two
parts of the design cause it.

- The width cap `h = (e_K - e_0)/K` is set by the sample range. With the extreme dose, the
  number of bins above the 99th percentile falls from 5 to 2 (`gridcheck.py`: "bins above q99: 5"
  clean, "2" with the dose).
- The count floor stretches the last bin from the 20th-largest regular dose to the extreme dose.
  `outlier2.py` builds the grid with the clean `h` and still finds top widths of 0.22, 0.45 and
  19.99, with a gap of 0.229 and 0.237. In that bin, minmod takes the shallower secant, the one
  toward the far centre. That spreads the bin's mass over 20 units, so the density at the 19
  ordinary doses inside it is read far too low.

The study laws (G and T) never produce such a dose, so no witness and no study cell can see it.
The plan's general statement (2.4, "if `log g` is `C²` ...") quietly assumes bounded outer widths.

**Remediation.**

1. Slope the outermost bins from the inner secant: `s_0 = t_1` and `s_{B-1} = t_{B-3}`, a linear
   log tail in the Kooperberg–Stone sense. Measured with `outlier3.py`, this gives 0.139, 0.150
   at n = 2,000 and 0.044, 0.040 at n = 20,000 with the extreme dose. On clean draws it gives
   0.064, 0.112, 0.013, 0.031, which is no worse.
2. Take `h` from a robust span, for example `(q(1 - 1/K) - q(1/K)) / (K - 2)`, so that one
   extreme dose cannot coarsen the whole grid.
3. Add a contaminated law to W1 and W2 and to the study: law G with a few doses placed far out
   at fixed positions, plus a heavy-tailed location law such as t5. Gate the contaminated law
   with the same bounds, report the t5 law, and declare both readings before the run.
4. State the condition on the outer bins in 2.4 and in the docs.

### 2. Major: the reading is not exact for exponential pieces on unequal widths, and W3b would fail

**Evidence.** `l_b = log(p_b / w_b)` is the log of the bin's *average* density. For
`g ∝ exp(s a)` it equals `log g(m_b) + φ(s w_b)`, with `φ(x) = log(sinh(x/2)/(x/2))`. On unequal
widths the secants therefore differ from `s`. I tested an exponential with slope -1.3 on the edges
`[0, .3, .5, 1.2, 1.4, 2.5, 2.7, 4]` with the plan's `mm.py`. The maximum relative error in the
interior bins was 2.9e-2. On equal widths it was 5.6e-16. The refined grid always has unequal
widths: split pieces are between h/2 and h wide, and core bins and count-limited bins differ.
So both the property in 2.4 and W3b ("unequal widths ... relative 1e-10") fail as specified. The
"local accuracy `O(w² (log g)'')`" claim also misses a term of order `s² Δw`, which is large in the
Gaussian tail, where `|s|` grows like `sqrt(2 log n)/σ`.

**Remediation.** Make the secants consistent with the bin averages. Iterate
`c_b = l_b - φ(s_b w_b)`, take secants of `c_b`, and apply minmod again. In `corr.py`, four
iterations bring the exponential error to 3.5e-5, and the iteration converges further. The
law-G median gap falls from 0.0966, 0.0490, 0.0199 to 0.0875, 0.0444, 0.0162 at n = 2,000, 8,000
and 32,000. Alternatively, restrict the claim and W3b to equal widths. In either case, give W3b
a mutation that the uncorrected secant fails.

### 3. Major: the grid specification contradicts itself when n/K < TAIL_ROWS

**Evidence.** The count floor walks from each end to the median, so it also merges core bins
that hold fewer than 20 rows. With the plan's reference implementation (`gridcheck.py`):

- Law G, n = 2,000, `K = 320` (`oracle_bins`): B = 86, minimum count 6, and 5 bins under 20 rows.
- n = 20,000, `K = 1,486`: B = 764, minimum count 13.
- n = 200, `K = 20`: B = 12, with 4 bins under 20 rows.

This contradicts three statements in 2.4: "core bins ... untouched", `K <= B <= 2K`, and "every
bin holds at least `TAIL_ROWS` rows". The `mid` re-add in `grids.py` keeps edges that the floor
dropped. Every `oracle_bins` study hits this case: `policy-point-mtp` (`edges_of`, 406-409),
`longitudinal-mtp`, `mtp-tuning` (`oracle_density`, 187-191), `mtp-boundaries`, X70
(`canonical_hazard_mtp.py`, `GaussianDoseHazard` on `bin_edges(..., oracle_bins)`), and Fix-5's
law B at n = 4,000. So does any user with `n < 20 K` or an explicit `density_bins > n/20`. OQ4's
"refined grid at that core count" is then a different grid, about n/20 bins. The rationale in
`oracle_density_bins.py:1-15` (K grows as `n^(2/3)` so that the DR cells' ratio error is
`o(n^(-1/2))`) no longer describes it. With exact masses the merged grid still reads well
(`oraclek.py`: 0.067 and 0.090 at n = 2,000; 0.018 and 0.036 at 20,000). The defect is in the
specification and in the claims, not yet in the accuracy.

**Remediation.**

- Specify the behaviour. Either the floor applies only to split pieces outside the equal-mass
  core, so core bins keep `n/K` rows, or it applies everywhere and `density_bins` documents that
  it is an upper bound on the core.
- State the true bounds on `B`.
- Add W4 cases at `K = oracle_bins(n)` and at n = 200.
- Restate `oracle_density_bins.py` and the `density_bins` docstrings.
- Have the memory preflight advice compute the refined grid for each candidate `K` (finding 11).

### 4. Major: the learned-hazard evidence is incomplete and partly adverse, and the width and floor rest on single draws

**Evidence.** These come from the plan's own probes, grouped by configuration:

- **Pooled logistic** (common W slope, the plain `LogisticRegression` a user would pass), law T,
  n = 20,000. Shipped: 0.178, 0.171 (`repro1.jsonl`). Chosen design: 0.416, 0.262
  (`repro6.jsonl`, `mmin` 20). The refined variants give 0.603, 0.205 (`repro3`) and 0.481, 0.248
  (`repro4`, floor 40). The plan reports only the shipped 0.17.
- **Per-bin-slope logistic**, T, n = 20,000. Chosen 0.160, double width 0.097, reading only 0.091
  (`repro9`). In `repro8`, the refined grid with the histogram reading gives 0.161. So the grid
  causes the loss, not the reading.
- **Boosting** at n = 2,000. G: chosen 0.381, 0.407 against shipped 0.564, 0.849 (or 0.379, 0.445
  for the reading alone). T: chosen 0.535, 0.524. None of this is in the plan.
- **"Neutral for boosting on T"** and **"double width"** rest on one draw each: 0.086 against
  0.096, and 0.1035 against 0.1083.

So on the bounded law, the width split hurts every parametric hazard learner probed. The cause
is more bins holding about 20 to 40 rows, each with free coefficients. A width factor of 2 is
nearly as good on G (exact 0.0217 against 0.0192 at 128,000; boosting 0.108 against 0.104) and
avoids most of that loss. Reporting rather than gating the misspecified-learner cells is
justified, because learner consistency is out of scope (1.4). The plan's word "neutral" is not.

**Remediation.**

- Before fixing the width factor and `TAIL_ROWS`, run a multi-draw comparison: at least 5 draws
  at n = 2,000 and 3 at 20,000. Cover the oracle, boosting, the default `SuperLearner`, the
  pooled logistic and the per-bin-slope logistic. Compare width 1 against 2, floor 20 against 40,
  and the tail rule of finding 1.
- Choose on the oracle and flexible-learner rows. Put the pooled logistic and the per-bin-slope
  logistic in 5.1 as reported cells with a declared reading.
- Tell the docs reader that on a bounded dose the tail refinement can raise the error of a
  parametric hazard learner.

### 5. Major: the OQ1 recommendation omits the plan's own stacked-classifier probe

**Evidence.** `repro5.jsonl` is the default-library route on law G at n = 2,000. With
`ratio="classifier"` and no learner given (the default `SuperLearner`), the gaps are 0.054, 0.038
and 0.040. With `ratio="density"` the shipped gap is 0.353, and boosting under the fix gives
0.381 and 0.407 (`repro9`). OQ1 argues from a correctly specified logistic classifier and from a
misspecified logistic on T. It says a stacked classifier "is not available with a declared
mechanism", but measures none on T, and it does not cite `repro5`.

**Remediation.** Measure the default stacked classifier against the default stacked density
(with the fix) on G and T at n = 2,000 and 20,000, with several draws. If the classifier route
wins on merits, put the default to Eric as a decision, because it changes the public API. The
density route must be correct whatever the default is, so this does not block PR 1.

### 6. Major: the design comparison leaves out a standard alternative the probes measured, and OQ3 misreads it

**Evidence.** The probes include `TI_loglin_refined`, a continuous piecewise log-linear
interpolant through the bin centres with globally renormalised tails: a log-scale frequency
polygon in the spirit of Kooperberg–Stone. At floor 10 it reads 0.0732, 0.0378, 0.0213, 0.0222.
At floor 5 it reads 0.0624, 0.0324, 0.0178, 0.0163. The chosen design reads 0.084, 0.0475,
0.0207, 0.0192 (all from `reprh_shift0.jsonl`). The 1.1 table omits it. OQ3 attributes its 0.073
to "dyadic quantile tails" read with minmod; the minmod dyadic row at floor 20 is
`MM_refined20` = 0.1056.

**Remediation.** Add the interpolant to the 1.1 table and correct OQ3. Argue the choice on the
merits. Mass preservation keeps the bin masses the hazard fitted, so the targeted fit's
likelihood stays coherent; the interpolant changes those masses. Argue too why the limiter is
needed in log space, where no positivity problem arises. The plan's real reason is the floor
bins, where an unlimited central secant explodes. Say so.

### 7. Major: the rate claims are not derived as stated

**Evidence.**

1. The `n^(-1/2+o(1))` claim on law G drops the unequal-width secant term (finding 2). Its
   "measured" support is weak. From 32,000 to 128,000 the gap goes 0.0207 → 0.0192, a ratio of
   0.93. The plan's own formula predicts no more than about 0.7 there, because
   `exp(δ Δz_n/σ) = 1.21` and the count-limited rows grow from 110 to 143 (`outer.py`). Over
   2,000 to 128,000 the fall is a factor of 4.4, consistent with `n^(-1/3)`.
2. The general `O(n^(-1/4))` statement assumes an `O(1)` relative error in the count-limited
   bins. That needs bounded outer-bin widths, which fails in finding 1.
3. The learner part ("variance `O(B/n)`") assumes a saturated per-bin estimator. Pooled learners
   are not covered, and no condition on the hazard learner is stated.

If the true rate is `n^(-1/3)`, the expected `ic_gap` fall over a decade is 0.46 against the 0.5
rule, which leaves little margin.

**Remediation.**

- The docs claim only what is derived: the representation result with its conditions (bounded
  `(log g)''` and bounded outer widths) and the measured gaps.
- State the learner condition as an assumption: an L2 rate for the bin probabilities, weighted by
  `r0²`.
- Drop "measured confirms `n^(-1/2)`".
- Have the `ic_gap` pilot's design test compute the pass probability from the pilot under the
  corrected design (findings 1 and 2) before the declaration.

### 8. Minor: calibration pass-probability arithmetic

`python -c` with `2Φ(0.07√(2R) - 2.576) - 1` gives 0.8336, 0.977 and 0.9975 at R = 1,600, 2,400
and 3,200. The family of four at R = 3,200 is 0.990. The plan says 0.991 and 0.963. The slip is
on the safe side. Have the design test compute it, as the plan already says.

### 9. Minor: the empty-neighbour statement and the W3d mutation

2.4 says "a bin next to an empty bin also gets slope 0". That holds only when both neighbours are
lower. With one empty neighbour in a monotone run, minmod returns the other secant. W3d's
mutation, "dropping the zero-neighbour rule", names a rule that the algorithm (`mm.py`) does not
have. Reword the property. Give W3d a concrete mutation, for example a slope taken from the
nonempty neighbour alone.

### 10. Minor: the both-wrong control's bias is the one-step remainder, and two probe outputs are not committed

`bothwrong.py` computes `E[(r_w - r0)(Q0 - Q_ols)]`. The TMLE's limit uses `Q* = Q_ols + ε* r_w`,
so its bias is `E[(r_w - r0)(Q0 - Q*)]`. Compute the TMLE limit in the design test. Commit the
outputs of `witness.py` (cited for W2) and `bothwrong.py` (cited for the 2.0 and 1.8 SE biases);
neither is in `probes/`.

### 11. Minor: preflight advice, memory formula and cached slopes

`_refuse_unaffordable` advises `density_bins=k` from `hazard_design_bytes(n, k)`, an equal-mass
formula, but `k` is now a core count whose refined `B` is larger. Compute the refined grid for
each candidate. The planned `functools.cached_property` stores the `(n, B)` slopes in the
instance dict, so cloudpickle saves them with every result (`serialize.py:81`), doubling the
density's size. Recompute them on demand, or drop the cache from the pickled state; neither is
compatibility code.

### 12. Minor: study details

- The pre-fix `ic_gap` control on law T passes the halving rule. Its fall is about 0.4
  (`repro1`: 0.078-0.092, then 0.032-0.039). It fails only the absolute bounds 0.06 and 0.015.
  Declare per law which clause each control must fail.
- The regeneration budgets come from pre-fix runs, but learned-hazard fits cost about 1.75 times
  as much (541 s against 310 s, `repro9` `sec`). Re-measure per study before queueing.
- Check that the DR family at n = 8,000 and the gap family at 20,000 sit within the harness
  rule "a study record holds one n" (X70 does this with property-only sizes).

### 13. Minor: the docs and test inventory is incomplete

Under the plan's own reading-only patch, 16 more tests fail in files that the "38 in six" count
leaves out (`more.log`):

- `test_influence_gateaux_shift_cde.py`: 9;
- `test_remainder_shift_cde.py`: 5;
- `test_rm18_comparator_density_diagnostic.py::test_one_refit_reproduces_its_committed_rows`: the
  diagnostic's committed rows must be regenerated;
- `test_vector_density_mutations.py` b1: a probe artefact, because `_lookup` was not patched.
  W3e covers it.

The probe never patched `_lookup`, `mass_between` or the grid callers that import `bin_edges` by
name, so the list is a lower bound. Pages and files the plan does not list:

- `docs/technical-reference/dose-response.md:135-140`, which says "`1/ĝ` is constant there";
- `docs/examples/dose-response.ipynb:364` ("cut into 12 bins");
- `docs/references.md:707`;
- `tests/diagnostics/rm18_comparator_density/run.py:69-96` and its README, a stub with
  `crossing_fraction`.

### 14. Minor: the crossing warning goes without a replacement

With a noisy learned hazard, the secants change sign at spurious extrema, and minmod sets the
slope to 0 there. A sub-bin shift then reads `r = 1` again in those bins, which is the original
failure. Either justify dropping the diagnostic, or replace it with one that reports the share of
moved rows whose dose and moved dose share a zero-slope bin.

### 15. Minor: Fix-5 and X70 coordination

- Fix-5 is in implementation stages 1 to 4 (TRACKER row 49). Tell its thread now. Its law-B
  decisions rest on binned readings: probes 5 and 6 read SE ratios of 1.04 to 1.105, and the
  twin sizes depend on them. Those move, and law B's `oracle_bins` grid hits finding 3.
- X70's "should flip" is a prediction, not a measurement: a hazard MTP with `GaussianDoseHazard`
  on a merged `oracle_bins` grid, one draw at 20,000. Write it as a prediction, citing the
  exact-mass reading at oracle K (finding 3).

### 16. Minor: sources

The derivations in section 2 stand without the unread papers. The EIF and remainder follow from
the change of variables. The reading's properties are checkable directly (subject to finding 2).
Identification is unchanged. If Díaz et al. (2023) wrote the capped-policy remainder differently,
nothing changes, because the change of variables needs only `g^d ≪ g`. No claim depends on van
Leer (1979) or Kooperberg & Stone (1991). Do not cite either in the docs until they are read.

### 17. Nit: TAIL_ROWS rationale

The boosting `min_samples_leaf = 20` counts long-table records, not rows in a bin. It is a loose
analogy, not a derivation.

### 18. Nit: Super Learner wording

The module docstring (lines 27-29) says that Super Learner selection "is genuinely selecting a
density". It now selects bin masses, and the reconstruction reads a density from them. Reword.

## Answers to the open questions

1. **Default `ratio`.** Not settled. See finding 5: measure the stacked classifier against the
   stacked density, then put the default to Eric.
2. **Fixed-dose readers share the reconstruction.** Yes, with the quadrature check of 3.4.
3. **`TAIL_ROWS`.** Decide with the multi-draw comparison of finding 4. The OQ3 evidence is
   misattributed (finding 6), and the pooled-logistic rows argue for fewer splits, not more.
4. **`oracle_bins` edges.** Keep them, but specify finding 3 first. As written they produce a
   merged grid of about n/20 bins.
5. **Order with Fix-5.** Agree: Fix-9 PR 1 before Fix-5's declaration, with a message to Fix-5
   now (finding 15).
6. **Core count.** Agree to keep it.
7. **Crossing warning.** Remove it only with a replacement or a stated reason (finding 14).

## Checks with no finding

- **Theory.** Estimand, identification, EIF, product remainder, interval status unchanged. The
  linear-remainder test passes.
- **Scope.** A nuisance-estimator change needs rate conditions, not a "standard step". No
  composition is newly refused or silently approximated. Rule B correctly stays on the core `K`.
- **Readers.** `MixedDensity.density_at`, the branch ratios (Scale, Piecewise, ModifiedPolicy,
  caps through `lowered_ratio` and `density_at`), `PolicySupport`, targeting, dose response,
  validation log loss, the longitudinal nodes and the vector paths. Every one reaches the
  reconstruction through `density_at`, `_lookup` or `mass_between`, as 3.1-3.3 plan. No reader is
  left on the constant-in-bin reading.
- **Grid dependence.** The grid is a function of the marginal dose only. The cross-fitting
  argument holds, because `Y - Q0` has conditional mean zero given all `(A, W)`.
- **Exact-law fixtures.** Support bins flanked by empty bins are local maxima, so minmod returns
  slope 0 exactly and the reading equals `p_b / w_b`. Uniform widths keep
  `check_exactness`'s condition, and the tolerances stay meaningful. The nonzero-slope branch is
  covered by W1, W3, W5 and W6, not by these fixtures.
- **Regeneration list.** It matches my grep of `tests/studies`.
  `refuter_calibration_band` uses `ratio="classifier"` only. `ovb_limit_coverage` declares every
  dose an atom, so it fits no continuous density. Nothing moved is missing apart from the
  diagnostic of finding 13. The 442 CPU-h sum is right (441.5).
