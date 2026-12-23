# X290 progress

## Current state

- **State:** the declared run passed and the study is registered. Pin `0a173895`, 12.5 h wall, no lost fit, 25 of 25 property rows and 4 of 4 primary rows. The [post-run review](postrun-review.md) had 1 blocker, 2 major, 6 minor and 4 nit findings, all fixed in the next cleverly-tmle commit. The PR is next.
- **Settled:** skew-widened t on every dose pair through an opt-in `skew_interval` field; the band is unchanged; the registered `dose-response` study stands; the evidence is a new record `dose-response-near-floor`, gated at 0.940. Do not re-open these.
- **Choices made while building:** a declaration is a grid, so one fit holds the four doses by two bandwidths and the study reads the four plan pairs; the band of a fit covers all eight. The band correction became part (f) of roadmap X95, not a new item. The recomputed joint pass probability is 0.985, primary gates and controls included. After the first design review, still before any run: one property family per gated arm, lost fits counted as misses in the published reading, a `not licensed` and a `void` reading, stored nuisance errors, and the sieve arm on the binary arm's first 4,000 samples. No threshold, pair or size moved.
- **Branches:** cleverly-tmle and plans `claude/project-thread-khkd7t`. Main is merged through PRs 1269, 1272 and 1273. The runner's checkpoints are on plans branch `claude/project-thread-d0vibh`.
- **Open PRs:** none. The PR body needs waivers for the pages `tests.docs_impact` lists that did not go stale (implementation review 1, check 8).
- **Running jobs:** none.
- **Smoke:** seconds a fit on one core: binary and Gaussian 1.0, sieve 4.7, strata 35, heavy 1.1. The declared run is about 58 core-hours, two thirds of it the strata arm.
- **Open decisions:** none for Eric.
- **After the run:** done: page, registry, grid, labels, clause bindings, audit screens, X95 links. Binary pairs cover 0.946 to 0.952 (Wald 0.934 to 0.939), Gaussian pairs 0.957 to 0.962. Heavy-tailed fits above the floor cover 0.944 and 0.939, one stratified pair 0.940: reported, no gate, owner X95.
- **Next step:** plan section 10, step 7: open the cleverly-tmle PR, merge it when every CI job is green, then close the row.
