# X353: check of the second review of section 5a

The [review](independent-review-5a-2.md) read plan rev 10 and reports 4 blockers and 4 majors. Its scripts were run again on cleverly-tmle `a5c7146d`. `keys.py` and `timing.py` were not run, because they read a file by a path outside the repository. **All eight findings hold.** Plan rev 11 answers them with a simpler rule and no argument about reach.

| finding | check | answer |
| --- | --- | --- |
| 1a (blocker). X337 changed the fits since the run, and the pages do not say so | holds. No measured floor is shown to hold for the library that ships | 358 of the 364 entries read 40, not verified for this version. The page, the lookup, the guide and the ledger say so. The six entries with a supported label are measured on the library that ships, before the merge |
| 1b (blocker). The reader cannot certify a floor | holds. `lock.py`: a cell passes without the first clause and fails with it, because the lost fits are imputed first | [`measure_six.py`](probes/floors/measure_six.py) replaces the tool. It runs a fresh pilot, the study's own gate rule and the study's own `decide`, for both decisions. A missing or open cell reads 40 |
| 1c (major). Keys without a gated cell are run and break the reader | holds. `empty.py`: 88 of 106 keys are active | only keys that hold a cell open are run and read |
| 2 (blocker). An end-of-study interval can move | holds. `attack.py`, `exceptions.py`: a supported `G07` interval goes from [.398, .842] to [.389, .851] with a learner that predicts a constant | the argument is gone. End-of-study entries read 40 as well |
| 3 (major). `G16` at 25 clusters reads `supported` | holds, with a withheld interval | the statement is limited to shown intervals |
| 4 (major). The status text is misleading and needs explicit marking | holds | `UNMEASURED_LONGITUDINAL_ENTRIES` marks the entries. The reason is "floor not verified for this version", and the text of the status names the earlier study. A coefficient that reads 40 only because it inherits one takes the same status |
| 6 (blocker). `outcome-floor-targeting` gates intervals that move | holds. `rare_gate.py`: 10 of 100 draws are candidates, and all 10 move | every candidate of the 6,400 draws is fitted at both bounds and the study's reader is run again: section 5a |
| 7 (major). The hand-over to X385 | holds for the interim table | three rules in section 5a: an unmeasured 40 counts in a maximum until a complete run replaces it, X385's static entries come first, and one rebuild after both runs |

The build found one more consequence. The cross-fitted fits of `k1_l2_none_end` inherit the entry of the plan means under every link. So their log and logit coefficients read 40 too, and take the same status.
