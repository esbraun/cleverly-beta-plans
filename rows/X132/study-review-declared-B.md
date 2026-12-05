# X132 Part B: design review of the declared `inverse-weight-calibration-longitudinal` study

Reviewed at cleverly-tmle `claude/project-thread-nzzhpp` head `d331d8cb1b` (with the band fix
`b93b192e16`), and plans `claude/project-thread-nzzhpp` head `1267dec2`: `declared-B.md` rev 1, plan B
sections 2 and 5.1 to 5.3, `p0b-reading.md`, `probe-B/` (probe scripts and outputs, `pilot.json`,
`sizing.py`, `pilot_counts.py`, `smoke.py`). Code: `tests/studies/inverse_weight_calibration_longitudinal.py`,
`_properties.py`, `_pilot.py`, `_inverse_weight_longitudinal_laws.py`,
`tests/canonical/inverse_weight_calibration_longitudinal/regenerate.py`,
`tests/unit/test_inverse_weight_calibration_longitudinal_design.py`,
`src/cleverly/validation/_weight_longitudinal.py`, `src/cleverly/sensitivity/_balance_time_bands.py`,
`balance_time.py`, and `docs/development/method-benchmarking.md`.

Targeted tests: `pytest -n 3 tests/unit/test_inverse_weight_calibration_longitudinal_design.py`, 26
passed. Scratch scripts are in `/tmp/claude-0/review-B/`: `size.py` (independent sizing), `q.py`
(B-LB3, the tail's two-sided form), `p4.py` (probe 4 per-member counts), `lb5c.py` and
`lb5c_rate.py` with `lb5c_rate.json` (150 fresh F-LB5c keys on a scratch stream), `lbc.py` (the
within-cluster terms of LBC). Compute used: about 10 CPU-minutes.

## Verdict: fix, then run

Most of the study is sound. The laws LB0 to LB6, the T, F-LB0, D and M cells, the seeds, the
shards, and the columns each gate reads all check out. I recomputed the sizing on my own and get
the declared 0.9530. Four things need to change before the run:

1. **LBC has no within-cluster dependence in any label the members or bands read.** S-LBC and
   B-LBC cannot show the failure they exist for.
2. **F-LB5c cannot answer the competing claim.** The pilot already shows the competing members at
   nodes 2 and 3 rejecting at 0.07 to 0.12 at the single-reading level on the "correct" GLM. The
   declared family-wise gate cannot see this.
3. **The sizing credits B-LB3 with its pilot point rate below its theory limit.** Under a rule
   that keeps the pilot's uncertainty, the product is 0.940. At the limit, B-LB3 alone passes with
   probability 0.79.
4. **No cell measures the bands' false-alarm rate on learned fits.** Learned fits are where the
   bands are used, and Part A gated this case (B2L).

Fixes 1, 2 and 4 each need a short probe on its own stream, then a re-sizing. None of them touches
a cell that is already sound. After the fixes, a repeat review should check the new laws and the
new product.

## Findings

### 1. Major: LBC's cluster effect is in `W` only, so the within-cluster terms the cells test are zero

*Location:* `draw()` for `law == "LBC"` in the study module (cluster effect added to `W` after
`laws.simulate`). Cells S-LBC (`__any` and every member, gated at 0.075) and B-LBC`__normal`
(reading). Declaration 1.3.

*What I found.* `W` enters only `Y` (`Y = 0.5 L_4 + A_3 + 0.3 W + e`). The treatment and retention
laws read `L_t` and `A_{t-1}`, never `W`. So given every unit's history, the labels of two units in
one cluster are independent, and `E[(D_i - s_i)(D_j - s_j)] = 0` for every pair. The same holds for
the bands: the linearized SMD is a sum of `(D_i - s_i) f(H_i)`, whose within-cluster
cross-products also have mean zero. The clustered reference's within-cluster term therefore
estimates zero and only adds noise.

I measured this over 200 LBC draws of the node-1 treatment residuals on the true score
(`lbc.py`). The sum of within-cluster cross-products is **0.005** times the diagonal (SD over draws
0.10). A cluster intercept `b_c ~ N(0, 1)` in the treatment logit, with the oracle its marginal,
gives **1.32** times the diagonal: the variance more than doubles.

So a shipped member or band with the cross term dropped, or with a wrong one, would pass S-LBC as
it is declared. Part A's LC put `b_c` in the propensity and integrated it out of the oracle (Gauss
and Hermite), and S3c showed that a member without the cross term reads 0.20. Plan 5.1 does not
list LBC; it first appears in the code, and no earlier review saw it. B-LBC has the same defect. The
docs will cite the normal bands' rate "behind the descriptive choice" (declaration 1.1), but the
choice exists because of dependence ("independent redraws would understate the variance"), and
this law has none.

*Fix.*
- Put the cluster intercept in the treatment logit at every node (and, optionally, in the
  retention logit). For the oracle, use each unit's marginal given its own history:
  `P(A_t = 1 | H_t) = ∫ expit(η_t + b) Π_{s<t} p(A_s | H_s, b) φ(b/σ) db / ∫ Π_{s<t} p(A_s | H_s, b) φ(b/σ) db`,
  by Gauss and Hermite. Retention stays exact if `b` is not in it.
- Check the oracle against Monte Carlo in the design test, as Part A did for LC.
- Add a no-cross-term reading, Part A's S3c: the shipped clustered member with the within-cluster
  term dropped, referred to the same chi-square. It shows the dependence is real.
- Re-probe O-LBC on its own stream (4,000 keys, as now) and re-size it. Expect the rate to rise
  (Part A's B2C read 0.060 at `m = 4`), so the group may need more keys.
- Rerun B-LBC on the new law. Probe 2's `band_cluster`, 34 of 100, was measured on the old law.

### 2. Major: F-LB5c does not measure the competing member's size; the pilot already shows it oversized at nodes 2 and 3

*Location:* group F-LB5c (2,400). Cells `F-LB5c__any` (ceiling 0.05 at the family level) and
`F-LB5c__competing` (reading, family level). Declaration question 4. Plan 5.1 says "the competing
member's size is read in 5.3 on a correct cross-fitted GLM".

*What I computed.* Probe 4's `lb5c_glm` (300 keys, family 35) stores every member's p-value. At
the single-reading level 0.05 (`p4.py`):

| member | probe 4, p < 0.05 | 150 fresh keys (`lb5c_rate.py`) |
| --- | --- | --- |
| competing[1] | 16/300 (0.053) | 7/150 (0.047) |
| competing[2] | 16/300 (0.053) | 11/150 (0.073) |
| competing[3] | **36/300 (0.120)** | **12/150 (0.080)** |
| treatment, censoring and cumulative members | 0 to 12 of 300 (at most 0.04) | |

- Pooled over both samples, node 3 reads 48/450 (0.107). `P(Bin(300, 0.05) ≥ 36)` is about 1e-6.
- The other members on the same fits read below nominal, which is the usual cross-fitting
  behaviour.
- My fresh keys show the competing rows and events per fit. Node 2 has a median of 885 rows and 61
  events, node 3 451 rows and 32 events. A main-terms GLM is fitted on four fifths of the rows at
  risk, with about 8 to 10 history columns.
- The out-of-fold calibration slope of the competing score (logit of the label on the logit of the
  score) has a median of 0.59 at node 2 and 0.46 at node 3. These slopes are noisy, but they
  consistently point to overfitting from few events per covariate.
- On one fit at `n = 20,000` (`lb5c.py`) the member's rows, labels and scores agree with the law,
  and node 3 reads p = 0.42.

So the most likely explanation is that the learned competing score at `n = 2000` is not calibrated
out of fold. The member is then right to flag it, and the cell is not a size cell. A member defect
that shows only at small row counts is not ruled out.

Either way, the declared gates cannot see it. The family-wise `any` read 4/300, and at the family
level a competing member that is 2.4 times nominal adds about 0.003. Even a much larger excess
would pass the 0.05 ceiling.

*Fix.*
- **Measure the competing member's size exactly, on an oracle score.** The engine takes no declared
  competing factor, but the member reads its score only through `_Scores.competing`, which both the
  per-node member and `cumulative_rows` call. Patch it in the study to return the law's
  `1 - competing_score(L_t, A_t)`, as the seam controls patch the observed moment. Declare
  treatment and retention as now. Add a group S-LB5c with each competing member's size gated at
  0.075 at the single level and the family-wise rate gated at 0.075. Size it from a probe. The
  per-node competing members are then exact, like the other per-node members.
- **Keep a learned false-alarm cell, but make it a fair one.** Give the competing learner the law's
  own terms (`L_t`, `A_t`, a correct and parsimonious model, like `LaggedProjection` on LB4), or
  raise the event rate or `n`, so the out-of-fold score is calibrated. Read each competing member
  at the single level as a reading beside `__any`.
- Before either change, diagnose the node-3 excess. Run the member on the patched true score on
  probe-sized samples. If node 3 still reads high on the true score, the member has a defect, and
  that has to be fixed before the run.

### 3. Major: the sizing reads B-LB3 at its pilot point rate below the theory limit; with the pilot's uncertainty the product is 0.940

*Location:* `sizing_pass_probability` (exact cells at `min(k/n, 0.05)`). B-LB3 at 1,000. Declaration
1.5 and question 2.

*What I computed* (`size.py`). I built my own passing sets from the binomial dual of
Clopper-Pearson and used exact beta-binomial averages. The declared rule reproduces **0.9530**, and
every cell agrees with the code. Below, exact cells are scored four ways and all other cells stay
at their posterior average:

| exact cells scored | product | B-LB3 (R = 1,000) | B-LB0 (R = 2,000) |
| --- | --- | --- | --- |
| `min(pilot rate, 0.05)` (declared) | 0.9530 | 0.9990 at 0.036 | 0.9963 at 0.048 |
| Jeffreys posterior **conditioned on rate ≤ 0.05** | **0.9398** | **0.983** | 0.9986 |
| at the limit 0.05 | 0.747 | **0.790** | 0.988 |
| no credit for exactness | 0.672 | 0.953 | 0.872 |

The theory bounds B-LB3's rate at 0.05. It does not put the rate at 0.036. A pilot of 18/500
cannot tell 0.036 from 0.048: the Jeffreys 95% interval is 0.022 to 0.055. Taking the point rate
when it falls below the limit throws away exactly the pilot error that Part A's rule exists to keep.
Part A's own `min` rule only met rates above the limit (S1 at 0.0547), so the loophole never
arose there.

Is it right to treat B-LB0 and B-LB3 as exact at all? Mostly yes, and I accept it:
- Each banded row's randomization p-value counts ties against the finding, and is doubled over two
  tails.
- `is_finding` and `band_rank` agree.
- The unit tests show the layout reproduces the table's SMD (`test_the_layout_reproduces_the_table`)
  and that the Monte Carlo bands match the exact law.
- Small strata are left out from the scores, and the empty-group draws count in both tails.

One caveat: the family size `m` depends on labels of nodes inside the same family, through the
strata of earlier treatments, the rows at risk and `e_min`. So "Bonferroni ≤ 0.05" holds up to a
second-order term. That supports reading the cell at most at the limit. It does not support reading
it at a pilot point below the limit.

The same rule changes nothing material for the per-node members: at the limit each passes with
probability at least 0.9995 at its declared R.

*Fix.*
- Score exact cells by the Jeffreys posterior conditioned on the rate being at most the limit, and
  say so in the docstrings of `sizing_pass_probability` and `exact_cell`.
- **Raise B-LB3 to 2,000.** That gives 0.9997 conditioned and 0.988 at the limit, and the product
  becomes **0.956**. At 1,600 the product would be 0.9548.
- Update the design test, the declaration's 1.5 and section 3, and the module docstring. The
  additional cost is about 11 CPU-hours (1,000 balance keys at about 40 s each).

### 4. Major: no cell measures the over-time bands' false-alarm rate on a learned (cross-fitted) fit

*Location:* the balance cells. B-LB0 and B-LB3 are oracle fits; B-LB1 is detection only. Plan 5.3
lists "band size on oracle scores and detection on LB1".

*What I found.*
- The bands ship on cross-fitted fits (`test_a_cross_fitted_fit_carries_bands`); in-sample learned
  fits get no band. Cross-fitted fits are the ordinary use.
- On a learned score the redraw is not exact: the labels trained other folds' scores. This is the
  same argument plan 2.5 makes for the members, which is why F-LB0 exists.
- Part A gated the matching case: B2L, ceiling 0.075 on a correct logistic fit.
- Part B has a pilot for it already. Probe 2's `band_LB0` (cross-fitted GLM on LB0, randomization
  reference) found 1 of 40.
- Without such a cell, the "longitudinal balance bands" grid row would claim calibration that was
  measured only on oracle scores.

*Fix.* Add a cell B-F-LB0: `covariate_balance` on correct cross-fitted GLM fits of LB0 (its own
group, or added to F-LB0's fits), ceiling 0.075, as Part A's B2L. 1/40 is too thin to size from: the
Jeffreys posterior leaves 21% of its mass above the passing rate (55/1,000) at R = 1,000, and
the cell's averaged pass probability there is 0.79. Run a
probe of 300 to 400 keys on its own stream, then size the cell with the rest. If a pilot cannot be
afforded, declare it as a reading and say in the docs that the learned-fit rate is not gated. On
merit, gate it.

### 5. Minor: dropping the tail's lower end is right, but the declaration gives the wrong reason

*Location:* declaration 1.2 and question 1. The comment on `TAIL_CEILING`.

*What I computed* (`q.py`). The Jeffreys posterior of T-LB3`__always` (81/57,500) puts
**2.6e-5** of its mass below `0.4 alpha'`, not "real mass". The two-sided gate does not "top out
near 0.94". It is a cost question:

| R per T group | T-LB3 always, two-sided | four T cells, two-sided |
| --- | --- | --- |
| 30,000 | 0.633 | 0.507 |
| 57,500 | 0.866 | 0.852 |
| 100,000 | 0.957 | 0.956 |
| 200,000 | 0.991 | 0.991 |

On merit, I agree with the ceiling alone:
- The validity claim of a Bonferroni-gated member is the ceiling, and P0-B shows the redraw
  conservative at the learned family (0.65 to 0.83 of `alpha'`).
- A lower end at `0.4 alpha'` would gate closeness to nominal, which is not a property the method
  claims.
- Power at the tail is what the lower end was protecting. The D floors already gate it: D-LB1-4000,
  D-LB4 and D-LB5 cumulative read the shipped reading at the learned family (23), with the same
  redraw at the same tail.
- A cheap floor (`0.1 alpha'` to `0.2 alpha'`) would leave the product almost unchanged (0.9766 to
  0.974 over the four cells), but it would only duplicate that liveness. It is not needed.

*Fix.* Rewrite 1.2 and the `TAIL_CEILING` comment with this reason. Publish each T cell's rate over
`alpha'` with its 99% interval (`gates.csv` already has `low` and `high`), and cite it in the docs
as the measured conservatism.

### 6. Minor: D-IPSI's detection is carried by the cumulative members, not the tilt members

*Location:* `D-IPSI__any` (floor) and `D-IPSI__tilt` (reading). Plan 5.3's "the IPSI tilt's size and
detection".

Probe 5 (200 keys at `n = 4000`): any 174, cumulative 154, tilt **82** (0.41). The gate is sound
as an "any member of the IPSI family" claim. The docs and the grid row must not say that the tilt
member detects LB1.

*Fix:* word the row as detection by the IPSI fit's family. Keep the tilt rate as the reading it
already is.

### 7. Minor: the rate behind the descriptive form is measured on the clustered path only

*Location:* B-LBC. `NORMAL_UNCALIBRATED` covers both `normal_clustered` and `normal_large`.

The above-cap path on unclustered fits is backed only by a forced probe of 6 of 24 (commit message
of `b93b192e16`). If the docs cite a measured rate for both paths, add a reading that forces the
normal reference on the B-LB0 fits: patch the work cap and the form, as Part A's B2N did. It costs
nothing extra because the normal reference draws nothing. Otherwise cite only the clustered rate,
measured on the fixed LBC (finding 1).

### 8. Nit: readings count an unreadable fit as a hit whatever the reading's direction

`counts()` treats `READING` like a ceiling. For `C-LB1__slope` and `C-LB4__slope` (1 = inside the
interval) and `M-swap__unmutated`, a missing value then inflates the favourable side. Nothing is
gated on these, but publish the unreadable count separately for readings.

### 9. Nit: probes 2 and 4 used one redraw seed and one fold seed for every key

`random_state=1` (and `seed=7` in `members`) is the same on every key. The probe counts behind
S-IPSI (probe 4's 1,000 keys), F-IPSI, M-swap, M-post and B-LB1 are therefore not strictly
independent draws. With at least 2,000 redraws per member, the shared uniforms move the critical
values negligibly, so the sizing stands. Note it in the declaration's section 5. The declared run
seeds per key.

### 10. Nit: B-LBC passes `random_state=None`

This is harmless, because the clustered path never redraws. Pass `balance_seed` as the other
balance groups do, so a future reference change cannot make B-LBC irreproducible.

## Checked and sound

- **Laws.**
  - LB0, LB3 and LB3s hold the null by construction on oracle scores.
  - The primary truth 1.6125 checks: `E[L_4] = 0.7 (1 + 0.5 + 0.25)`.
  - P0-B confirmed LB1 at `d = -2` (per-node 300/300, slope inside its interval 290 to 300 of 300)
    and LB4 at `c = -2` (cumulative 285/300, per-node at size).
  - LB5's censoring member cannot detect, by construction, and is a reading. LB6's policy members
    are exact.
  - LB5c's competing law is a main-terms logistic in the history. The design test checks it. See
    finding 2 for what the learned fit does with it.
- **Controls.**
  - M-swap and M-post patch only the observed moment, through `_observed_moment` (arm members go
    through Part A's `member`) and `_observed_ratio_moment` (tilt and cumulative). They fail if the
    seam goes away, because the patch then changes nothing and the floor at 0.80 goes red. The
    design test shows that each patch moves only its own members.
  - As in Part A finding 4, these are seam controls. A consistent error in the weight is caught by
    the exact size cells, for example a post-label stratifier in both paths would break
    S-`cumulative`. Word their claim that way.
  - U-LB4 drops `M_{k-1}` from both the statistic and the reference, keeping the predictable
    stratifier. That is a valid test at the truth, and as a reading it needs nothing to fail
    (probe 4: any 37 against 32 of 40).
- **Exact members.** Every per-node member on an oracle score (treatment arms, policy arms, tilts,
  censoring on the union of followers) has rows fixed by `H_t` (and `A_t`) and a redraw p-value
  that counts ties against the finding. Its size at 0.05 is at most 0.05 whatever the family.
  `exact_cell` correctly leaves out the cumulative members and LBC.
- **Columns.** Every gate reads the column its claim needs:
  - `any` at `0.05 / family_size`;
  - `p05__<member>` at 0.05;
  - `tail__<label>` at `0.05/23` on 9,200 redraws (exact level 20/9,201);
  - `per_node` excludes tilts; `confounding` for B-LB1.
  Unreadable fits count against ceilings and floors. The pilot counts (`pilot_counts.py`) apply the
  same direction, including the probe records from which NaN entries were dropped.
- **Pilot still valid.** Between P0-B (`89e38f72be`) and the head, `src/` changed only in the
  normal fallback of the over-time bands, which P0-B never took (fallback share 0).
- **Seeds and streams.**
  - Declared groups draw from `x132b-<group>` under seed 2026120521.
  - P0-B and probes 2 and 4 draw under 2026120421 on their own labels. Probes 5 and 6 draw under
    the declared seed but on `x132-p0b4-probe`, with probe 6 starting at key 1,000 where it
    overlaps probe 5's group.
  - Fit, balance and sample seeds come from separate labelled streams.
  - The design test checks that the declared, pilot, smoke and primary sample seeds are distinct.
  - Shards are contiguous per group, disjoint and covering. The declared run refuses unless every
    thread variable is 1.
  - 32-bit fit seeds give about 1.5 expected collisions over 113,600 keys. They share only folds or
    redraw uniforms between independent data sets, which is immaterial.
- **Over-time bands after `b93b192e16` (question 5).** No over-time call prints a band, p-value or
  finding from the normal reference:
  - Clustered calls go to `_normal` and then to `_finish`, which returns SEs only with
    `reference=None` and `family=0`. `draws=` above 0 on a clustered fit raises.
  - Above the cap the same happens.
  - Every other band comes from randomization: the default draws (capped, at least `200 m`), or
    forced draws of at least `40 m`. Both are exact for a fixed score, only coarser.
  - Averages, feedback rows, in-sample learned fits and collaborative fits carry no band.
  - The summary prints a reference only when `reference is not None`, and the plot reads only a
    finite `smd_null_low` and `smd_null_high`.
  - The one remaining unmeasured case is the randomization band on learned scores (finding 4).
- **Sizing arithmetic.** `sizing.py` and the design test agree with my independent recomputation,
  to four digits, under the declared rule.

## What to change before the run (summary)

1. LBC: a cluster intercept in the treatment logit with a marginal oracle, a no-cross-term reading,
   and a re-probe and re-sizing of O-LBC and B-LBC.
2. LB5c: an exact competing-size group on the patched true competing score, a fair learned
   competing learner, the competing members read at the single level, and a diagnosis of the
   node-3 excess first.
3. Sizing: exact cells by the posterior conditioned on the limit, and B-LB3 at 2,000 (product 0.956
   before fixes 1, 2 and 4 add cells).
4. A learned-fit band false-alarm cell (B-F-LB0), probed, then sized.
5. Rewrite the tail rationale. Word D-IPSI and the M controls as above. Decide how the docs cite the
   normal-band rate.
