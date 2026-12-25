# X314 frozen acceptance review

**Amend before freezing. No blocker, two should-fixes. The hold stays.**

Analytical pre-design review of [rev 1](frozen-acceptance.md) at plans
32404c7311d6 against [review 2](independent-plan-review-2.md), finding 1.
I inspected the archived schema at 11b74042d4ff and the harness and metrics
at e8935ffeb594. No replay, regeneration, tests or candidate readings.
This is a regression decision on known keys. There is no queued study,
runner approval, calibration power claim or independent clearance here.

## Findings

1. **Specify the bootstrap cell key** (lines 15–19, 150–154). The
   S4000-00000.json envelope has row.setting equal to S and row.n equal
   to 4000. Using the recorded setting for both seeds silently uses the
   wrong resamples at 4000. In drtmle_sparse_support.py the summary uses
   boot[cell]. Bind the join to (schedule cell, draw), check the filename,
   run digest and complete metadata including n, and use
   `phase_jobs("pilot")[1][cell]` with cell S or S4000. Only the law
   uses S for both. Test a swap of equal draw numbers across sizes.
   This clarifies the declaration without changing the intended seeds.

2. **State how close the reports must be** (lines 98–104, 126–132,
   150–160). The nominal binomial SEs describe one rate. They do not
   explain the paired decision. With one discordant key among 44 and
   all other pairs agreeing, the observed difference has magnitude
   1/44 and passes. In the declared resampling law the selected count
   M is binomial(400, .11). Conditional on M, discordant copies are
   binomial(M, 1/44). Just M in {43,44} with exactly three copies has
   probability about .0075, already above .005, and gives a difference
   exceeding .06 in magnitude. Other counts increase that probability.
   Thus even one discordance normally fails the interval gate. With
   zero discordances the bootstrap is degenerate and the exact two-sided
   99% upper limit is 1 − .005^(1/44), about .113. Explicitly accept
   near-identity on this subset as the intended regression standard
   before reading C or P. Include a one-discordance reader fixture with
   fixed indices alongside the zero-discordance case. Keep the margins.
   A miss here triggers diagnosis and cannot establish a population
   difference. This clarifies interpretation and changes reader checks.

## Scope and feasibility

- O has T and F counts 192 and 292 on S, 44 and 224 on S4000
  ([pilot diagnosis](pilot-diagnosis.md) and review 2). Both original
  minima are feasible. The candidate intersections have unknown sizes.
  A small intersection must stay unresolved. The jointly selected masks,
  paired re-selection and separate final and outer tests address the
  solved-stall failure. Never use the pilot report's target-level
  `final` flag for F. It is a support decision. Use
  `diagnostics.converged` and `diagnostics.exit_reason`.
- The before and delivered numerical fields are separately accessible.
  The original readings module checks their identity. Its bypass refit
  is scheduled for draws 0–19. The archive stores scores and split counts,
  not initial prediction hashes or accepted paths. Compare those across
  the four instrumented fits and use the archive for O's recorded fields.
  Trace tolerances apply to values after strict field and length checks.
- The all-row ratio, mass check, and non-erasure of accepted excursions
  address the named gross displacement. Fixed L prevents a common C and P
  regression from resetting the comparison. Exact C=P=L numerical reports
  would satisfy the paired comparisons given valid nondegenerate readings.
  Mechanism gates, absolute vetoes and candidate mask sizes still need
  separate evidence. No joint pass probability follows from that example.
- This addresses the prospective test in finding 1 item 3 only. The
  failing unit fixture, actual repair, production diagnostic and its
  sensitivity, shipping evidence audit and remaining plan findings stay
  open. Pin and review the implementation and reader before comparison.
  No launch or library merge under hold.

## Response

| Finding | Disposition |
| --- | --- |
| 1 | Adopted in rev 2, fixed pairs and resampling. Use the schedule cell and draw, check metadata and reject swapped sizes. |
| 2 | Adopted in rev 2, paired gates. Require near-identity on the 44-key subset, reader controls at zero and one discordance, and unchanged margins. |
