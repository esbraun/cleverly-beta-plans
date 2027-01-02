# X436: independent review of plan rev 2 and the build

**Verdict: amend.** 0 blockers, 1 major, 3 minors. Read at cleverly-tmle `ce325945`. Checks ran on that commit merged into PR 1413's next head, which also holds X385's PR 1392. The merge has no conflict.

The build does what the plan review asked for, and it is small. The count gives the variance of the fit on the kept rows, also for the covariance matrix, ratios and the ATT. The ratio of a declared identity is exact, and the follower and overlap counts are right.

## Major 1. A policy that needs a combination nobody received gets a narrow, supported interval

The new check refuses a combination that only rows of weight 0 hold. It lets through a combination that no row holds at all. So 585 rows without (A=1, B=1) give an estimate for "both", while the same rows plus 15 of weight 0 are refused.

The fault is older than this build and is on main. Two binary components and a dose, no row with A=B=1, a policy that sets both to 1, and a true mean of .315 ([script](independent-build-review/absent_combination.py)):

| `ratio` | estimates, 5 seeds | 95% intervals | label |
| --- | --- | --- | --- |
| `classifier` | .999, 1.000, 1.000, .977, .315 | [.996, 1.000], [0, 1], [.985, 1.000], [.975, .979], [.308, .322] | supported |
| `density` | .577 to .727 | about .01 wide | experimental |

No row has the combination, so the number is the outcome model's guess. Only one of the ten intervals holds the truth apart from [0, 1]. This is the fault of X437 for a joint treatment, so this row is now S2.

Repair: refuse every combination that a policy assigns with positive probability on a row with weight, and that no eligible row with weight holds. That is two lines of `check_excluded_cells` ([proposal](independent-build-review/proposal.patch)). With it, 1,139 tests on joint policies, mixed nodes and components pass. Add to the build:

- a witness at a point fit and at a mixed node, each without the combination and with it at weight 0, and a positive control;
- the new refusal in the release note, the point reference and the user guide. State that the check covers the categorical part only, and says nothing about the dose inside a combination;
- a name that fits the wider rule, such as `check_required_cells`.

## Minors

1. **Question 1: pass the mass always.** The withheld SE of clusters is the only reading without it. Every estimate that shows an interval is restamped with the mass, and so is one withheld by the cumulative bound or for few deciding units, which a shown contrast can read. So no shown interval moves. With unequal cluster weights and the mass passed for every weighted fit, the padded fit and the fit on the kept rows agree to 2e-7 ([script](independent-build-review/withheld_cluster_se.py)). Use `data.weights if data.is_weighted else None`. The rule that fits with positive weights stay identical gives way here: the old number was wrong. Say so in the release note.
2. **Some SE readers still count every row.** They are the recalibration slopes (`validation/nuisance.py:1834,1883`), `logistic_plugin` (`estimators/ctmle.py:6553`), the tilted estimates (`sensitivity/_tilt_targeting.py:751,827`), the check of a structural model against the nonparametric fit (`longitudinal/structural.py:1836-1839,5360,5369`) and `_reported` (`inference/_projection_leverage.py:1931`). Each differs by half of 1/m at most, but the tilt at 0 should repeat the fit's SE exactly. Pass the count. Mediation and survival take no weights and need nothing.
3. **The check builds one Python tuple per row and branch.** It now runs on every joint fit. Code the combinations as integers first, and compare the distinct codes.

## Question 2

Leave a covariance across two separate fits with different counts as it is. It has no meaning that one count could repair, and nothing in a fit reads it.

## After the repair

The reviewer reads the repair commit only. No study reruns: no registered design has a combination that its policy needs and its rows lack. Confirm that with the static audit.

## Reading of the repair, `9f8da259`

**Verdict: pass.** 0 blockers, 0 majors, 1 minor. Read after merging it into PR 1413's head `5f35fa4f`, which also holds X403's PR 1408. No conflict.

- The major is repaired. The ten fits of the example are refused before any learner, for both ratios, with the combination absent or at weight 0. One row with weight is enough, and only what a policy asks for on eligible rows counts.
- Two parts go further than the proposal, and both are right. The check runs in the preflight of a point fit. At a later visit only people who can still follow the plan ask for a combination, and a policy learned inside a fold asks on its own rows only.
- The mass and the count are passed at every site of minors 1 and 2. The withheld SE of clusters agrees with the fit on the kept rows to 2e-7.
- The two changed expectations in `test_calibration_slope_rule.py` are right. The slope's SE is now the one of the rows with weight, as it already was with clusters.

**Minor.** The refusal says that a combination is missing but not which one, or which policy asks for it. The sampled refutation names both. Do the same here, for example "policy 'both' needs (A=1, B=1)". Take it along with X442, in the same pull request.

1,529 tests of the changed modules and their neighbours pass with X436 and X442 joined, with the one expected failure of X410.

## Final reading

At `d8e3f25c`, joined with X442: clear, no findings. CI then failed two tests that held the old variance factor or had no weights. Both were repaired, and the repair was read and found right.
