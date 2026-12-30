# X334: what the new interval does to the registered studies

Read at `d68f6ab2`, 2026-12-29. All 85 studies with a contrast that could change are scanned, 20 draws for each listed group.

## Result

**Blocker, in the rule.** The added variance is much too large at registered laws where the interval without it is right. In `hazard-time-varying-multinode` the calibration cells turn red, and its rows G63.multinode are `supported`. Plan section 2a.4: a confirmed red verdict at a `supported` row stops the merge.

First 200 replicates of three calibration cells, 2,000 rows, three nodes, risk at the last visit about .54 under the rule and .86 under "never" ([contrast_probe.py](evidence/contrast_probe.py)):

| cell | SE over SD, nothing added | SE over SD, new rule | limit | coverage, normal interval on the curve | coverage, new rule | draws with an added part |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `multinode_rule` | 1.00 | 1.44 | 1.07 | .94 | .99 | 99.5% |
| `multinode_policy` | .99 | 1.27 | 1.07 | .96 | .99 | 95% |
| `crossfit_policy` | .96 | 1.24 | 1.07 | .94 | .99 | 97% |

The Monte Carlo error of the mean factor (1.46, 1.31 and 1.32) is .02, so more replicates cannot save the verdict. The interval is not wrong in coverage. It is about 1.3 to 1.5 times as long as it should be. The code does what plan rev 15 says.

Two primary rows of the same study are over their limit of 1.20 too on 20 replicates: `rule vs never` at t = 3 with a factor of 1.41 and `policy vs never` at t = 3 with 1.30. The factor falls slowly with the sample: 1.14 at 8,000 rows for `multinode_policy`.

## Which part causes it

The added part with one piece of the rule left out, first 40 replicates ([ablate_added.py](evidence/ablate_added.py)). The figure is the mean of the new SE over the SE of the curve.

| left out | `multinode_rule` | `multinode_policy` |
| --- | ---: | ---: |
| nothing | 1.51 | 1.34 |
| the cuts over full weights | 1.16 | 1.04 |
| the sum of the nodes as SEs (summed as variances) | 1.24 | 1.20 |
| both of these | 1.10 | 1.02 |
| the cuts by prediction | 1.50 | 1.34 |
| the cuts in which every follower has the event | 1.00 | 1.00 |

With a risk of .86, the 3 to 11 followers with the largest full weights often all have the event by chance. The rule then reads a hidden part at the exact limit for m rows, on the largest weights of the sample. With three nodes, two levels and two signs there are many such cuts, the largest counts, and the nodes add as SEs. A rare outcome is the mirror case: a high risk of no event.

This is not a proposal to drop a piece. The cuts over full weights and the sum as SEs each repaired a coverage failure (plan section 2a.3, and the cell `two_stochastic`). A repair must keep those.

## Why no earlier check saw it

- The searches of the plan looked for coverage under .93. They had no limit on length at a law without a hidden part.
- The length cells of the new study have one node (`hidden_side`, `two_ways`). `policy_pair` has two nodes and a rare outcome.
- The audit of plan section 5 found the cells that can turn, and left the reading to the refits.

## The other registered studies

428 groups in 32 studies take the new rule. [registered-margins.csv](evidence/registered-margins.csv) gives, for each, the mean factor (new SE over the curve's SE) that turns its verdict and the factor on 20 draws ([contrast_margins.py](evidence/contrast_margins.py)). `covered` is held fixed there, so the file reads the gates on the SE only.

| study | contrast | factor | turns at | reading |
| --- | --- | ---: | ---: | --- |
| `hazard-time-varying-multinode` | three calibration cells and two primary rows at t = 3 | 1.30 to 1.49 | 1.05 to 1.19 | red, 200 draws for the calibration cells |
| `mtp-policy-variance` | `pricing_ltmle_tau5`, policy-weighted variance | 1.57 | 1.15 | red on 20 draws. On 100 draws the SE over the SD is about 1.4 |
| `mtp-policy-variance` | `pricing_sdr_tau5` | 1.31 | 1.15 | likely red. On 100 draws the SE over the SD is about 1.46 |
| `mtp-policy-variance` | `boundaries_ltmle_p4` | 1.18 | 1.20 | open |
| `mtp-pricing` | `price_down vs natural_prices`, five nodes, both estimators | 1.37 | 1.22 | likely over its limit. The committed row is red for other reasons |
| `long-horizon-categorical-ltmle`, `long-horizon-sdr` | `mix vs mixlast` at k = 5, in sample and cross-fitted | 1.15 | 1.10 to 1.17 | open |
| `long-horizon-sdr` | `respond vs low` at k = 5 | 1.09 | 1.13 | open |
| `vector-mtp` | `longitudinal_vector_classifier` | 1.02 | 1.075 | open |
| `hazard-mtp` | `gaussian_classifier` at t = 1 | 1.09 | 1.16 | stands, 200 draws (error .007) |

**Correction, 2026-12-29 (plan rev 16).** The factors of `mtp-policy-variance` divide by the SE of the curve. Its `option` rows report the policy-weighted SE, which is larger already, so the factors hold both. Against the reported SE without the added part, on 250 pilot fits each, the factor of `pricing_ltmle_tau5` is 1.30 and that of `pricing_sdr_tau5` 1.29. Both are still red under rev 15 (limit 1.15). `boundaries_ltmle_p4` is hardly moved by the added part, which is 0 in 85% of its draws.

Every red or open case but the last has several treatment nodes. At one node no verdict on the SE turns, and most groups have a factor of 1.00. The full refits of `canonical-ltmle`, `canonical-ltmle-crossfit` and `deterministic-regimes` moved no verdict. The coverage gates of the other groups are not refitted yet.

A full refit of every listed group would take about 157 core-hours for the first 12 studies. Only a draw that misses under the normal interval can change a coverage verdict, because the new interval contains it. So after a repair: refit those draws for the coverage gates, and use the factor of a prefix of the draws for the gates on the SE.

## What the simplest safe forms would cost

No new search was run. The figures come from the 4,000 committed draws of each cell of `correlated-contrast-interval`, the scan, and the refitted draws above ([simple_forms.py](evidence/simple_forms.py), [simple_forms_probe.py](evidence/simple_forms_probe.py)). A fit is **flagged** when its factor is over a limit F.

**The factor finds the fits that fail.** With nothing added, the fits that are not flagged cover well in every cell that has some, and the misses sit in the flagged ones. Coverage of the interval with nothing added:

| cell | all fits | not flagged, F = 1.2 | not flagged, F = 1.4 | flagged, F = 1.4 |
| --- | ---: | ---: | ---: | ---: |
| `empty_side` | .485 | .999 | .999 | 52% of fits |
| `hidden_side` | .837 | .998 | .998 | 17% |
| `two_parts` | .849 | .990 | .990 | 54% |
| `tied_parts` | .755 | .993 | .994 | 72% |
| `two_stochastic` (two nodes) | .688 | 1.000 (.2% of fits) | 1.000 (.9%) | 99% |
| `policy_pair` (two nodes) | .952 | .954 | .953 | .4% |
| `multinode_rule`, 200 draws | .940 | .957 | .979 | 53% |
| `multinode_policy`, 200 draws | .965 | .988 | .979 | 29% |
| `crossfit_policy`, 200 draws | .955 | .958 | .971 | 30% |
| `pricing_ltmle_tau5`, 100 draws | .900 | .964 | .978 | 55% |

At F = 1.4 the flagged fits of the last four cover .84 to .93 with nothing added, so the flag is not noise there either.

| form | coverage | cost |
| --- | --- | --- |
| A. One node: the rule as built. Several nodes: add nothing unless the fit is flagged. A flagged fit keeps the added variance and reads `experimental` | every fit that reads `supported` keeps the coverage in the table | at F = 1.4 the scan flags 19% of the fits of `hazard-time-varying-multinode`, 7% of `mtp-pricing`, 5% of `mtp-policy-variance` and about 1% or less elsewhere. At its worst cell half of the fits. Flagged intervals stay too long |
| B. As A, but a flagged fit adds nothing | flagged fits show an interval that can cover almost never (`empty_side` type laws at a node) | the registered verdicts on the SE stand as they are |
| C. As A, but a flagged fit shows no interval | as A | no interval in up to half of the fits of an ordinary law with three visits |
| D. Several nodes: add nothing, and every policy contrast that shares rows reads `experimental` | no claim | takes `supported` from the policy contrasts of every study with several nodes, most of which are calibrated |
| E. A sharper bound for several nodes | unknown | a new search, its challenge and a build, after nine review passes on the present form |

The table of flagged fits above, at 1.2 and 1.4, is no test: F was then set and tested on other laws, and the test failed on two of four clauses ([plan](plan.md#how-the-limit-of-the-flag-was-set-and-tested)).

**Eric chose A on 2026-12-29, as recommended.** It keeps what the searches support at one node, makes no claim where the check fires, and its ingredients are built. A sharper bound can follow as its own row. Its limits:

- F was looked at on the draws above. It must be fixed on the several-node laws of plan section 2a.3 before the build, and tested on fresh draws. Between 1 and F nothing is added, which those searches did not read.
- A registered cell that reads the SE of every fit still turns red, since flagged fits are wide: 1.12 to 1.34 against 1.07 at F = 1.4. The claim is then about fits that read `supported`. `hazard-time-varying-multinode` and `mtp-policy-variance` must be declared again with that reading, before their run and with fresh seeds. The present results may not be read again in a way that passes.
- The label then depends on the outcomes. Coverage among the fits that read `supported` is the claim to test.

## What a repair must show

1. The three cells above back in the band of .93 to 1.07, and the primary rows under 1.20. For form A this holds among the fits that read `supported`.
2. Every law of the searches in section 2a.3 and all 15 cells of `correlated-contrast-interval` as good as now. The seven floor cells are the ones at risk.
3. A length limit, or for form A a limit on the share of flagged fits, at laws without a hidden part, with several nodes and with a high and a low risk. It belongs in the plan's search and as a cell of the study.
4. `correlated-contrast-interval` runs again, since its result would describe a rule that no longer ships. Its run at `d68f6ab2` passed all 15 cells and the four primary gates. It is registered on the branch of this thread, not in PR 1361.
