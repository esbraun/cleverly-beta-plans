merge after fixes

Blockers 0, majors 0, minors 0, nits 0.

Static repeat review of codex/x203-ties 4955b5599c3..e0950481c74, limited to prior finding 1 and the code it touches. GCP execution remains pending. Documentation review is separate.

## Verified, no finding

- tests/unit/test_continuous_tie_law.py:75-86. Each reachable suffix assignment checks the original cause labels at interior draws and at the two adjacent floats spanning the strict cutoff. Group zero has no leader. Each positive group forces its leader and tests only the remaining draws.
- Lines 122-136. Exact binary widths sum to one. At 0.625 the leader switches from 3 to 2, with the preceding float still selecting 3. All three internal cuts have probes below, at and above the cut.
- Lines 139-154. The unmodified integration must pass first. For leader 3 and only cause 0 included in the suffix, dividing the draw just below 0.25 by 0.75 excludes cause 0 while its interior draw still passes. The mutation must trip the specific suffix assertion. No threshold, exemption, shared test or production behavior changed.

## Findings

None. Prior major 1 is resolved by inspection.
