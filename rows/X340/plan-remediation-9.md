# Answers to plan review 9 (rev 12)

| finding | answer |
| --- | --- |
| 1, blocker: the mass pairs the bounded weight with the error of one visit | confirmed, and derived again for section 2. The numerator is $\sum_tm_t\sum_{k\ge t}s_k$. *Stay* shows 0 to .01 of its draws, as the ratio alone does, in sample, with five folds and with `SDR`. It is test 13 and the study cell S1 |
| 2, blocker: `stochastic_mean` of `k3_l3_none_end` | confirmed. The cut .329 belongs to an estimated error. The reach is an upper limit, so its cut is now the upper limit at which the coverage lines .90 and .925 still hold: .65. The share newly withheld falls to .06 and .04, and those draws cover .83 and .88, so the stop rule is not met. Every design of the study was replayed before the code (finding 12) |
| 3, major: the second root mean square is diluted | taken: weighted by the omitted weight, and by the raw zeros alone when there are any. Both *Mix* laws show 0 |
| 4, major: policy nodes | taken: a sum over the arms, the policy's numerator in $\omega$, the ratio at continuous doses only. The runs of rev 12 use this formula |
| 5, major: K4 against the pilot rules | K4 has its own lines, .90 and .915 |
| 6, major: Q1 tests nothing | Q1 is out. S1 replaces it, law Q is held in a unit test at 2,000 rows, and B1 sits on the cut of the reach |
| 7, major: text of rev 10 | each place of the table is corrected, or the table of the reach in section 3 says that it goes first. The census shares are named as those of the ratio alone, and a replay after the code gives the final ones |
| minor 1, sign | corrected with the identity |
| minor 2, hazard fits | section 2 says both. C6 and K3 measure a hazard fit with the reach |
| minor 3, law Q | the numbers are now those of the committed run |
| minor 4, raw zeros | the three registered cells are part of the replay after the code |
| minor 5, `clipped_mass` | the three rules are in section 3 |
| minor 6, X338 | section 8 gives the rule and the cut. Its own plan changes when that row resumes |

The larger cut lets in intervals whose clipped error is real but limited. In 20 laws, most of them built to break the rule, the draws that the reach adds cover .893 to .945 wherever there are at least ten of them, and .927 over all. The unclipped fit covers .93 to 1.00 on the same draws. This is the price of the cut, and section 2 states it.
