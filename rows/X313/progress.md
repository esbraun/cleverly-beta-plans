# X313 progress

## Current state

**State.** Implementation phase. The clustered arm rule of plan section 2 is written, tested and documented, and two implementation reviews are closed (the second found no blocker and no major
finding). The study `clustered-arm-reference` (plan 5.1) is written and its sizing pilot is running. It is not reviewed yet.

**Branches.** cleverly-tmle `claude/project-thread-751ciw`, on top of X318's `claude/project-thread-hp3eyb` @ b19edeba. Rule and tests at 4adf35f7, study module from 668a2e32. Take in main once X318 merges.

**Open PRs.** None in cleverly-tmle. It opens when the Python studies have passed.

**Running jobs.** The sizing pilot ([study/pilot.py](study/pilot.py)), 20,000 fits a cell in the row thread's own session, 0.05 to 0.07 CPU-seconds a fit. Scratch: `/tmp/x313-pilot`, `/tmp/pilotsrc`. The fits redraw from fixed seeds.

**Found while implementing.** Case-control fits refuse repeats and two-phase fits refuse clusters, so those plan items cannot be reached. A fit costs about 0.06 CPU-seconds and not 0.2, so 5.1 takes about 8 core-hours.
The former rule, rebuilt in the study as a control, gives the interval of b19edeba bit for bit on 120 fits.

**Open decisions.** One for Eric: may a descriptive label on 3% to 6% of the by-cluster fits of `ct_equal100` replace the 0.99 label bar, which closes the 0.2.12 exception (plan section 9, question 1)? The default being worked on is yes. Only the
declaration of 5.2 needs the answer. Questions 2 and 3 are settled as recommended, unless Eric says otherwise.

**Next step.** Read the pilot against the sizing rule of plan 5.1, set the sizes, then the design review and a runner thread through the coordinator. After that 5.2, once Eric has answered, and the probes and reruns of 5.3.
