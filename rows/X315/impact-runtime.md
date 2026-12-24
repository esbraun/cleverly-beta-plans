# X315 advisory implementation handoff

This continues the [reviewed matrix](projections.md). No change to its keys,
method, per-registration limits, unfavorable readings or interpretation.
No launch before implementation and design review. Separate library branch
`codex/x315-impact` starts at the cleared sizing source c7f6f61e36b. Keep
the pilot source independent until a reviewed integration.

## Inventory at b10cc1be853

The only additional registry import since fb2d39d7d9ed is
`ovb_limit_default_level`. It is unaffected. Its CELLS at
tests/studies/ovb_limit_default_level.py:90–91 and measured at 499–519
reuse the two routes already classified in [study impact](study-impact.md).
ovb_limit_coverage.py:282–305 declares delta D for O1 even when all
outcomes are seen. The TMLE guard at tmle.py:9934–9945 excludes that
declaration. O2–O5 use intermediate, intervention, MSM and shift estimators.
_learned_rule_ovb_limits_law.GATED contains only S1–S7. These learned-rule
fits use the prior rule routes, including the known treatment arm.
The limit level is downstream. Recheck subsequent additions before running
and before the library PR.

## Common driver

The adapter contract at 5d82a8f7a34 uses JSON keys, ordered complete rounds
and separate before and candidate readings. Restore earlier count exclusions
and any forced zeros on both sides. Establish the baseline against the
corresponding library main without X315 at each route's first key. Match
the registered sources and use the current environment for that emulation
check. Both sides use the same actual study payloads. Summaries remain
registration-specific. Retain incomplete work and stop for any support
promotion, inconsistent baseline or computational failure.

The first adapters address the two sparse Wald designs. The driver and
adapters need separate review, fixed source and environment, operator
instructions and measured timing within the existing CPU budgets. No
advisory output can replace fresh safety evidence or any of the four
required reruns.
