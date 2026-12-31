# X413: check of the independent plan review

The session that wrote the plan ran the report's scripts and probes of its own. The review comes in three parts.

## Part 1: ties of the score assessment ([report](independent-plan-review-ties.md))

| finding | verdict | what the check found | change in rev 2 |
| --- | --- | --- | --- |
| `tied_edge` is a real gap, and today's flag misses it | confirmed, major | The script gives the report's numbers: the interval covers 0.935, the band 0.908, and the flag fires in 311 of 40,000 samples. My probe adds that the worst place is beside the edge and not on it: with the block's edge 2 standard errors from the cut, the interval covers 0.891 and today's flag fires in 0.6% ([results](evidence/ties/results.txt)) | The caution fires when the edge of a tied block is within two standard errors of the cut, `sqrt(q(1−q)/n)`. It fires in 95% of samples at the edge and 2% at four standard errors. Where silence is not rare, coverage is 0.94 or more |
| `atoms` is no gap | confirmed | The steps hold: the block average is the conditional mean over random tie breaks, so the remainder shrinks under it, and the kernel's projection on the ranked row is zero. The proof covers equal weights. The areas cover 0.94 to 0.96 on three scores with atoms, also with unequal weights | `atoms` leaves `experimental` and prints nothing |

## Part 2: the numbers ([report](independent-plan-review-numbers.md))

| finding | verdict | what the check found | change in rev 2 |
| --- | --- | --- | --- |
| 1. Mixed risks and tied weights | confirmed, major | The review's law covers 0.866 in my run, and the mean prediction hides the low-risk half | Whole blocks of equal weight, and the scan also runs on low and on high predictions apart. The law fires in 99%, a wider one in 98%, three more in 22% to 76% with 0.94 or more where silent. The price on 15 sound laws is nil: 0 to 8% fire |
| 2. The pivot and d* | confirmed, major | The three crossings are 29.08, 25.06 and 97.8, as reported. The old search over 21 risks stepped over them | The table comes from a refined search, up to 100. Section 2.1 states what the pivot assumes. The bias of limits is counted apart |
| 3. Contrasts used other counts than the rule | confirmed, major | `visits.py` read the contrast's own curve for both, and the outcome share in place of the prediction | All 42 laws run again with each mean's own curve and the library's fitted chances, applied weights and predictions. The contrast carries the marks of its means. The half count is defined by the raw number of followers. The old tables are kept as those of rev 1 |
| 4. Cell averages cannot show coverage where silent | confirmed, major | True as algebra. The cells joined counts and coverage from different draws. The paired runs asked for (12 designs, 8 to 40 clusters) give 0.94 where silent at every number of clusters, and 0.80 to 0.88 where fired | Section 2.1 rests on the paired runs. One line of 20 effective clusters for every fit. The floors above 20 stay in use until the study clears them |
| 5. Fold allocation | confirmed, major | 10 and 90 of 100 cover 0.76 and neither of my checks fired | X391's check of the split is back. It fires at 20/80 (0.88) and 30/70 (0.93), and not at 40/60 (0.94). Random folds fire in 0 to 5% |
| 6. Bias of limits cancels | confirmed, major | The formula in the text cancels. The script did not | The review's two one-sided forms replace it |
| 7. Rare silence | confirmed, major | Follows from the binomial | Section 5: 2,000 silent draws, or the reading is inconclusive and a joint limit applies |
| 8. Scope of the event claim | confirmed, minor | | The claim is limited to the failing laws, with the 28% case beside it |
| 9. Policy truth | confirmed, minor | | The study uses the population truth 0.33 |

## Part 3: mapping, code and tests ([report](independent-plan-review-reading.md))

I read each cited place in the code at `83bee4ba`.

| finding | verdict | change in rev 2 |
| --- | --- | --- |
| 1. Renaming the field downgrades sensitivity readings | confirmed, blocker | The field keeps its name until X414 and is only no longer shown (section 3.5). No reader changes. The replay compares licence, rung and grid |
| 2. Contrast evidence breaks the union | confirmed, blocker | As part 2, finding 3 |
| 3. Evidence for retiring 628 floors | confirmed, blocker | As part 2, finding 4 |
| 4. The study can pass an always-on mark | confirmed, blocker | Section 5 is new: each count tested alone, quiet must pass, controls that stop the study, F16 outside, only shown intervals count as silent |
| 5. Replay against removal | confirmed, blocker | Section 4: occurrence, category, code and numbers exactly; a closed list of six texts whose words change |
| 6. Medians and replays compare the record | confirmed, major | They keep the old field. `cautions` stays out of the comparison. Both a match and a mismatch are tested |
| 7. Consumers missed | confirmed, major | No consumer changes, because the field stays. The leak test covers prefixed keys and nested records. Six study readers get an adapter. The list goes to X414 |
| 8. Crosswalk gaps | confirmed, major | 17 lines added to [mapping.md](mapping.md), with the warnings that stay |
| 9. Fits without a treatment array | confirmed, major | Five routes added to section 2a. Counts are taken after the last variance |
| 10. Two-sided limits | confirmed, major | As part 2, finding 6. "Not checked" where the size cannot be computed |
| 11. A contrast's own failure; repeats | confirmed, major | Both sentences of `inference/influence.py:2914` kept. The rule for splits is written out, with the record that is shown. The old flag keeps its rule |
| 12. Lost bootstrap draws | confirmed, major | Three numbers apart, and counts and places for the bootstrap, band and adjusted columns |
| 13. Fallback and baseline | confirmed, major | Baseline frozen by hash after X352, X385 and X392. Fallback names the narrowed-limit text and clustered fits, and X414 deletes none in use |
| 14. Merged-law tests | confirmed, major | Section 4, point 3, with each count switched off once |
| 15. Test oracles | confirmed, major | Section 4 rewritten along the table of the report |

No finding is disputed and none is made smaller. Two of the three rule changes (the scan by risk, the marks of a contrast) change what a user sees, so the plan goes back for the second round.
