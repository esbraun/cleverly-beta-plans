# Design review: S-l1 `few-cluster-point-estimands`, after the pilot

Reviewer: independent study design reviewer (Opus, medium effort), 2026-12-02.
Code: cleverly-tmle `claude/project-thread-9wjk78` at `fb0815c85`. Plans: `claude/project-thread-9k5z58`.
Read: plan 1.2, 5.0, 5.1, 5.7, test 13; progress entries from 2026-12-02 12:xx; the study, properties,
pilot, laws and floor modules; every committed pilot table; the raw failure records under
`diag/l-pilot2`. Ran `tests/unit/test_few_cluster_point_estimands_design.py` (17 passed) and
pandas over the committed tables. I ran no studies.

## Verdict

**Change, then declare.** The design holds up. The laws, ladders, R, the sizing arithmetic,
the follow-share and shift bounds, the witness and the primary all match the plan. The pilot
shows no ratio-scale-type defect in the estimate readings. But two loss mechanisms are
artefacts of the harness or the configuration, and under the new 0.01 failure bound they drive
floor raises that the study would wrongly report as few-cluster behaviour. One of them already
moves every family's predicted ATE transfer floor. Fix both (B1, B2), rerun the affected pilot
keys (a few CPU-h), regenerate the tables, and settle the clause-1 dispositions (point 2). Then
the property run can go. The budget has room: 785 CPU-h of fits, plus about 35 for the summary
and 2 for truths, is about 822 against 935.

## Blockers

**B1. A zero cluster SE on a non-learned-rule estimate discards the whole fit's draw.**
`floor.reference_readings` raises `AssertionError: a shown estimate reports the standard error
0.0`, marked `pragma: no cover` because "a shown interval always has a positive SE". The package
does show such intervals. On `equal10_crd`, every cluster has 5 treated and 5 control rows, and
the latent is c = -4, m = 8, so the two arms' outcomes are close to deterministic and opposite
in each cluster. Each cluster's mean of Y is then often exactly 0.5, so the cluster sandwich of
`ey_obs` is exactly 0. I reproduced this on replicates 8 and 38 of `equal10_crd`/plain/J6:
`ey_obs` has psi 0.5 and SE 0.0, while every other estimate has a positive SE. The natural-course
members of the tilt fit (`RiskRatioTilt(1.0)`) and the IPSI fit (`Incremental(1.0)`) do the
same. That accounts for 155 of the pilot's 413 failure records: `equal10_crd` plain 112, tilt 35,
IPSI 1; `equal10_arms` tilt 3; `equal10_strata` stratum_row 4. `key_rows` treats the exception
as a lost fit, so the draw is lost in **every** cell of that fit: ATE, ATT, ATC, `rr`, `or`,
`par`, `paf` and the arm means. At 4 to 8 lost draws in 400, `predicted_red` reads a
failure-bound red. That is the only source of the predicted ATE floor of 9 for in-sample
(shipped 6), stacked (6), fold-evaluated (8) and `DRTMLE` (8). Every ATE predicted red is a
failure-bound red on `equal10_crd` at 6 to 8 clusters, or a GLM loss on the unequal laws at 6
clusters. The same artefact raises `ey_obs`, `or`, `rr`, `paf`, `par`, `att` and `atc` to 9.

*Change:* read a shown estimate whose SE is exactly 0 as withheld, **for that estimate only**.
That is a miss under G1, and the draw leaves both control clauses, as plan 5.0 already rules for
the learned-rule kinds. Extend the 5.0 rule to every kind in the plan, with this reason. Add a
nonzero witness: a constructed fit with one zero-SE estimate leaves the other estimates' rows
intact and gives the zero-SE cell one withheld draw. Rerun the pilot keys `equal10_crd`
{plain, tilt, ipsi}, `equal10_arms` tilt and `equal10_strata` stratum_row at every count, then
regenerate the tables. Expected effect: the in-sample ATE floor goes back to 6 and the
fold-evaluated and `DRTMLE` ATE floors to 8. Stacked stays at 7 (B1 does not cause that
part; see m6). Separately, report to the row thread that the package shows a zero-width
cluster interval. Whether a zero cluster variance should withhold the interval is a package
question, not a study one.

**B2. `drtmle_known` refuses draws whose declared propensity leaves [0.01, 0.99], and the rate
grows with J.** Every `CapabilityError` in the pilot (34 of them) is `drtmle_known` on a law
with V in the propensity: plain, projection, three-arm and cluster-stratum fits on the share,
share3 and strata laws, at 8 to 39 clusters. The package correctly refuses to truncate a known
mechanism (`DRTMLE_G_BOUNDS` = (0.01, 0.99), part (k)'s). On these laws a row below 0.01 becomes
more likely as N grows. `unequal_share`/plain at 39 clusters lost 3 of 400 draws (propensities
0.0090 to 0.0097). Under the Jeffreys posterior, the predictive chance that such a cell exceeds
80 lost draws of 8,000 is about 0.32. Fourteen cells at or above their predicted floor have
p ≥ 0.3, including `drtmle_known` plain on `unequal_share` at 39 and on `equal10_share` at 20,
and the projection on `equal10_share` at 30. One such red at 39 sets the `DRTMLE` ATE transfer
key and the arm-mean, `ey_obs`, `rr`, `or`, `par` and `paf` floors to 40. The cause is a
positivity property of the law relative to a configuration constant, not a few-cluster
property. The project rules ask the study to refuse an unsupported composition explicitly, not
to report it as a floor.

*Change:* for `drtmle_known` on the laws whose declared propensity reads V (share, share3,
strata), pass `g_bounds` that contain the law's declared propensity on all but a negligible
share of draws at the largest N. The index is linear in jointly normal variables, so the per-draw
probability has a closed form. Declare that bound in plan 5.1 as a configuration of these laws,
with its reason. Check with a smoke that no `CapabilityError` remains on `unequal_share` and
`unequal_share3` at 39 clusters. Rerun `drtmle_known` on those keys' pilot, or record why the
handful of recovered draws cannot move a reading. Do not change the law.

## Majors

**M1. Clause-1 dispositions for the keys still missing a size type** (point 2). Declare the
disposition of each key in the module as a constant, and have test 13 assert that it equals
`missing_size_types` from the pilot reading. Terminal-now keys need the cancellation argument
in plan 5.1. Step keys need the declared step pilot. Rulings and steps are in point 2.

**M2. Predicted reds below the study's resolution are not listed** (plan 5.0, adequacy: "the
design test lists the pilot cells whose posterior lies mostly there as predicted reds"). The
pilot reading lists only cells whose Jeffreys 99% upper end is below 0.90. Of the 18,641 cells
at or above their predicted floor, **876 have posterior median coverage below 0.90**, and 4,582
have more than half their posterior mass below 0.925. If every cell were at 0.925, about 470
would read below 0.90. The excess is real shortfall, concentrated in in-sample and stacked
`msm_identity` (51 and 46 cells below 0.90), `msm_log`, `regime_contrast` (87 in sample),
`regime_mean` (71 stacked), the strata, `cate_projection` and the learned-rule kinds. Example:
stacked known `learned_rule_contrast_natural` on `equal10_rule` at 39 has posterior median
0.860. Its upper end clears 0.90, so the reading puts its predicted floor at 39, but at 8,000
draws it will almost surely be red, and the floor will be 40. So the predicted floors are
optimistic. Many keys will rise in the run, which is a finding, not a defect. *Change:* add
`below_resolution` (posterior P(coverage < 0.925) > 0.5) and `likely_red` (posterior median
below 0.90) counts per key to `pilot-sizing.csv` as reported columns, and state in plan 5.4
that the run is expected to raise the listed keys. The predicted-floor rule stays as declared.

**M3. The failure bound's chance raises are outside the sizing** (point 3). The 0.5
chance-raise bound covers G1, G2 and the clauses on the adequacy boundary. Lost fits are not in
it. At 0.01 and R = 8,000 (red above 80 lost), a cell that truly loses 0.6% to 1% of its draws
reads red with probability 0.01 to 0.5. *Change:* after B1 and B2, add the posterior predictive
probability of a failure-bound red at R = 8,000 to every cell at or above its key's predicted
floor (Jeffreys posterior on lost/draws, binomial at R). Report each key's expected number of
failure-bound raises and list the cells above 0.05, as reported readings. Losses that remain
after the two fixes (GLM separation or singularity at 6 and 7 clusters, fold-evaluated `paf` on
folds with no event) are estimator properties and read as declared.

**M4. Wire the clause-1 licensing into the floors explicitly.** `kind_floor` reads
`clause_one_laws.get(kind)`, which is keyed by kind within one family. `pilot.clause_one_laws`
returns keys of the form `(family, kind)`, and a missing entry means clause 1 gates on **every**
law. That direction fails safe, but it would raise the floors of the 84 never-licensed estimates
through unpowered controls. Combine and test 15 are not written yet. *Change:* commit the frozen
`pilot-clause-one.csv` as the declared licensing. Build the per-family mapping from it in
combine, with an explicit empty tuple for keys on the terminal rule. Add a test that every key
has an entry and that the terminal keys' entries are empty.

**M5. Witness mutation control at the pipeline level** (point 5): change as ruled below.

**M6. Audit block size** (point 4): change as ruled below.

## Minors

- m1. The progress note's claim that "34 of 136 estimates have no licensed law (structural)" is
  out of date. The committed table has **84 of 331**. About 50 of them miss by 0.70 to 0.80,
  almost always at 6 to 8 clusters or in a single configuration, so they are borderline, not
  structural. The structural ones read about 1.0 or more: the MSM and projection slope
  coefficients (1.02 to 1.09), the middle arm of the three-arm law (latent 0), and the natural
  contrast on the weak laws. Correct the narrative, the plan and the docs.
- m2. The learned-rule truth `harness(...).truth` is `np.mean(fold values)`, unweighted. Confirm
  that this is the package's definition of the stacked fold average when folds differ in mass:
  unequal sizes, or J not divisible by the fold count. Add a unit test on an unequal-mass split.
  The fold-evaluated fit refuses unequal mass, so it is not affected. For the record: stacked and
  fold-evaluated learned-rule SE ratios of 0.80 to 0.89 at 39 clusters on the strong laws, with
  bias near 0, fit the package's own reading of an SE about 9% small at n = 1,000 on a
  misspecified law (`_support_rows.py:1730ff`). I do not read them as a defect.
- m3. `property_failures.set_aside` sets aside a whole *family* when any cell has fewer than 2
  survivors. S-l1 has one family, so one exhausted cell would read every cell of its shard red.
  The pilot's worst loss is 23 of 400 (5.75%), so this will not happen, but add a guard: refuse
  a shard with an exhausted cell and name the cell, rather than set aside 1/170 of the study.
- m4. `natural_course_mean` reads identically in every configuration of a family (and the
  natural-course tilt and IPSI members repeat it), because the estimate is the sample mean and
  uses no nuisance. Count these cells once when the evidence page cites the support for a kind.
- m5. The heavy-tailed SE flag (5.7 M1) matters for licensing too. `drtmle_known`
  `par[S_cluster=1.0]` on `equal10_strata` at 9 reads a paired ratio of 6.41, which alone
  unlicenses that estimate on that law. Keep the conservative reading (unlicensed), and mark it
  heavy-tailed in `pilot-clause-one.csv`.
- m6. State in plan 5.4 the transfer consequences the corrected pilot predicts. After B1 the
  stacked ATE floor is still predicted at 7, from GLM losses at 6 clusters on `unequal_share`
  and on the five-covariate configurations on `unequal_informative`. A transfer key raising the
  shipped stacked floor is a product change and needs its declared narration.
- m7. Test 13 asserts `reds_at_or_above == 0`, which is true by the definition of the predicted
  floor. It does not assert the plan's "ladders and laws" or the terminal-rule declaration. Add
  the M1 assertion and the check that `dose step` is 0, so that `shift_contrast` is on the
  terminal rule on both size types.
- m8. `known_regime_mean` contradicts plan 5.1's expectation that it would "license clause 1 on
  every rule law". On `equal10_ruleweak` it reads 0.74 to 0.82 at every count, and on the strong
  equal laws 0.71 to 0.74 at 6 and 7 clusters. Record this in the plan beside the SD table.

## Per-point rulings

### 1. Clause-1 licensing per (law, estimand): **accept**, with M4 and m1

The argument is sound. Under the per-law reading, clause 1 gates on a law only if every
estimate's worst ratio there is at most 0.70. Under the per-estimate reading it also gates on
that law for every estimate whose own worst ratio is at most 0.70. So the gated set is a strict
superset, and no cell that the declared reading would gate goes ungated. The licensing still
takes the worst ratio over every configuration and every count, which is the conservative
reading. The control's target failure is "the IID SE would have passed". Where an estimate's
IID SE is at or above its cluster SE (slopes at 1.02 to 1.09), clause 1 cannot show that failure
at any R, so gating it would test nothing. This is not a way to game the control. The positives
and clause 2 still gate on every law. And the 0.70 licensing threshold sits 0.10 below the
clause's 0.80, which leaves margin for selection noise among estimates near the line.

Two caveats. First, the per-estimate reading is weaker in one respect: it **triggers the step
rule less often**. A kind with one licensed estimate on a size type triggers no step, where the
per-law reading would. That is acceptable because the docs must say what is gated. The evidence
page should name the unlicensed estimates **per estimate** (for example "MSM slope coefficients:
clause 1 reported only"), not per kind. Second, the progress note's "structural" label does not
fit the borderline estimates (m1).

### 2. Keys missing a licensed size type: **change** (some to the terminal rule now, the rest to the declared step)

What the pilot shows: almost every miss is set by the **lowest counts** (6 to 8 clusters, where
the cluster SE is small-sample low, so the IID-to-cluster ratio rises) or by **one
configuration**. The same estimates read 0.60 to 0.69 at 15 to 39 clusters. Such a miss is not
structural, and the declared step is the plan's remedy. Only an estimate whose latent loading
cancels by construction is structural.

**Terminal rule now** (structural; write the cancellation into plan 5.1 with the pilot
numbers):

- `shift_contrast`, all families: done. Both declared dose steps ran and neither licenses
  (0.78 to 0.93 at step 1, 0.75 to 1.06 at step 2).
- `learned_rule_contrast_natural`, all families, both size types. Learned rule against natural
  course is a contrast of two mixtures that each treat about half the rows. On the weak laws
  (m = 0) every regime contrast carries no first-order latent, and the ratio reads about 1.0
  (0.90 to 1.08). On the strong laws |c| = |c + m|, so both mixtures cancel the latent, and the
  ratio reads 0.68 to 0.80. Plan 5.1 already predicts that this kind ends on the terminal rule,
  and a step that keeps |c| ≈ |c + m| cannot change that.
- `stratum_ey_obs`, all families, both size types. It is a natural-course mixture within the
  stratum on the share law (c = -4, m = 8, treated share about 0.5), the same cancellation as
  `natural_course_mean` on the strong rule laws (plan 5.1 SD 0.076 against 0.256). It reads
  0.75 to 0.86. The declared share-law step (|c| and m up by 1) leaves a loading of about
  0.5·|c| − 0.5·|c + m| ≈ 0.5 against 4 or 5 on an arm, so a step cannot license it.

**Step pilot first** (not structural; the estimate carries the full latent, and the miss is a
small-count or single-configuration excess). Use the plan's declared steps of at most two,
pilot only the affected configuration and option, and run on the `pilot` stream at 400 draws
and every ladder count:

| key (size type) | what misses | step 1 / step 2 |
| --- | --- | --- |
| stacked `att` (unequal) | `tmle_stacked_d5_estimated` on `unequal_share` at 6 clusters only (0.72); the other three configurations read at most 0.62 | `unequal_share` c = -5, m = 9 / c = -6, m = 10 (5.1: "|c| and m up by 1"), plain option, stacked configurations |
| stacked and fold `known_regime_mean` (equal) | `equal10_rule` 0.74 at 6 clusters, `equal10_ruleanti` 0.71 at 7, `equal10_ruleweak` 0.74 to 0.82 at all counts | strong equal rule laws c = -5, m = 10 / c = -6, m = 12 (keeps \|c\| = \|c + m\|, the rule laws' declared design, so the witness and follow shares keep their meaning); weak equal law c = 4, m = 0 / c = 5, m = 0 (keeps m = 0, the reason the weak laws exist) |
| stacked `learned_rule_mean` (both), fold-evaluated `learned_rule_mean` (equal) | weak laws 0.70 to 0.72 at 6 and 7 clusters (stacked), 0.74 (fold, ladder from 8); plan 5.1 predicts licensing on the weak laws | weak rule laws c = 4, m = 0 / c = 5, m = 0, learned-rule option |
| `drtmle_known` `arms3_mean` (equal) | `ey[0]` 0.71 at 8 and 9 clusters, `ey[2]` 0.72 at 8; `ey[1]` has latent 0 and is structural | `equal10_share3` c = -5, m_a = (0, 5, 9) / c = -6, m_a = (0, 6, 10) |
| `drtmle_known` `stratum_ate`, `stratum_paf`, `stratum_par` (equal) | S_row estimates 0.76 to 0.97 at 8 to 10 clusters, at most 0.70 from 20; `par[S_cluster=1.0]` is heavy-tailed (m5) | `equal10_strata` c = -5, m = 9 / c = -6, m = 10, stratum_row option, `drtmle_known` |

Declare the consequence before these pilots run. A stepped law that licenses is **added** as a
clause-1 law for that key only. That key's cells on the stepped law join the property run,
positives and controls gated. The declared laws stay unchanged. Replacing `unequal_share` would
move the primary and transfer cells, and replacing the rule laws would move the witness. Price
the added cells from the step pilot's timing; the budget headroom is about 110 CPU-h. A key that
does not license after step 2 goes to the terminal rule on that size type. From the pilot
timing, these step pilots cost under about 10 CPU-h in all, because each runs only the affected
configuration. If the row thread prefers not to add laws this late, the only alternative
consistent with 5.0 is the terminal rule for these keys, stated as a deviation in the plan with
this table. I do not recommend that, because the declared procedure exists and is cheap here.

### 3. Predicted failure-bound red and FAILURE_BOUND 0.01: **accept**, with B1, B2 and M3

Plan 5.0 declares 0.01, so moving the code from part (k)'s 0.05 is a correction, not a
deviation. The test pins it. The "posterior median lost share above 0.01" reading is a fair
"more likely than not" prediction: 4 lost of 400 gives a median of 0.0109 and a red chance of
about 0.5 at 8,000. Treating such a cell as (0, draws) in `predicted_floor` is right, since a
bound-exceeded cell reads red in every role. But at this bound the reading exposed two artefact
mechanisms (B1, B2), and it needs the predictive risk reading (M3), because a probability near
0.3 does not show as a predicted red at all.

### 4. Audit block: **change: drop the derivable columns, keep 100 replicates**

Test 17 check 3 needs the block-0 moments recomputed exactly from the audit rows. Check 5 needs
the per-draw truth of the learned-rule cells. The interval audit screens on the block. Of the 45
columns, only these cannot be derived: per estimate, `n`, `truth`, `estimate`, `kind`,
`package_kind`, `follow_share`, `treated_share`, `fallbacks`; per draw, the positive's
`std_error`, `reference_df`, `withheld` and `trigger`, and the control's `std_error`.
`covered`, `rejected` and `half_width` follow from the estimate, the truth, the SE and the
critical value of the df. `normal_reference`, `t_j_minus_1_reference`, `t_j_minus_2_reference`
and `wang_inflated` share the positive's SE (Wang scales it by a constant of J and p) and carry
known df and triggers. So rebuild them with the module's `arm_row`, as re-review m6 already
requires, and the recomputation stays exact. That keeps about 14 columns, 4 of them categorical
per-cell constants (dictionary-encoded in parquet). It should land near plan 5.7's 60 to 80 MB.
Measure it in a smoke and re-declare the figure. Do not cut replicates: 100 per cell is what
makes check 3 an integrity check on every cell, and S-l2 and S-l3 will need the same layout.
Also measure check 3's rebuild time for test 17's `ci-budget.json` entry. Rebuilding about 2.3
million estimate rows into arm rows must fit the artifact tier.

### 5. Learned-rule witness mutation as a constructed-frame unit test: **change: add a pipeline-level control**

`test_the_witness_fails_a_constant_or_lopsided_rule` tests `witness_table`'s arithmetic. It
cannot catch the failure the plan's mutation exists for: a witness that reads the wrong thing.
Suppose `treated_share` came from the natural-course or static column of
`result.nuisance.regimes`, or from the wrong fold. The natural course reads A, about 0.5 with
spread, so it passes the witness whatever the learner does. *Change:* commit a small mutation run
(`pilot-witness-mutation.csv`). Use 100 draws on the `pilot` stream of `equal10_rule` and
`unequal_rule` at 10 clusters, `tmle_in_sample_known` and `tmle_stacked_known`, through
`fit_rows`. Fit each draw once with the declared interacted learner and once with the main-terms
learner. Test 13 asserts that every main-terms cell fails the witness (the probe read constant
rules on 0.47 to 1.00 of draws) and every declared-learner cell passes. The cost is well under
0.5 CPU-h. Keep the unit test.

### 6. The pilot readings

- In-sample `learned_rule_mean` and natural contrast at 40; stacked 30 and 39: **real, not a
  harness defect.** In sample, the bias is 1.1 to 1.3 SD at 10 clusters and 0.7 to 0.9 at 39 on
  the strong laws, much smaller on the weak laws (where the latent widens the SE), and coverage
  rises with J (0.63 to 0.79, up to 0.84 to 0.87). That is the optimism of valuing the rule on
  the rows that chose it, a finite-sample failure of the asymptotic claim in plan 2's table.
  Route the product consequence: the in-sample learned-rule value takes floor 40 (`FEW_CLUSTER_THRESHOLD`,
  no supported count). The cross-fitted fits are unbiased, with the SE 10 to 20% small (m2).
- In-sample `msm_logit` 15: **real**. `msm[a:W1]` on `unequal_share` reads 0.855 and 0.858 at 8
  and 10 clusters with SE ratios 0.63 and 0.69 and no loss.
- Fold-evaluated `paf` 15: **real**. On `equal10` at 8 to 10 clusters the fit drops `paf` on
  folds with no event (7 to 23 of 400), and the kept draws read bias −0.67 to −0.79 SD with SE
  ratios 0.64 to 0.77. The loss is informative, and counting it as a miss is right.
- Regime f_min 0.277: matches planning (108/390, the adverse rule's 5th percentile at 39).
  Favourable regimens fall below it on at most 0.0036 of draws, inside the 0.01 gate. b_shift
  0.379 against planning 0.36, above the population 0.346. Primary at 10: 374 of 400, consistent.
  Worst-case chance raises 0.0006, and no key below target: consistent. Witness: all 258 cells
  pass, constant share at most 0.035, no SE-0 draws.
- **Contradicts the plan:** the ATE transfer floors of 9 (artefact, B1);
  `known_regime_mean`'s licensing (m8); the optimistic predicted floors (M2). **Defect
  signals:** B1 and B2. I found no other reading of the ratio-scale kind. The log-scale arms
  (`rr`, `or`, `arms3_*`, stratum ratios) read coverage and SE ratios in line with the
  difference-scale estimates on the same draws.

### 7. Other items before the declaration and the property run

1. B1 and B2, the pilot reruns and the regenerated tables (after B1, the predicted floors and
   `cells_at_or_above` change for every plain kind).
2. The M1 disposition table, the step pilots of point 2, and their declared consequence in plan
   5.0 and 5.1.
3. M2 and M3 reported columns, and the plan 5.4 consequences (m6, and the in-sample learned-rule
   floor of 40).
4. The audit layout (point 4) and a smoke measuring its size and test 17's rebuild time.
5. Before combine: the M4 wiring, test 15 and test 17's five checks. They are not needed for the
   shards to start, because the shards' summary is the registered one and does not read the
   licensing.
6. Re-project the budget after the step-law cells: fits about 785 + summary about 35 + truths
   about 2 + added cells, against 935, with the overrun line at 1,125 unchanged.
