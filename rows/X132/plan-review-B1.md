# X132 Part B plan review B1 (plan-B.md rev B1)

Reviewed 2026-12-04 against cleverly-tmle `db62f9e780` (main), Part A plan rev 13.3 and
`scope.md`. Probes are in `rows/X132/review-B1/` (`witness_cumulative.py`, `probe_heavy.py`),
run with the repo venv.

## Verdict: amend then implement

The theory is mostly sound. I checked these and they hold:

- 2.1's per-node null and its exact redraw on follower rows.
- 2.2's tilt algebra. `E[Y | s~] = s~` holds iff `E[A | g_hat] = g_hat`, because `s~` is a
  bijection of `g_hat` when `delta != 1`. `Var = (delta-1)^2 g(1-g)/s~^2 = E_law[rho^2] - 1`
  checks out by expansion.
- 2.3's martingale-difference argument, the vanishing within-unit cross terms, the null-form
  `V`, and the honest "not exact" label on the redraw.
- 2.7's conditional redraw for the per-stratum confounding and censoring rows.

4.6(a)'s witness exists (probe below), and the prototype reproduces its table exactly
(0.0495/0.0490, 0.0130/0.0130).

Five problems need amending before code:

1. `SurvivalCTMLE`'s stored scores are the wrong object.
2. The over-time bands will mostly run on a fallback reference that the plan neither derives
   nor tests.
3. Several mutation controls cannot fail at the truth.
4. The pilot measures the cumulative reference at the wrong tail.
5. The plan changes the shipped longitudinal and blip slope rules without the study
   regeneration that Part A needed for the same change.

## Major findings

### M1. `SurvivalCTMLE`: the stored score depends on the row's own label, and both factors are selected (1.2 R-B4, 2.1)

**What is wrong.** R-B4 says the treatment mechanism is selected. It says the censoring members
are "tested normally when they are not part of the selection", and it leaves that question to the
implementer. The code already answers it:

- The selector picks the pair `(g_1, g_2)`, treatment and censoring hazard (`collaborative.py:12-16`:
  "What the collaborative step selects is the pair (g1, g2) ... one term of {A} ∪ W to g2").
- The pair is selected per horizon and per arm.

The stored arrays are also unusable as 2.1 reads them. `assemble_mechanism` (`collaborative.py:2459-2475`)
builds `treatment_observed[0]` row by row from "the selection of the level the row received"
(`matrix[received] = by_level[level].treatment[received]`). It builds `censoring_observed` the
same way. So the arm-`a` column `s = treatment_observed[0][:, a]` comes from candidate `a` on rows
with `A = a` and from another candidate on rows with `A != a`. The score is a function of the
label it is tested against, so `D/s - 1` has no null. Even a numbers-only reading of it means
nothing. The arrays are also the selection at the diagnostic (last) horizon only.

**Fix.**

- Read each arm's score from `treatment[0][label]` and `censoring[k][label]`. Those hold that
  arm's selected candidate on every row.
- Name the member by arm and diagnostic horizon.
- Make the treatment, censoring and cumulative members all numbers-only, out of the family.
- Add a unit test: on a fit whose two arms select different candidates, show that the member
  never reads `treatment_observed`.
- Delete "the implementer checks".

### M2. Over-time bands: the reference most calls get is the normal fallback, and the plan does not derive it (2.7, 5.3)

**What is wrong.** 2.7 adopts Part A's `B = max(2000, 800 m)`, Part A's work cap, and the normal
fallback "above the cap and on clustered fits". Three problems follow.

1. **The family is large, so the fallback is the common path.**
   - A row exists per stratum of earlier treatments × covariate (`_cells`,
     `balance_time.py:607-667`). Strata double per node, and `covariates_through(t)` grows. Take
     3 nodes, 5 baseline covariates and 2 time-varying covariates per node: about 70 confounding
     rows and about 140 censoring rows, so `m ≈ 200`.
   - Part A's rule (`default_draws`, `_balance_bands.py:307-330`) wants `B = 160,000`, and
     `6 B n m = 3.8·10^11` at `n = 2000` exceeds `_WORK_CAP = 6·10^10`.
   - The cap allows `B = 25,000`, which is below `200 m = 40,000`. So the call returns
     `normal_large`.
   - Part A found that this normal reference stays skewed at the Bonferroni tail
     (plan.md:562, 608). In practice the "exact" redraw of 2.7 would rarely run.
2. **The normal fallback has no derivation over time.**
   - Part A's `null_form` linearizes an SMD whose weight is `1/clip(score_A)`.
   - Over time, the weight of arm `a` is `1/bound(prefix_{<t} · g_t(a))` (`balance_time.py:898`).
   - A censoring row's weight is `1/(bound(prefix) · floor(own))`, where `own` is `c` or `1 - c`
     (`:980-984`).
   - Neither form fits Part A's `BalanceLayout(score, limits)` without a per-row, per-arm weight
     table. The plan says only "Part A's".
3. **Draws can empty a group.**
   - A deep stratum can have a handful of rows, and a redraw can leave a group with fewer than
     two rows. `_cells` then sets `spread = nan` or drops the comparison (`:614-623`, `:640`).
   - The plan does not say how a drawn statistic that is undefined counts in the tail. Each
     choice changes the p-value's validity, so 2.7's "exact for a fixed score" claim needs a
     stated rule. One option: condition on both groups being non-empty, and print it. Another:
     leave out of the family any row whose stratum has fewer than k rows in either arm,
     decided before the draws.

**Fix.**

- Define the work count per exposure. A draw at node `t` touches only that exposure's rows and
  covariates, so the work is `Σ_exposures 6 B n_t m_t`, not `6 B n m`.
- Write down the over-time null form, with the per-arm weight table and the censoring own factor.
- State the empty-group rule.
- Have P0-B record the family size and the share of calls that fall back on LB0 and LB1 at
  `n` ∈ {1000, 2000, 4000}.
- Add a 5.3 band cell on the `normal_large` path (Part A's B2N analogue) if the fallback is common.

### M3. Several tests and controls cannot show their target failure (section 4)

The project rule is a nonzero witness or a mutation control that fails when the component is
wrong. `witness_cumulative.py` enumerates a two-node law with `g1 = (0.3, 0.7)` and
`g2 = (0.2, 0.8)` by `L`. The node-2 score is the follower mean 0.62:

| quantity | exact value(s) |
| --- | --- |
| per-node member, node 2 | 0 |
| cumulative member, groups of Ω (weight `M_{k-1}`) | {0, +0.1452, 0, −0.3387} |
| mutation, unit weights (same law) | {0, +0.1016, 0, −0.1016} |
| at the truth: Ω groups, unit weights, node-score groups | all 0 |
| at the truth: groups of the post-label `M_k` | {−1.0, 0.15, 0.10, 0.35, 0.40} |

So 4.6(a)'s witness exists: every node is calibrated on its own followers, and the cumulative
moment is nonzero. But the controls have these problems:

- **4.6(d).** Unit weights, node-score groups and the bounded prefix are each "changing the
  statistic on a fixed fit". Any perturbation changes a statistic. At the truth all three keep
  mean 0, so on a correct law none of them fails.
  - Fix: assert each variant's exact enumerated moment on the 4.6(a) law, for example
    +0.1452 against +0.1016 for unit weights.
  - Add the one mutation that is nonzero *at the truth*: stratifying on the post-label `M_k`
    (or on `Ω` computed after the label). This is the component 2.3's whole argument rests on
    ("groups never read a label at or after the pair's own step"), and the plan has no control
    for it.
- **4.4 and 4.5.**
  - "Dropping `q_a`" and "`D/g` in place of the tilt ratio" both have mean 0 under a correct
    `g_hat`.
  - In 4.5, only the variance assertion separates `D/g` from the tilt ratio:
    `(1-g)/g` against `(δ-1)^2 g(1-g)/s~^2`.
  - Fix: state the enumerated law as miscalibrated, with `q_a` varying within groups of
    `g_hat`, and assert the exact means of both forms.
- **4.10.** "Drawing `A_t` for rows outside the exposure's risk set changes the band" cannot fail.
  `_cells` reads only `exposure.rows & group >= 0` (`balance_time.py:607`), so drawn values off
  the risk set never enter. Any change comes only from RNG-stream consumption. Replace it with
  mutations that move the band systematically:
  - holding the observed own factor (the weight is not recomputed inside the bound in each draw);
  - redrawing an earlier node (strata or prefix not held);
  - holding the observed spread.

  For "reproduces the band of a hand-computed two-node case", enumerate the conditional law
  exactly at small `n` (`2^{rows}` assignments) rather than comparing two Monte Carlo runs.
- **4.6(b).** "A mutation that includes [cross terms] in `V` changes it" is again only a change.
  Assert the exact `E[Δ_k Δ_l]` (0) beside the exact value under the post-label mutation (nonzero).

### M4. The pilot and study for the cumulative reference and the controls (2.3, 5.1-5.3)

1. **The tail is the wrong level.**
   - 2.3 and 5.2(a) measure "Part A's 0.0125-class tail". 0.0125 is 0.05/4, Part A's point
     family.
   - The longitudinal family is `m_slope + m_IW`, typically 15 to 30. Two regimens over three
     nodes already give about 11 inverse-weight members before the slopes. So the finding tail is
     about 0.002 to 0.003.
   - `probe_heavy.py` (the prototype's law and code, `b = 2.5`, median 99th percentile of the
     cumulative weight 22, 4,000 data sets, 799 draws) gives:

     | α | chi-square | redraw | MC se |
     | --- | --- | --- | --- |
     | 0.05 | 0.0447 | 0.0428 | 0.0034 |
     | 0.0125 | 0.0130 | 0.0095 | 0.0018 |
     | 0.0025 | **0.0055** | 0.0010 | 0.0008 |

   - At the family tail the chi-square already rejects 2.2 times the nominal rate, on a lighter
     law than LB3. The plan's table (mild law, α ≥ 0.0125) cannot show that.
   - Fix:
     - Measure at `α/m` for the family size the declared laws actually produce.
     - Define "the declared tolerance". Part A's form is a 99% upper bound at a stated multiple
       of the nominal rate.
     - Make the rule two-sided: reject a reference that is conservative enough to cost
       detection as well as one that is liberal.
     - Size the redraw at `B ≥ 800 m`, and budget for it: 10,000 data sets × 16,000 draws ×
       about 4,000 pairs.
2. **The controls cannot fail.**
   - "Unit weights in the cumulative member" has mean 0 on LB0. On LB1 it also detects
     (above), so no outcome of it is a failure.
   - "The tilt as `D/g`" on a correct LB2 has mean 0. Whether it rejects depends only on which
     `V` it is paired with.
   - Fix: give each control its expected verdict and the reason it differs on the law used.
     - Keep the swapped arm `1/(1-s)`, which is nonzero at the truth.
     - Add the post-label stratifier (M3).
     - Run unit weights on the 4.6(a)-type law, where its expected moment differs.
3. **Nothing isolates what the cumulative member adds.**
   - LB1 omits `L_2 A_1` at node 2. On the always regimen's followers that is a node-2
     miscalibration, which the per-node member reads too, and so does X130's history test.
   - Add a law of the 4.6(a) kind: every node calibrated on its followers, so per-node members
     at nominal size, but the cumulative weight miscalibrated. Then a detection cell for the
     cumulative member alone. Without it, 2.3's "what it adds" is untested.
   - 5.2(d)'s pooled-versus-per-node rule is decided on LB1 alone, a single-node defect that
     favours per-node members by construction. Decide it on LB1 and the new law, and include
     the pooled form's size.

### M5. The plan changes the shipped longitudinal and blip slope rules without the study regeneration (1.1.4, 3, 7)

**What is wrong.** Section 3 routes `_calibration_check`'s longitudinal and blip branches through
the members, so `learners()` on those fits uses `m_slope + m_IW`. So does `nuisance_models()`,
through `NuisanceDiagnostics._family_size`, `nuisance.py:849-860`. 1.1.4 says only "critical
values ... change, and the release notes say so".

The X130 Part C longitudinal study computes its rule's critical value from the slopes alone. Its
harness, `_slope_reading` in `tests/studies/_learner_assessment_longitudinal_cells.py:96-114`, has
`critical = _critical_value(len(slopes))`. After Part B, those registered cells validate a rule
the library no longer applies. Part A hit exactly this on point fits and needed a regeneration
run (`brief-slope-regen.md`: "the slope rule's critical value moves from 2.2414 to 2.4977"; 7
`__rule` cells moved).

**Fix.**

- List the registered cells whose rule moves:
  - X130 Part C's longitudinal `__rule` and family cells;
  - X130 Part D's blip cells, since `blip_calibration_reports` gains members.
- Plan their regeneration as Part A did: a brief, `--reuse-subject` where the subject is
  unchanged, and the design test's pass probabilities at the new critical values.
- Or show why no cell moves.

Also state in 1.1 that these become runtime changes:

- `covariate_balance` on a longitudinal fit now runs redraws by default;
- `nuisance_models()` on a longitudinal fit now runs redraws by default.

5.2(e) should time both.

## Minor findings

- **m1, `SurvivalDRTMLE` (1.2, 2.8).** The drift correction fluctuates `g_A` and `g_R`
  (`drift.py:10-16`). `result.mechanism` is the initial fit (`drift.py:1992`). Part A prints "On
  DRTMLE the reading is of the initial out-of-fold mechanism, which the Q guard fluctuates"
  (plan.md:786). Add the same line for `SurvivalDRTMLE`'s treatment and censoring members.
- **m2, R-B6 and R-B7 accuracy and completeness.**
  - `sequential.py:1547` is the held-node branch (1542-1547). The mixed node on the *density*
    route stores `parts.cell_probabilities` (`:1607`): a categorical cell factor in the bounded
    denominator. X130's history test reads it (`_mixed_factor`, `_learner_longitudinal.py:822`).
    Test it as a categorical member, or give a reason for omitting it.
  - R-B7 defines held nodes as "`known_*` with no fitted model". They are `is_held_node`
    (`treatment_held and t > 1`, `data.py:2241-2254`), identity factors. That wording contradicts
    R-B5, which tests `known_*` nodes.
  - These are not addressed at all:
    - categorical MTP nodes, whose numerator `g^d_hat` is read from the fitted multinomial
      (`regimen.py:1138-1145`), so 2.2's "q carries no information" condition fails by
      construction;
    - `no_censoring_nodes`, `no_competing_nodes` and constant-target nodes;
    - `no_censoring_folds`: held-out rows scored exactly 1 by a fold with no censored unit. A
      censored row there gives `rho - 1 = -1` with null variance 0.
- **m3, R-B8 is resolvable now.**
  - The joint learner's heads arrive as `supplied` out-of-fold factors at binary nodes
    (`sequential.py` `supplied` branch and its docstring), so the members run.
  - A direct `RieszLTMLE` stores a mechanism of NaNs (`_unavailable_mechanism`,
    `riesz/longitudinal.py:897-901`). Part A's detection reads `result.nuisance.riesz`
    (`_weight_refusals.py:139-149`), which is a point-fit attribute. Name the longitudinal test
    for the direct route.
  - The analytic route fits the shipped mechanism. Say that its members run.
- **m4, blip.**
  - `scope.md` and Part A's refusal table (plan.md:106; `_weight_refusals.py:113`) put blip in
    Part C. Say that it moves, and update plan-C.
  - The projection divides by the pre-node retention `1/pi_bar_{t-1}`, the factor
    `BLIP_RETENTION_OMISSION` names (`_learner_families.py:1484-1488`). That is an inverse weight
    the estimator uses: test it (censoring members on the full panel) or omit it with text.
  - Node fits carry observation weights `w_t·kappa` (`blip.py:1112-1119`), so Part A's
    weighted-member condition applies and must be printed.
- **m5, the stratifier's measurability (2.3).** "Groups never read a label at or after the
  pair's own step" is false in finite samples.
  - The equal-count edges are quantiles over all pairs.
  - The set of pairs at step `k+1` depends on step-`k` labels (only followers reach it).
  - So a pair's group depends on its own label through the edges, an O(1/n) effect. Part A's
    groups are label-free; this one is not.
  - Fix: state it as asymptotically negligible and held fixed by both references. Also define
    "less likely label probability" for K-level policy and tilt steps.
- **m6, open question 2 belongs to Eric, not to plan review.** The scope's shared-null note
  makes Part B reuse X130 Part C's history family, and the note is "pending Eric's confirmation
  of X130 plan-C Q1" (`scope.md`). Plan-C still lists Q1 as open
  (`guide/learner-assessment/plan-C.md:1353`). The recommendation (separate families) is sound
  on the merits: Bonferroni per call controls each call's family. Plan-B 2.6 also says this is
  Part A's arrangement for point fits, but Part A's plan never discusses the history test.
  Relay it to Eric as a departure from the scope note.
- **m7, SDR and IPSI score identity.**
  - A held-out row's transform reads `fold_mechanisms[k].mechanism` (`ipsi.py:575-578`;
    `sdr.py:48-51`).
  - The member reads `result.mechanism`.
  - Pin by a unit test that the two agree on held-out rows. Otherwise the member tests a score
    the estimator did not divide by.
- **m8, test 4.6(c)'s target.** `cumulative_unbounded` is the cumulative *probability*, not
  `M`. It omits the policy numerator. On hazard fits it holds `g(A)G_k(A)` at the observed level
  (`sequential.py:966-967`). On trimmed fits it is the implied cumulative (`:487-494`). Pin
  `M = numerator / cumulative_unbounded` on followers for untrimmed, non-tilt, non-hazard fits,
  and state the other cases. `weights.py:53-79` is `NodeWeights`, not `RegimenFit`.
- **m9, seed streams.**
  - State that the point stream stays `SeedSequence([seed, BALANCE_TAG])`. Otherwise Part A's
    registered band replays move.
  - Key the exposure stream by a name hash (`crc32(exposure)`, as `iw_stream`), not
    `exposure_index`. An index is still order-dependent when an exposure is dropped or added.
- **m10, the study has no law for some shipped members.** No law miscalibrates censoring. No law
  eliminates a competing cause. No law has a stochastic policy node. Each has its own row set and
  ratio code path. Add at least size cells on oracle scores for an eliminating law and a policy
  law.
- **m11, pilot rule (a).** "Stop if ... both exceed the declared tolerance at LB3" names no
  tolerance and checks only LB3. Apply it at LB0 and LB3 and at the family's `α/m` (M4).
- **m12, aggregated over-time rows.** `BalanceOverTime.average()` (`balance_time.py:540-580`)
  averages per-stratum rows by stabilized person-time. Say that those summaries carry no band,
  and that the family counts per-stratum rows only. The stabilizing numerator of node `t` depends
  on the `A_t` labels (`_frequency`, `:700-711`). It is constant within a `(stratum, group)` cell,
  so it cancels in the per-stratum Hajek means but not in the averages.

## Nits

- R-B4 "the treatment mechanism at node 0": node 1.
- R-B11: omit when all of a node's tilt factors are equal, not only at `delta = 1`. A K-level
  tilt is declared as a vector (`regimen.py:816-838`).
- 2.3: with absorbing events, "the sum ... is `Σ_i (M_iK - 1)`" is a stopped sum
  (`M` at the unit's last step).
- `prototype-B/cum.py`'s docstring says the groups are merged to an expected-count floor of 10,
  but `groups()` applies none. That is harmless at `n = 2000`, but the docstring should match the
  code.
- 2.1 deduplication: give a deduplicated member a canonical name independent of regimen order,
  since the redraw stream is keyed by name.

## Probe files

- `review-B1/witness_cumulative.py`: exact moments of the cumulative member and its mutations on
  an enumerated law (M3).
- `review-B1/probe_heavy.py`: the prototype's two references on a heavier law and at α = 0.0025.
  It runs in about 85 s with `4000 2000 2.5 799`.
