# X315 independent repeat for nine ordinary, option and joint studies

Queue as is. All implementation fixes verified. No remaining blockers
or should-fixes in scope. Static review of a541dfef8f2, e193409747d and
bad6035c4df against [the three findings](impact-design1.md).

A1 retains failed bounds and joint failures with fewer than two survivors,
including the 6,000 projected losses against 120 allowed. A2 preserves
finite failures with undefined bootstrap endpoints and marks only
ambiguous decisions unresolved. A3 escalates changed joint loss IDs,
including swaps with equal counts, and carries the folded results only
for identical sets. No law, seed, threshold or declaration changes.
