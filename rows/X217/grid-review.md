Merge after fixes. The grid correction needs no further changes.

0 blockers, 0 majors, 0 minors, 0 nits.

## Verified, no finding

- Reviewed d13835f3229..d0b4feaac9c0cddcb0154edeffa7d3113189aae0 on audit/x217 after the implementation and claims reviews. HEAD and origin/audit/x217 agree. Only the limitations link text in validation-grid.md:205 changed.
- The five top-level bullets at option-outcome-by-arm.md:164-183 cover the fast-tier training witness, main-terms GLMs, absence of measured benefit over pooling, interval scope and absence of a comparator. The summary preserves the exclusions for ratios and stacked means. No results, support labels, tests or exemptions changed.
- test_method_evidence.py:4315,4333,4474-4501 reads the number word "five" as 5. The prior cell had no count. The exact option-outcome-by-arm case of test_the_limitations_cell_counts_what_the_page_declares passed on the pushed grid content (1 passed).
- Ran python -m tests.docs_impact --worktree --body-file ../cleverly-beta-plans-x217/rows/X217/pr-body.md successfully. Both waivers hold. technical-reference/index.md:21,72 retains the continuous caveat and links to the option and study. inference.md:323-351,542 describes the unchanged sparse-arm correction and status.

## Findings

None.
