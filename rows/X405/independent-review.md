# X405 independent build review

**Verdict: clear once the reviewer's one-test fix is read.** 0 blockers, 1 major (repaired by the reviewer), 0 minors.
Build read: cleverly-tmle codex/x405 at d87a53bf, on main f53face3. Reviewer's commit: e63ec9f9 on claude/project-thread-wit787.

## Major: one of the 255 runner checks fails

`test_property_worker[learned-rule-cvtmle]` stops with "rule L3 resolves the draw labels to ..., not the declared ...".
The smoke test replaces the registered seeds. That study compares the draw-label suffixes its seeds resolve to with the declared ones, and other seeds resolve to other suffixes. The runner itself is sound on its registered seeds. The build had not run the full sweep and said so. CI would have been red.

Repair (e63ec9f9, four lines of test code): the smoke gives that study the suffixes of its own seeds. The guard on the registered seeds still holds after the smoke ran in the same process. No other module compares resolved suffixes at run time.

## What was checked

- Verdict rule: 4,000 random cells with lost and withheld draws, against the reviewer's own implementation (mine.py). No disagreement in the verdict or in the printed clauses. 97 cells pass on complete data and fail after the loss correction, as the plan wants.
- Readers: 25 registered withheld draws fitted again and read through the built readers (real.py). Each gives the expected withheld flag for each parameter.
- Wrong versions (mut.py), all caught by the tests: delivered upper limit in an upper test; a lost draw left out of the shown denominator; joint coverage that ignores withholding; a constant arm accepted as withheld.
- All runner checks: 253 pass, 1 fails (above), 1 is skipped because torch is absent here. 499 s on three workers. The slowest are ep-assessment 299 s, refuter-calibration-continuous-survival 162 s and learned-rule-ep 61 s, under the 1,500 s limit. After the repair the failing case passes in 32 s.
- Seeds of the smoke in cached functions: seven cached functions take seeds. Five studies that could meet them drew none through a cache. The others were not polled.
- Design tests: fold covariance 65 pass, optimal regret 68, refuter point and four-cluster 45. Static tier at e63ec9f9: 12,509 pass. ruff, format and mypy pass.
- Not repeated: the builder's replay of both verdict routes on the historical tables and the 144 property-differential checks.

## Departures

None that change the plan. The four-cluster exception is scoped to one study function and the library's floor is unchanged. The reference page names all three cells that a rerun is expected to turn red.

## Shared helper

X416 builds the same arithmetic for withheld and lost draws (`binary_pairs`). X405's completions match the formulas in X416's plan. X416 is in repair, so it merges second and replaces X405's copy.

No study reruns.
