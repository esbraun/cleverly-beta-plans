# X353 second review

**Partly unfinished.** The parts on the study and on the change are complete. The run that read the tool stopped before it ended, so the part on the tool carries no verdict and no counts, and more checks of the tool were planned. The part on the change comes from a later run.

I reviewed the repairs from `20d12fd2` to `ad1c3101` against plan rev 12 at `74d91740`. Script names below refer to [repeat](evidence-review/repeat/), unless qualified.

## Change

**Yes, merge once the tool part is settled.** For the change alone I count **0 blockers, 0 majors and 2 minors**, both in the wording of the limits. I reviewed `20d12fd2..ad1c3101` outside `tests/studies/` against plan rev 12, section 2, and compared with main at `fcae02df`. No paired marginal interval that covered on main missed after repair. The price is width.

### What the cuts protect

**Clever-weight order — no finding.** Consider one event-free cell with the rest known. Group by history and observed action. Under overlap and true, unaltered ratios, a group of target mass μⱼ and common absolute coefficient cⱼ > 0 expects nμⱼ/cⱼ followers. Include observation weight, multiply treatment and retention ratios through the visit and sum all policy branches reaching the action.

Given independent followers with counts mⱼ and hazards dⱼ, the probability of no event is at most exp(−Σmⱼdⱼ). With representative counts, hidden risk Σμⱼdⱼ exceeding C log(2/α)/n therefore makes no event approximately an α/2 tail or rarer. Here C is the largest coefficient carrying risk. Its cut includes m carriers summing to at least mC before rounding. Reach R maximizes the larger of coefficient and plug-in mass sums times h(m)/n, with h(m) = 1 − (α/2)^(1/m). At α = .05, m h(m) reaches 71%, 91% and 98% of log 40 at 5, 20 and 100 units. **Many units at least as heavy as C matter.** A common hazard gives the exact binomial zero-event limit at fixed positive count. Neither result guarantees coverage conditional on a flag.

In `audit.py`, 100 of 10,000 rows hold half the mass and all the risk. No event occurs with probability .133 and hides .010. The single cut gives R = .000369 and normal half-width .001891. The new cut gives .018108 for both. A continuous-dose shift also used the fallback order.

`cell_reach` groups ties at nine significant digits and counts each unit at its first nonzero coefficient. Zero coefficients come last in the fallback. Multiple carriers per cluster trigger cuts by cluster totals too. Any member’s hazard is at most the cluster’s probability of any event. The approximation needs many heavy independent clusters. `NodeLoadings.bound` adds contributions using absolute slopes within unit and visit, then sums squares, combining visits before squaring for clusters. Difference slopes are +1 and −1, log risk ratio slopes 1/A and −1/B. This is first-order protection for one contribution. Several errors can add faster than this norm.

### Ordinary fits and main

`ordinary.py` drew 40 panels per size at 500, 2,000 and 5,000 rows, seeds 35300–35339. Treatment chances were .10 then .02 for W = 1 and .10 otherwise, with W fair binary. The plan draws with probabilities .50 and .90. First risk was .20 and second hazard W × A₂ × (.01 + .17 A₁). The hidden increment is .0342 and truth .2342. Outcomes were sampled without forcing or selecting flags. There were 36, 28 and 16 event-free second visits respectively.

The table covers those 80 flags per setting (`summarize.out`). Short means R below .0342. Hits count only shown 95% intervals. The gap is the largest distance from truth to a shown interval, in risk units. Auto uses the default cumulative lower bound .01, .01 or .008302. Low uses .0001 for comparison. The library refuses to clip a declared probability, so the known mechanism uses the low bound.

| Mechanism and bound | Short | Shown | Hits main → repair | Max gap main → repair |
| --- | ---: | ---: | ---: | ---: |
| Known, low | 0 | 75 | 48 → 74 | .0414 → .0072 |
| Logistic, low | 0 | 75 | 49 → 75 | .0413 → 0 |
| Logistic, auto | 13 | 75 | 45 → 71 | .0512 → .0170 |
| Tree, low | 9 | 75 | 48 → 73 | .0783 → .0167 |
| Tree, auto | 23 | 59 | 46 → 56 | .0783 → .0063 |
| Two-fold tree, auto | 0 | 55 | 54 → 55 | .0374 → 0 |
| Tree, auto and .90 trim | 80 | 0 | — | — |

**Estimated mechanism — no finding.** The in-sample tree (minimum leaf 25, one noise covariate) on flagged panels overestimated the .002 treatment path probability for 87 of 92 doubly treated W = 1 survivors. At default bounds 59 ranked behind at least one zero-risk row, versus 11 with two folds. Even at the low bound, R fell short nine times versus zero with known probabilities. At defaults the largest tree deficit in R was .0137. Seven of 23 short cases showed intervals and all seven covered. The three misses had R above .0342. First-visit error matters too. At 2,000 rows, seed 35304, the tree fitted .0128 for the lone such survivor. R was .04175 but the estimate was .1750 and the upper endpoint .22787. Neither default tree showed a flagged interval at 5,000. This is a documented limitation of fitted weights. These small paired checks cannot estimate general coverage.

**Clipping and trimming — minor.** In `gap.py` 5,000 rows have second treatment chances .01 or .50 in equal groups. The plan draws with .50 then .99. The script forces no second event. Under a .10 hazard only for treated survivors in the rare half, the hidden increment is .8 × .5 × .99 × .10 = .0396. Given 19 such followers, the chance of no event is .9¹⁹ = .135. Even auto clips all 19 cumulative chances. It gives R = .03998 and [.15809, .24108] for truth .2396, versus [.18508, .20800] on main. With `g_bounds=(.25, 1)`, R = .00146 and the shown experimental interval is [.18542, .20763], versus [.18549, .20756] on main. A .90 trim gives R = .00076 and withholds inference.

On the ordinary 5,000-row panels auto clipped all 45 doubly treated W = 1 survivors across 16 logistic flags. Median R fell from .09492 at the low bound to .03166, and four hits became misses. All 120 fits with trimming withheld intervals. The warning in `docs/technical-reference/longitudinal-tmle.md` names both options, but the earlier claim that the error is at most R is too broad. The **smallest fix** is to state there that the unlike-hazard approximation needs many heavy units and weights unreduced by clipping or trimming. Auto can clip cumulative probabilities.

**Paired comparison.** All 840 pairs were experimental. Each of the 556 shown intervals contained its counterpart on main. Of these, 414 widened and hits rose from 372 to 486. Points and statuses matched. The same totals held against `20d12fd2`. Among the 189 shown flags with auto and no trim, hits rose from 145 to 182 and the median width ratio to main was 1.90, with a maximum of 3.94. Only 9 of 22 shown unflagged intervals there covered on either revision. Settings reuse draws.

### Other routes and earlier findings

**Working model — minor.** In `routes353.py` (seed 353), only path 111 had no event at visit 3, with 131 observed survivors. All four logit coefficients over eight paths remained supported under `G62.msm`, with identical intervals on main and the repair. The shared G62 limits in `src/cleverly/_support_families/_hazard.py` say an estimate reading such a path is experimental. Working models take no supplement. All four coefficients pass the node and status screen in `canonical_hazard_multinode.refuse_held_cells`. The four losses in `tests/canonical/hazard_multinode/property-failures.csv` concern policy risks. The **smallest fix** is to restrict the shared sentence to supplemented estimates and make the same distinction in the plan’s label rule. I found no basis here to downgrade these coefficients.

**Replicate and zero weights — no finding.** At seed 35300 with 2,000 rows, 40 bootstrap weight columns gave linearized variance .00022483. Adding .00060969 once reproduced .00083452. Enumerating cuts gave .04840 versus .00174 for the whole cell. In the zero-weight fit two survivors had zero observation weight and 810 more had mass but zero coefficient. Only 797 counted and R = .04116. Both intervals widened against main. In `audit.py` all-zero loadings added nothing and one coefficient of 1e−180 retained .195 without division by zero.

Before bands, `src/cleverly/longitudinal/estimator.py` downgrades supplemented estimates when the row’s evidence is a subset of `hazard-multinode`, `hazard-time-varying`, `hazard-time-varying-multinode` and `survival-node-bounds`. It visits stored draws, unprojected estimates, components and bootstrap support. In `audit.py` G62 visit 1 stayed supported. Visits 2–3, a new difference and a ratio were experimental, also after reloading. The earlier `extra.out` shows both G45 algorithms marked the affected arm and difference experimental and kept the other arm supported. G63 with later covariates withheld the affected intervals without a supplement. Repeated fits are outside the supplement by construction. `check.out` records failures under six mutations (two iterated orders, fallback, scaling, equality and labels) and `unmeasured_estimand_plugin` at 33.405 effective clusters out of 40. For the ordinary analytic variance, the fresh equality check found zero flips in 199 cases versus one by subtraction.

`width.py` matched both baselines bit for bit on points, variances and available endpoints for 48 ordinary and 12 repeated estimates. Its bounded example fixes the second action. Two widths fell by less than 2 × 10⁻¹⁶ against `20d12fd2`, none against main. In exact arithmetic the final cut retains the old whole-cell option and the capped variance factor preserves main’s floor at fixed inputs. This does not establish nesting for simultaneous bands.

### Commands and limits

From the workspace root in PowerShell, `replay.ps1` sets the import paths and disables bytecode. It streams changed source modules from Git for the older revisions. Outputs are beside the scripts in [repeat](evidence-review/repeat/).

```powershell
$e = "plans/rows/X353/evidence-review/repeat"
git -C tmle diff 20d12fd2..ad1c3101 -- . ':!tests/studies/'
git -C tmle ls-files -t tests/canonical
foreach ($r in "20d12fd2","fcae02df","head") {
    & $e/replay.ps1 ordinary $r 40
    & $e/replay.ps1 width $r
}
foreach ($r in "fcae02df","head") { & $e/replay.ps1 examples $r }
& $e/replay.ps1 summarize
& $e/replay.ps1 audit
Push-Location plans
../env/Scripts/python.exe tools/plans_check.py
Pop-Location
```

The plans check finished with zero errors and five warnings for missing archive commits. I ran no suite or registered study. `git ls-files -t` marks `replicates.parquet` and `property-replicates.parquet` absent (`S`) under `tests/canonical/` for `hazard_multinode`, both `hazard_time_varying` designs and `survival_node_bounds`. Some pilot archives and failure witnesses are absent too. I could check the exclusions and small tables, but could not recount retained boundary draws or independently reconstruct their coverage.

## Study

### Status and earlier findings

At seed 150 the three unseen indicators were 0, 1, 1 and the gate passed. Removing the package check gave 0, 0, 0 and failed. The reader uses the level fit's shift and an independently reconstructed binomial contribution, with the other status restored before precedence. This tests omission of the decision given the shift, not omission of the shift computation itself. Reading the estimate's own missing record again defeated the new test.

The former paired lower limit still fails its standalone example. The repaired table gives an observed difference and a one-sided exact test conditional on discordances. Eight gains and no losses give 1/256, seven and a loss give 9/256. The status shares and true-hazard variance arm are reconstructible. The latter substitutes the law's conditional variance only for held residuals. Mutating the test probability, hazard, status table and lost denominator separately broke the four new checks. The old `power.py` and `size.py` assume 1,000 pilot draws and fail on the new counts. I recalculated from the CSV.


### Minor — Three of eleven losses had a treated person

`lost.py` regenerated just the first-visit pilot assignments and censoring. Eight `rare_zero` samples have no treated person. Keys 466, 1680 and 1871 each have one, censored before the outcome. All three fits raise `LongitudinalError`. The relevant probability is (1−.003 × .97)²⁰⁰⁰ = .00294253, or **5.89** expected losses, with probability .03782 of at least 11. I would correct the explanation in section 3 and distinguish the two predictions.

For this cause alone, P(Binomial(2400, .00294253) ≤ 24) = .999999882. Other failures remain possible. **.96 is right for the stated pilot prediction** treating total loss probability as unknown, with a Jeffreys prior. It is neither the known-law probability nor the plug-in prediction (.99764). The three weakest property gates by this calculation are all loss allowances.

| Cell | Pilot losses | Run limit | Exact beta-binomial chance |
| --- | ---: | ---: | ---: |
| rare_zero | 11 | 24 | .960592 |
| rare_high | 6 | 24 | .998561 |
| rare | 6 | 40 | .999285 |

`chance.py` simulated 100,000 count experiments per gated cell, drawing losses, flagged survivors, hits, then gains and reversals conditional on those hits, sharing the pair counts across tests. I used binomial quantiles for coverage and controls, the conditional tail for gain, and a log-normal width approximation with the mean-error fill's effect on the denominator. The weakest control was `rare_mid` binomial at .99995. Primary loss and coverage together gave .99982. Its pilot risk bias .0128 and SE ratio .9913 are well inside .25 and [.8, 1.2]. The joint planning estimate rounds to .96. The original sizing code resamples discordances between gates and approximates width inflation, so the last digits are not joint guarantees. The aggregate pilot test also passes when losses are suppressed. The separate loss mutation test catches that omission.

### Streams and scope

`x353-pilot` extends the previous 1,000 keys per cell to 2,000 on the same stream. It is not a new independent pilot. All 24,000 pilot seeds were distinct and disjoint from 32,320 distinct primary, property and budget-10 smoke seeds. No declared sample was generated. The first-visit loss counts match the CSV for all five rare cells.

In `unequal`, `swapped`, `static_late`, `static` and `wrong_treatment_model` the untreated hazard is constant across W and treated hazards differ. The fitted additive logit has rank three where the four cells need an interaction. The last design also omits W from treatment. Only the first three have gates. They can establish empirical coverage among shown flagged draws under these laws with the specified loss penalty, comparative gain and control failures, and overall shown width where gated. They cannot establish correct outcome specification, isolate a mechanism effect or validate general heterogeneous-hazard coverage. The two reported designs supply no pass criterion.

**Study verdict — May start. 0 blockers, 0 majors, 1 minor.**

## Tool


### Major — A later block can decide an earlier look

`probes/floors/measure_six.py:315–333` trusts `key_differences` to reconcile IDs. It reconciles them once at the end of each fit. The study locks the first deciding look. In `faults.py` another cell keeps the fit running after the in-sample known-mechanism contrast at 12 clusters has failed. Swap blocks 2 and 3 of that contrast, replay and seal the resulting record. No aggregate count, ID sum or squared ID sum changes. The 2,000 look now includes draws 2,000–2,999 in place of 1,000–1,999. The tool accepts the pass. With other required contrasts passing, this leaves 6 where the registered order gives 40.

`faults.out` gives the coverage lower ends .42164 and .94021 at 2,000. The original locks fail at 3,000 and the swapped record locks pass at 2,000. The trial fix reconciles kept IDs at each cumulative look and rejects the swap. For real keys subtract lost IDs below each look and check every cell through its fit's stopping count. A simple edit after sealing already fails. This fault concerns wrong block assignment before sealing or a resealed copy.

### Major — A resumed pilot can acquire the wrong stream

In `_pilot_key`, a finished directory without a seal enters `run_shard`. Its existing `done` branch checks bounds and skips generation. The wrapper then stamps those files as the requested stream. Scaled and step pilots use the same underlying key names. In `faults.py` the step stamp was refused, then removing only the seal let the same copy through as scaled. The draw routine was disabled. Output was `unsealed step relabelled scaled 24 paired ratio 0.9898947226992777` versus .54994. This can remove a fresh licence when the committed pilot does not require it. I tried requiring the original seal whenever `done` exists. That refused the copy. Regenerating an unsealed key from clean scratch would also allow recovery.

