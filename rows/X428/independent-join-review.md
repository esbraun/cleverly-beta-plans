# X428: reading of the repair and the join

2027-01-02, `codex/x428` at 5e7669c0. **Clear. The study's design gets one change first.**

- PAR limits equal an independent calculation on 330 fits and PAF limits on 110, in the sample and with five folds (largest difference 3e-14). The repaired PAR takes the exact move with the noise on top, and keeps the slope floor.
- 248 tests of the seven nearest files pass on the joined commit.
- **Two cells of the study sat too close to their line.** On the smoke stream, 3,600 fits of cell 15 covered 3,374 PAFs (.937) and 3,434 PARs (.954). With 4,000 fits the PAF would fail by chance about one time in 17. Cell 15 now has 12,000 fits and the line 11,117. The PAF control in cell 13 covered 729 of 789 (.924) over all fits, and 216 of 273 (.791) without a responder; it is now read on those only. The line stays at .92.
- The other production cells covered .948 to 1.000 on 790 to 1,560 fits each, and the control in cell 16 .871.
- Change: one commit on top of 5e7669c0, with tests for both sides of each new line and a rehearsal of the merge. 76,000 fits, 760 files, 152,000 readings.
