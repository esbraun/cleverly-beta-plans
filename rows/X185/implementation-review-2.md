merge after fixes

Blocker 0 · major 0 · minor 0 · nit 0

X185 repeat review against rev 2. Scope covers 23b552ed81c and b9a9088cd1e from b74d0b604a8 in src and tests/unit excluding tutorial_semantics. Documentation and tutorials have a separate review.

## Verified, no finding

1. The real continuous zipper test requires the exact undeclared condition on each experimental record and once in the plot alongside the experimental note. It retains the Wald containment, bootstrap fit, seed refits, interval tolerance and axis check. The unconditional supported control now also checks for empty reasons.
2. CoverageStudy retains only applicable conditions for supported fits and the complete reason for experimental fits, as documented on ReplicationRecord. The zipper groups distinct conditions over all selected records before any loss of information from thinning. Both the binary and declared bounded controls preserve support. The mixed records retain both conditions and the independent experimental reason.
3. Fitted bootstrap notes collect conditions once across estimate and bootstrap support. The two experimental labels keep their respective additional causes. Diagnostic wording and bare draws are unchanged. The binary and continuous tests suppress the warning and check the actual plot notes.
4. Full E-value output keeps the condition once. Settings omit an empty reason and preserve independent causes. The shared clustered binary test still requires the full experimental note and independently derives the remaining nonempty Settings text. The continuous control also injects another cause.

All 11 selected tests passed across test_plotting_zipper.py, test_outcome_tail_grid.py and test_support_surfaces.py. Returning no conditions in memory independently broke the binary bootstrap note assertion at test_outcome_tail_grid.py:330 and the supported record assertion at test_plotting_zipper.py:179.

The shared edits enforce the changed text contract without weakening numerical checks or adding exemptions. No estimator, nuisance, inference, plot routing, threshold or evidence gate changed. The only replication field that can change is support_reason. The registered writer in tests/studies/evidence/properties.py:290–318 does not read it, the second CoverageStudy path only draws the sample, and the summary at 955–983 uses numerical columns and fixed support. No registered evidence impact or study rerun.

## Findings

None. All four prior findings are resolved.
