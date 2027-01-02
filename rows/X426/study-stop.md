# X426: the study stopped on its own check

2027-01-02. `mar_hidden` on b97d6ed5 stopped in cell 11 with no verdict. 1,764 of 2,560 blocks were saved.

- **Cause.** Cells 11 and 15 replace a step that runs only inside a qualifying cut, and the study required that step in every draw. In 10 of 800 draws of cell 11 no group qualified. The library is right.
- **Repair.** The step must run in exactly the draws that have a qualifying cut. Fits, keys, gates and outputs do not change. 2,760 fits on the smoke stream over cells 9 to 13 and 15 pass; 4 of 1,015 in cell 11 had no cut.
- **Rerun.** All blocks are drawn again with the same keys on the repaired commit, and the saved ones must be equal byte for byte before the merge.
- **Lesson.** A smoke run of 6 fits per cell can't find a condition that holds in 99% of draws. Assert a control's hook per eligible fit.
