# X290 progress

## Current state

- **State:** implementation phase. Plan section 10, steps 1 to 3 are pushed at cleverly-tmle `f7fd846f`: the `skew_interval` field, the dose wiring, the `dose-response-near-floor` declaration with its design test and smoke, and the docs without measured numbers. The implementation review and the study design review are running.
- **Settled:** skew-widened t on every dose pair through an opt-in `skew_interval` field; the band is unchanged; the registered `dose-response` study stands; the evidence is a new record `dose-response-near-floor`, gated at 0.940. Do not re-open these.
- **Choices made while building:** a declaration is a grid, so one fit holds the four doses by two bandwidths and the study reads the four plan pairs; the band of a fit covers all eight. The band correction became part (f) of roadmap X95, not a new item. The recomputed joint pass probability is 0.985, primary gates and controls included.
- **Branches:** cleverly-tmle and plans `claude/project-thread-khkd7t`. Main merged through `8777b639` (PR 1274). PRs 1269 and 1273 were still open then: merge main again before the PR.
- **Open PRs:** none.
- **Running jobs:** a re-run of the tutorial's probe (`reviews/notebook-review/probes/dose-response/`) under the new interval, in `/tmp/probe` of the thread's container. It is cheap to repeat; its command is in `sweep.py`.
- **Smoke:** seconds a fit on one core: binary and Gaussian 1.0, sieve 4.7, strata 35, heavy 1.1. The declared run is about 58 core-hours, two thirds of it the strata arm.
- **Open decisions:** none for Eric.
- **After the run:** the page `method-evidence/dose-response-near-floor.md`, the registry, `descriptions.py`, `EXEMPT_STUDIES`, the grid and index rows, the coverage numbers in the pair labels' limits (`src/cleverly/estimators/dose_response.py`), links to the page from `dose-response.md` and X95, and the `docs_map` entry.
- **Next step:** fix both reviews' findings, repeat them until clean, then write the run brief and ask the coordinator for a run-only thread.
