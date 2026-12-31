# X334: independent review of the registration build

2026-12-31, cleverly-tmle `codex/x334-registration` at `a6f30fa7` ([report](build-report-registration.md), [specification](registration.md)). 0 blockers, 0 majors, 2 minors, both repaired by the review. The build is taken.

**Checked by the review**

- The three `gates.csv` files are the bytes that the driver wrote from the runners' shards.
- The seeds of all 60 fit sets (first, second, eighteenth and last draw, and the trial seed) are those of the study commit `d1459992`.
- Every shared column of the committed fits of the two reruns equals the output of the runs. For the new study the 84,000 property fits agree in estimate, truth, standard error and coverage.
- `test_x334_registration.py` computes all gates again from the committed fits, and one changed fit turns each kind of reading red. It passes, with `test_method_evidence.py` for the three studies (175 passed) and the design and provenance tests.
- The pages state the new verdicts beside the former ones, name the five-visit intervals as far too long, and claim no calibrated length for a flagged contrast.
- The entry of `correlated-contrast-interval` in `EXEMPT_STUDIES` is right: no support row reads it, and the estimators it fits have their own studies.

**Minor, repaired by the review.** The support notes of `G39`, `G10.continuous` and `G24.mtp` quoted the old run. All quoted readings are refreshed, in the policy notes and in the tail notes. The two five-visit notes quote the normal interval, so they now add that the reported interval of a contrast covers .996 and .997. No label changed.

**Minor, found by CI and not by the reading.** The replay tool (`tests/canonical/replay_committed.py`) could not run the new study, whose runner had lost `draw_and_fit`. The hazard study replayed its reported standard errors against committed rows that hold the interval without the added variance, a gap of up to .02 that no test showed. Both are repaired. The primary fits of all three studies now replay with no difference: 12 replicates of the hazard study, 4 of the two others.

**One historical check stays inexact.** The former pointwise control of the hazard band cannot be counted from the committed rows. An upper bound of it decides the verdict, and the code refuses to publish a verdict that the bound does not settle.

**Merge of main `828d34e3`.** One conflict, in `recorded-before.md`, solved by joining the notes of both sides. What main changed since the runs touches weighted fits, projections and refits. The three studies use none of them.

The reason for the hold is gone: with the flag, both studies that it named pass, and the page of each says where the reported interval is too long.
