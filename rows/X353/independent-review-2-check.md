# X353: check of the second independent review

The [second review](independent-review-2.md) read the repairs at cleverly-tmle `ad1c3101` and plan rev 12. Its verdict on the study: it may start. Its verdict on the change, added later the same day: it may merge once the tool is settled, with 0 blockers, 0 majors and 2 minors. The tool had two majors, both repaired. The repairs of the tool still wait for a reading by someone else, so this check does not lift the hold of the six floors or of the merge.

| finding | check | answer |
| --- | --- | --- |
| Study, minor: three of the eleven lost fits had a treated person | holds. The messages of the pilot say "no unit that remains on the policy received 1", which covers both cases | plan 5 and the first check give both causes and the expected 5.9 |
| Tool, major: swapped blocks can decide an earlier look | holds. `faults.py`: the registered order fails, the swapped record passes | `reconcile_looks` in [`measure_six.py`](probes/floors/measure_six.py): at each look a cell must hold the draws 0 to look - 1, kept or lost |
| Tool, major: a finished folder without a seal takes the stamp of the run that finds it | holds | such a key is dropped with its working files and drawn again. The same holds for a finished property key without a seal |
| Tool, tried without a rating: a committed record without its step laws | the union still covers every ladder | the committed gates are read by their digest |
| Change, no rating: the docs give no size for the gap that clipping leaves | the example gives the same numbers here | the docs carry it, with the condition beside the claim (cleverly-tmle `ae3fdb06`). That commit also merges main. No code of the change moved |
| Change, minor: the approximation for unlike hazards also fails where clipping or trimming lowers the weights | holds. `gap.py` gives R = .0400, .0015 and .0008 for a hidden error of .0396 at the default bound, at `g_bounds=(.25, 1)` and at a .90 trim | the docs and plan 2 name both conditions, and that the default bound can clip a cumulative chance (cleverly-tmle `71d6b412`) |
| Change, minor: the limits of `G62` call every estimate that reads such a path experimental, but working-model coefficients stay `supported` | holds. They take no supplement, and their intervals are those of main | the text of `G62` and the label rule of the plan name estimates with a supplement |

`faults.py` ran again on the repaired tool, with its two trials that the repair forecloses turned into checks. Both faults are refused, and so is the record without step laws. Every fault that was refused before still is, and the sound pilot and key are read.

The tool now also reproduces the committed run on the committed library ([plan, section 5a](plan.md)).

The code commit `71d6b412` adds to `ae3fdb06` only these two texts and a merge of main (X380 and others). The merge changes the variance of projection curves. No arm of the new study and none of the six floors uses one.
