# X154 progress

## Current state

- 2026-12-07: claimed (thread "Audit adaptive TMLE (X154)"). Pinned cleverly-tmle main 4e57880a.
- First (bugs first): X176 saw `incremental_mean` with method `atmle` (unavailable per
  `available_methods()`) run until killed on fuzzer case long-codes instead of refusing. Reproduce
  under a memory cap, file X154-F1, fix.
- Next: promises.md (C1), probes, findings, coverage.md.
