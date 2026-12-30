# X353 section 5a independent review

Scripts and outputs: [evidence-review/5a](evidence-review/5a/). The report calls that folder `scratch`.

**Stop · 5 blockers, 3 majors, 1 minor**

Step A can clear a cell that fails the registered rule. Use it to order replay work. Until a count is supported, keep the few-cluster label there.

## 1. Is the list complete?

**Blocker · High confidence on gate directions · `plans/rows/X353/plan.md:266–268`**. The 364 keys cover one table. They cannot establish that other registered verdicts survive. `reg.py` scanned 249 registrations. `clauses.py` matched 232 to the clause index and listed 17 exceptions, including both longitudinal floor studies. The 162 source hits include shared imports, so they are candidates. The following checks matter where a binary or event fit retains the supplement.

- The LTMLE arms of clustered-few-cluster-tmle, few-cluster-cross-fitted-ltmle, few-cluster-floor-tmle, few-cluster-floor-cross-fitted-ltmle, both arm-means studies and few-cluster-adaptive-learners also have the 1.20 control. The two floor studies compare candidate coverage gains against −0.03 per cell and −0.01 pooled, then calibration and relative length. Widening the reference can change the winner (`tests/studies/few_cluster_floor.py:898–911,1276–1297`, `tests/studies/few_cluster_floor_ltmle_properties.py:8–16`).
- Primary SE sanity ends at 1.20. Paired calibration excess can grow. Union-model and root-n SE ceilings are 10 and 1.20. Interval and clustered calibration have upper ends 1.07 for SE and 0.98 for coverage. Check reported efficiency, shrunken and noise controls, joint coverage and the pointwise control below 0.95. Power must clear 0.80. Ordinary type-I rejection ceilings can only improve on fixed draws. See `tests/studies/evidence/performance.py:196–234`, `comparison.py:266–292` and `property_verdicts.py:166,445–490,972–979,1483–1510,2106–2117` in that directory. For example, canonical-ltmle-competing reads the fitted SE and declares power (`tests/studies/ltmle_competing_properties.py:372,498,529`).
- Check cumulative-bound-rate's 1.07 ceiling, old-arm ratio below 0.955 and paired comparisons, cumulative-bound-omission's clipped and shown coverage differences, option-stopping-ltmle's residual control and in-sample-design-width-longitudinal's 0.80/0.95 ceilings (`tests/studies/cumulative_bound_rate.py:49–65,184`, `cumulative_bound_omission.py:570–595`, `option_stopping_ltmle_properties.py:9–23`, `in_sample_design_width_longitudinal_properties.py:68–70`). The inverse-weight false alarms read separate diagnostics.

`boundary.py` confirms reach. In 100 boundary-node-ltmle primary draws, 47 always, 9 never and 53 contrast SEs increased. Ratios of means were 1.312, 1.022 and 1.252. Property width is descriptive. The new thin-node-supplement width cut of 2.0 is outside the 249 registrations at this revision (`tests/studies/thin_node_supplement.py:516–525`). The primary never SE leg has no width exemption (`tests/studies/boundary_node_ltmle.py:123–150`). I found no proof of an actual verdict flip there. Record a reach check per gate and replay exposed rows. Exclude readers that reject flagged draws, as verified at `tests/studies/canonical_hazard_multinode.py:488–493`.

**Minor · High confidence · `plans/rows/X353/plan.md:268,296`**. `count.py` matches all 448 keys after three overrides. The 364 below 40 span **28** designs. Both k3_l3_censored_competing and k3_l3_censored_survival are all 40. Of 3,721 configurations, 3,664 feed eligible gates, zero missing and 57 extra. Say 28 of 30 and filter pooling to eligible gates.

**Major · High confidence · `plans/rows/X353/plan.md:264`**. `audit.py` maps adverse vs never to `rule_contrast`, floor **13**, via `tests/studies/few_cluster_longitudinal_designs.py:373–403`. The 11 belongs to `contrast_static`. At 11 the deciding bound at 3,000 is 1.195018 and the descriptive end at 8,000 is 1.1195. Retain the example as below-floor sensitivity. It does not demonstrate a shipped floor moving.

## 2. Can A settle a B failure?

**Blocker · High confidence · `plans/rows/X353/plan.md:270–275`**. Yes. In `rare.py`, errors alternate ±0.05, former SEs are 0.0585 ±1%, and the last two draws of each 200 have fivefold SEs. Coverage stays perfect. The former rule passes at 1,000 with upper bound 1.170854. The first 100 paired changes and their delta SE are zero. Zero flags gives p_U = 0.073192. Even a = 1.12 gives **1.181138**. Pooling one flagged mass with 40 equal former-SE masses at 1.02 gives only 1.117073. Registered `decide` returns open four times then **fail at 8,000**, C2 point 1.217192 and end 1.230893.

The exact multiplier is 1 + w(a_cell − 1), with w the flagged share of **former SE mass on shown draws**. Even with correct a_cell = 2, 1% flags with tenfold former SE give 1.09174 against 1.07319. Borrowing across counts, families, designs or kinds provides no upper bound. The paired log delta SE is sd(new/mean(new) − old/mean(old))/√n. At 3.29 the normal tail is 0.00050094, with no finite-sample guarantee. Even using the exact multiplier 1.0404 in a second construction gives 1.192128 against a failing 1.204592. C2's spread and covariance terms change (`tests/studies/few_cluster_moments.py:271–299`).

With 80 flags uniformly placed in 8,000, the probability of seeing none is 36.37%. In the constructed stream, randomizing one repeated adjacent pair uniformly among 100 pairs gives a 50% screen miss and a registered failure for either parity. Ten independent such cells give 99.90% chance of at least one miss. Across 68,552 controls even a valid 0.0005 per-cell error would imply 34.28 expected errors at equality. Actual misses are unknown. Cells share draws.

The fresh probe and nine inspected prefixes, including 1.12, establish neither a maximum nor independent validation. Splitting the keys changes none of this. The smallest fix tested was direct evaluation through the registered looks. Replay every exposed cell lacking a deterministic certificate or label through its highest unchecked count.

## 3. What else changes?

**Blocker · High confidence · `plans/rows/X353/plan.md:275,290`**. C1's point falls on fixed pairs but its upper end can rise. In `rare.py` IID SE is approximately 0.79999 times former SE. Multiply only draw 199's cluster SE by 1.2. Former C1 passes at 1,000 with 0.799999841. New C1 ends are 0.800456 at 1,000 and 0.800022 at 8,000, failing the strict 0.80 cut. C2 ends at 1.000260. Kurtosis rises from 1 to 96.45 at 1,000 and stays above 20. Evaluate both arms with `decide`, including heavy tails and lost-draw imputation. Of the eligible controls, 7,094 have losses and 8,378 have withheld draws. Use the registered shown sets (`tests/studies/few_cluster_moments.py:114–134`) and `decide` at `tests/studies/few_cluster_sequential.py:404–436`.

**Blocker · High confidence · `plans/rows/X353/plan.md:270,286`**. The pilot licence uses the worst paired point ratio over counts and mechanisms, cut 0.70. I recomputed `gates_table` with hypothetical 1% larger cluster SEs, holding hits and shape fixed. `pilot.py` adds 24 eligible licences in k3_l2_censored_survival and 48 in k3_l2_censored_competing. In k2_l2_censored_end, 76 gate memberships and four deferrals change. These are sensitivity results. Rerun the scaled pilot and triggered steps before resolving cells. Heavy flags and coverage-based deferral can also change (`tests/studies/few_cluster_longitudinal_pilot.py:78–99,237–245,271–301,314–379`).

**No finding** on fixed-fit point estimates, regimen selection, IID influence SE or cluster df. Adverse removal reads lost plus withheld. The primary is already at its first candidate, 10. The unseen-history check retains decision variance. Later looks can still change bias, loss and coverage verdicts.

## 4. Does B reproduce the rule?

**Blocker · High confidence · `plans/rows/X353/plan.md:275,286–288`**. No bitwise match. `replay.py` substituted decision loadings for cross-fitted known, k2_l3_none_competing, equal40, 7 clusters, property draws 0–99. All 5,788 audit keys matched. Estimates differed in 4,110, former SEs in 4,066 and IID SEs in 3,450. Maximum absolute differences were 0.0808755, 0.0315448 and 0.0186092. Among the 400 stochastic means at their floor, differences reached 0.0001961 in point and 0.0001148 in SE. The run records another commit and NumPy 2.5.4 (`tests/canonical/few_cluster_longitudinal_designs/property-run.json:2,24–28`). I did not isolate the cause. Require an audit match before reusing old summaries. Otherwise measure directly on the release build.

**No finding** on the registered replay machinery. Replaying stored moments and losses reproduced all 112 look decisions through 2,000, with 19 C2 bounds differing by at most 4.45e−16. Reds at 9 or higher covered all 45 open cells. For k3_l2_censored_end at 14, resolution extended 5,000 to 8,000 and matched all 39 look decisions. Use the same property or property-step seeds from zero, looks 1,000/2,000/3,000/5,000/8,000 and newly unresolved cells. `audit.py` found 51,824 different deciding and terminal looks. A 1.01 multiplier clears the terminal end but crosses the deciding end in 132 cells, 57 shared. Those crossings warrant further looks.

## 5. How does a floor rise?

**No finding** on routing. `routes.py` reproduced 16/16 design floors. Reds at {11}, {11,20}, {20,30} and {39} gave 12, 30, 39 and 40. Use the next ladder count above the maximum red and merge by maximum with shipped values. Emit one override per key. Dictionary replacement alone is last-write-wins (`tests/studies/few_cluster_floor.py:2125–2134`, `src/cleverly/_inference_status.py:789–803`).

**Major · High confidence, conditional on a raise · `src/cleverly/_inference_status.py:450–465`**. For k1_l2_none_end the never intercept also ties log and logit to the always/never mean in both families. In `inherit.py` a hypothetical cross-fitted raise changed (mean, log, logit) from (5,8,8) to (30,8,8). Resolving raises before inheritance gave (30,30,30). Apply this special minimum to all links. The known identity issue is excluded.

## 6. Between merges

The successor rule covers every marked count. It cannot protect a false clearance. Place either constructed failure at 39 in a shared entry with no other alert and 39 stays unlabelled. There are 39,954 shared and 28,598 static controls.

**Major · High confidence · `src/cleverly/longitudinal/estimator.py:6429,6482–6488`, `plans/rows/X353/plan.md:284`**. Full-plan kinds can give identical early contrasts different floors. `routes.py` found exact agreement for both causes on 100/100 paired draws each. In `alias.py` at 20 clusters, k2_l3_none_competing, estimated cross-fit, death at t=1, always and rule vs never both give −0.03493961, SE 0.08956019, df 18. Always reads floor 10 and `influence_curve`. Rule reads 30 and `few_cluster_estimand_plugin`. Both start at the top level. Check equivalent prefixes and carry the affected horizon's restriction across them, or limit the guarantee to keys. This shows unequal labels without proving a static failure. Post-fit derived contrasts already use 40 (`src/cleverly/inference/results.py:351–396`). No separate df dependency emerged.

## 7. Stop at 40?

**No finding** on a stop for an unexplained lower-end failure. For width alone, ship 40 for either group and record why. A red at 39 means no passing suffix below 40, even if earlier counts passed. The label preserves the interval (`src/cleverly/inference/cluster.py:2283–2294`). Stopping only static entries is a release preference. My stop verdict concerns unsupported clearances.

## 8. X385

**No finding on the proposed order, conditional on rebasing.** `inherit.py` confirms 95 rule, 92 stochastic and 94 coefficient entries. X353 ships its own static measurements and conservative shared labels first. Recompute the intersection against X385's reviewed list. Measure selected shared keys once on both changes, retain protection for dropped keys and reassess newly affected keys. A provisional label changes no fitted SE or df. No intermediate estimator is needed.

Under `plans/rows/X385/plan.md:246–249` rev 4, only X385's provisional 40 is replaced before taking maxima. A shipped X353 precautionary 40 and a new reading of 12 still give 40. Explicitly authorize replacement of that precaution too if recovery is intended. Preserve measured raises separately.

## Limits and commands

I checked candidate gates and selected paths. I could not certify every historical flag or verdict. Sparse files include primary and property replicates for lmtp_ltmle_competing, cumulative_bound_rate and cumulative_bound_omission, and pilot and replicate files for few_cluster_floor_ltmle and few_cluster_arm_means_ltmle. No full refit to 8,000, test suite or registered study was run. The available floor probe implements A only.

- Used `git rev-parse HEAD`, `git diff 3e2fe8ff HEAD`, `git ls-files -t`, `git show codex/x385-plan-4:rows/X385/plan.md`, `git status --short`, `rg`, `Get-Content`, `Select-String` and `Import-Csv`.
- From the library root, ran `python ../scratch/<name>.py` with the supplied interpreter, bytecode disabled, one numerical thread and source then repository first on PYTHONPATH, followed by `plans/rows/X353/probes/floors`. Scripts were `info`, `reg`, `clauses`, `count`, `audit`, `boundary`, `rare`, `near`, `pilot`, `replay`, `routes`, `alias` and `inherit`. Outputs are in `scratch/`, including `gates.txt`, `clauses.tsv` and `.out` files. Both worktrees remained clean.
