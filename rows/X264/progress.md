# X264

## Current state

- State: The unchanged probe reproduced both false passes. Implementation and docs pushed. Independent review found one major issue in the explanation shown to an unrelated structural estimator.
- Branches: library `audit/x264` @ 8804673cbd8, plans `audit/x264-traces` @ 304f683e and `audit/x264-verification` for review and verification.
- PRs: Plans #2080, #2085, #2099 and #2119 merged. Base evidence in #2124. No library PR yet.
- Running jobs: No active row VM. Base VM and disk deleted and checked. Targeted checks and matched trace await the remediated commit and free capacity. Use the same density_review.py as the base, on GCP only.
- Scratch: Projects/efa-22p and Projects/efa-22t worktrees, ~/x264-trace and ~/x264-check.
- Open decisions: None.
- Next step: Address finding 1 of [the review](implementation-review.md), repeat review independently, verify on GCP and finish [the PR body](pr-body.md).

## Fixed base check

At ba22c730a5d both PJ1 and LJ1 gave an L2 pass for density at 20, and L0 descriptive at 19. All four classifier controls returned L2. The 78 density and 80 classifier refits agreed with the corresponding parent route and the selected target. No failures. This checks decisions on fixed data only. Evidence SHA256 984a7bd2a8f4dffa77d7b42cc7efdcaf0bdeba10bd1312ed27bfb18339215b7a.
