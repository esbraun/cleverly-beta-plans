# X422: independent review of the build

**Verdict: clear.** 0 blockers, 0 majors, 0 minors. Read at cleverly-tmle `092e4c26`, on `d03e08fc`.

- The note follows the [plan review](independent-plan-review.md): it gives the reason, the usual size (about .05 standard errors, up to about a third in small samples) and the remedy `form="one_step"`, with its condition on the reduced regression. It does not call the move bounded.
- The reason is right for the ATE: with a fixed probability, the shift moves it by the constant times the difference of the two arms' weight totals.
- The example reproduces from the public API: 1.1533 (.8333 to 1.4718) becomes 1.1434 (.8170 to 1.4663), both without a warning.
- `iptw-one_step-Y` passes, and fails when the case uses the targeted form. The targeted form keeps its check with the outcome times 4.
- `comparison.md` and section 5 of the plan now rest on the error comparison, not on the solver's tolerance.
- No library code changes, so no number and no study moves.
