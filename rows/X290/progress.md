# X290 progress

## Current state

- **State:** implementation phase. Plan section 10, steps 1 to 5 are done at cleverly-tmle `0a173895`. Two rounds of each review: the second implementation review found no blocker or major, and the second design review said queue as is. The run brief is [runner-brief-1.md](runner-brief-1.md).
- **Settled:** skew-widened t on every dose pair through an opt-in `skew_interval` field; the band is unchanged; the registered `dose-response` study stands; the evidence is a new record `dose-response-near-floor`, gated at 0.940. Do not re-open these.
- **Choices made while building:** a declaration is a grid, so one fit holds the four doses by two bandwidths and the study reads the four plan pairs; the band of a fit covers all eight. The band correction became part (f) of roadmap X95, not a new item. The recomputed joint pass probability is 0.985, primary gates and controls included. After the first design review, still before any run: one property family per gated arm, lost fits counted as misses in the published reading, a `not licensed` and a `void` reading, stored nuisance errors, and the sieve arm on the binary arm's first 4,000 samples. No threshold, pair or size moved.
- **Branches:** cleverly-tmle and plans `claude/project-thread-khkd7t`. Main merged through `8777b639` (PR 1274). PRs 1269 and 1273 were still open then: merge main again before the PR.
- **Open PRs:** none. The PR body needs waivers for the pages `tests.docs_impact` lists that did not go stale (implementation review 1, check 8).
- **Running jobs:** the declared run, once its thread starts. The tutorial probe is done and its numbers are in the page and its semantic test.
- **Smoke:** seconds a fit on one core: binary and Gaussian 1.0, sieve 4.7, strata 35, heavy 1.1. The declared run is about 58 core-hours, two thirds of it the strata arm.
- **Open decisions:** none for Eric.
- **After the run:** `document.measured` for the `near_floor_*` families (design review 2, nit 1), the page `method-evidence/dose-response-near-floor.md`, the registry, `descriptions.py`, `EXEMPT_STUDIES`, the grid and index rows, the coverage numbers in the pair labels' limits (`src/cleverly/estimators/dose_response.py`), links to the page from `dose-response.md` and X95, and the `docs_map` entry.
- **Next step:** the declared run in a run-only cloud thread, then plan section 10, step 7. The coordinator was asked for the runner on 2026-12-23.
