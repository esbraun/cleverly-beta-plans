# X290 progress

## Current state

- **State:** plan phase done. The finding is confirmed on cleverly-tmle `ba22c730a`. [Plan rev 3.1](plan.md) is reviewed: [review 3](plan-review-3.md) says implement, with no blocker or major, and its small findings are in the plan. The row waits for an implementation thread.
- **Settled:** skew-widened t on every dose pair through an opt-in `skew_interval` field; the band is unchanged; the registered `dose-response` study stands; the evidence is a new record `dose-response-near-floor`, gated at 0.940. Do not re-open these.
- **Branches:** no cleverly-tmle commits yet. Plans work is on plans main.
- **Open PRs:** none.
- **Running jobs:** none. Scratch: none.
- **Open decisions:** none for Eric.
- **Next step:** from fresh cleverly-tmle main, start [section 10](plan.md) step 1: the `skew_interval` field, its shared predicate, its copy sites and their tests. No study run is needed until step 6.
