Verdict — merge
0 blockers, 0 majors, 0 minors, 0 nits

Fresh statistical and documentation repeat review of 981e89f256c..c146f11ffe7. Checked the three remediations in claims-review.md and the related wording against the affected code paths. No tests or docs commands run.

1. Resolved. The validation reference separates the O(n) count and index vectors in _tied_sets from the O(J) proposal arrays for one unit. The storage prediction includes both in its 64n and 32(J+1) terms.
2. Resolved. The zero pair returns the original estimate. A preparation error prevents moved cells from reaching refit. Each successful nonzero replay calls _for_estimate_refits().refit once, and survival/engine.py drops the bootstrap. The successful 3 by 3 example counts eight such refits. The guide correctly distinguishes the fixed potential censoring time under unchanged treatment from recorded censoring when the first event moves beyond that time.
3. Resolved. The remaining cost statement matches the Cox fit condition (code == 0) & (time < end). The duplicate unconditional count is gone.

No new finding in the revised passages.
