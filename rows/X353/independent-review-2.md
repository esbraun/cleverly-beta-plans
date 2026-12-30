# X353 second review

**Unfinished.** The run stopped before it ended. The parts on the change and on the tool carry no verdict and no counts, the list of commands is missing, and more checks of the tool were planned.

I reviewed the repairs from `20d12fd2` to `ad1c3101` against plan rev 12 at `74d91740`. Script names below refer to [repeat](evidence-review/repeat/), unless qualified.

## Change

### What the cuts protect

For a known population and correct, unbounded mechanism, let group j have target mass μⱼ, hazard dⱼ and positive absolute coefficient cⱼ including observation weight. Its expected follower count is nμⱼ/cⱼ. For a draw this is importance sampling over history **and observed action**. For a modified policy the numerator is the induced density, including all branches reaching the action. Density ratios multiply through the visit. This identity requires overlap and representative counts. It fails if the applied ratio changes.

With independent units, no event has probability at most exp(−Σmⱼdⱼ). Except on a tail of size α/2, the hidden mean error is therefore approximately bounded by c* log(2/α)/n, where c* is the largest coefficient carrying risk. The cut there contains m carriers with coefficient sum at least mc*. Its reach uses the larger of that sum and the corresponding plug-in mass, times [1−(α/2)^(1/m)]/n. The product with m approaches the log from below. This is an approximation for many heavy units. For a common hazard the whole-cell binomial calculation is exact conditional on the count and known mass. Neither argument proves coverage conditional on seeing a flag.

For a difference the two slopes are +1 and −1. For a ratio A/B they are 1/B and −A/B², or 1/A and −1/B on log scale. `NodeLoadings.bound` uses absolute slopes, so a single affected level retains its reach to first order. That does not bound a finite ratio change near zero or the sum of several hidden errors. Overlapping levels add within unit and visit, then the code sums squares across units and, without clustering, visits. Disjoint errors can add faster than this norm.

`cell_reach` groups ties at nine significant digits and counts a unit at its first positive coefficient. Zero coefficients come last and can still carry mass. All-zero cells add nothing. The second ordering sums coefficients by cluster when multiple rows carry weight. Use the chance of any event in each independent cluster to bound each member's hazard. The same argument then requires many heavy clusters and representative totals. Folds pool rows, repeats combine variances with displacement, and replicate variance changes the sampling term. None supplies extra independent followers. Estimating a small chance too high can bury the risky rows even with cross-fitting.

### Size of the gap

`gap.py` fits a two-visit drawn plan with 5,000 rows. Half have second treatment chance .01, half .5. The plan assigns .99, first risk is .2 and 19 rare-arm survivors receive treatment. Put .10 second hazard only there. The hidden risk is .8 × .5 × .99 × .10 = .0396, and .9¹⁹ = .135 is the conditional chance of seeing no second event. Without extra truncation R is .03998. With `g_bounds=(.25,1)` R is .00146 and the **shown** interval is [.18542, .20763] for truth .2396. With .90 ratio trimming R is .00076 and the fit withholds inference. These deliberately strong bounds illustrate a real distinction between the two options. There is no universal multiplicative cap. Keep expected rare followers fixed as n grows and cap their weights among the common ones. The missed mass can stay fixed while R shrinks. The warning in `docs/technical-reference/longitudinal-tmle.md` explicitly names both options and the missed stratum. It gives no magnitude. I would include a numerical example and put the qualification alongside the positive claim.


`width.py` loaded the changed source modules from Git in memory. All 48 ordinary estimates across both algorithms and one or two folds matched both revisions bit for bit in point, variance and available endpoints. The repeated example also matched. The final cut retains the previous one-cut maximum in exact arithmetic, and the variance floor and nonnegative loadings preserve the main calculation for fixed inputs. No narrower interval against main appeared here. Against `20d12fd2` two widths fell by rounding, .19014676250307772 to .1901467625030776 for the clustered difference and .15153349745493316 to .151533497454933 for the bounded mean. This is no practical loss. This argument concerns marginal widths at fixed reference and status, without a claim for every simultaneous critical value.


### Readers and earlier findings

I found four explicit study exclusions in `tests/studies`. The multinode hazard study rejects supplemented targets, both time-varying studies use the same held-cell refusal, and survival node bounds checks both algorithms. I found no other support row using those exclusions. Hazard working models and modified policies have separate studies. I found no newly downgraded estimate whose cited evidence measured the supplemented interval. This is a check of the declared exclusions. It cannot establish how many boundary draws every other study retained.

The test in `longitudinal/estimator.py` uses the row's entire evidence set and the estimate's node record. It runs after target and width labels on the report, stored draws and unprojected estimates, including components and bootstrap support, before bands. Derived support combines parents. In `check.py` G62 kept visit 1 supported and marked visits 2–3, a new difference and a ratio experimental, also after serialization. The frame and summary agreed. In `extra.py` both G45 models downgraded the affected arm and difference while leaving the other arm supported. G63 with five folds withheld the affected estimates under `constant_node_plugin` without a supplement. Repeating that fit matched no supported row. Median estimates omit the node record, so the separate splitting classification matters. I found no supported repeated or working-model route around this rule.

`check.py` reruns the earlier finding probes in `evidence-review/build`. The old one-cut example still gives .001891 versus .018108 using the heavy cut. The equality loop found no flip in 199 cases. The tiny coefficient no longer divides by zero. Forty unequal clusters gave 33.405 effective and the documented status. Under `CLAUDE.md` Compatibility I tested only the new round trip. I called the new checks individually. Reverting the two order returns, fallback cut, norm scaling, equality calculation and support pass in memory made each corresponding check fail. See `check.out` and `extra.out`.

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

