Merge after fixes

0 blockers, 0 majors, 0 minors, 0 nits.

## Verified, no finding

- Prior blocker resolved in `391b1a2b9b0`. The guide confines its supported example to an unweighted in-sample ordinary binary ATE fit meeting T01.binary and the other conditions. The reference correctly separates the study's measured ATE from the P1 family restriction. In `_support.py`, ATE maps to P1 and risk ratio to P2. The joint request falls outside the bootstrap license in `_support_rows.py` for both estimates. The point summary note and serialized bootstrap label match the reference. All eight bootstrap scope checks passed, including the mutation that removes the restriction.
- Prior major resolved in `357700856b0`. The guide separates outcome type from externally justified bounds and retains the unseen-tail caveat. The linked design and support sections exist. The new workflow test passed on the same observed zeros and ones. Automatic detection rejects the bounds, while explicit Gaussian regression with bounds retains the qualification once in the reason and in the summary without a tail warning.
- The added test is needed to catch a mistaken assumption that bounds override automatic classification through the public workflow. It adds assertions without weakening a gate, changing a threshold or adding an exemption. Neither fix changes estimator behavior, nuisance selection or study evidence.
- At `364a62fb333`, the targeted checks passed (9 tests). `python -m tests.docs_impact --worktree --body-file ../cleverly-beta-plans-x185/rows/X185/pr-body.md` passed without a waiver. Neither fix changes the routing map.

## Findings

None.
