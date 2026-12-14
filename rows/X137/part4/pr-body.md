## Summary

X137 part 4 closes audit findings X157-F6 (IPSI memory) and X164-F6 (SDR memory). Every estimate is bit for bit what `main` gives.

- At a categorical policy node of a full-history design, each arm's prediction design is now a `PlanRows` over the node's shared design (`sequential._arm_designs`). It builds only the rows a prediction asks for, so the node holds one design instead of `1 + K`. The bootstrap replicate (`FrequencyReplicate`) shares the helper. Mixed and continuous nodes and Markov window designs build each arm whole, as before.
- SDR's deterministic-regimen route builds no per-arm designs and was already under 8 designs at p 100 on `main`; it is unchanged.

## Evidence (plans `rows/X137/part4/evidence-part4.md`)

Peak RSS above the data, in designs, X145 harness:

- IPSI n 100,000 p 100: 8.96 on main, 7.17 here. n 300,000: 8.87, 6.95. p 20: 13.99, 12.32.
- SDR n 100,000 / 300,000 p 100: 3.42 / 3.35.
- 1M x 100 two-point extrapolation above the data: IPSI 8.7 GB (11.0 on main, about 7.4 designs), SDR 11.2 GB (about 3.4 designs of 3.3 GB each).
- What remains above 8 designs at narrow p is the fold mechanism records that truncation replay and weight diagnostics read. The line is 8 designs plus those records, the shape of the survival, hazard and blip lines (card to Eric 12-11, recommended option, implemented on that reading).
- No study regenerates.

## Tests

`tests/unit/test_longitudinal_design_rows.py` (new tests, no existing test edited): arm rows equal the whole arm design; an IPSI fit is bitwise the fit with whole arm designs; a bootstrap replicate's nodes match; a node holds one design, not one per arm; and a mutation control (an arm predicted at another arm's design) moves the fit.

## Shared-test edits

None.

## Docs

The longitudinal TMLE reference's memory section states that a categorical policy node builds each arm's prediction design by row and holds one design. The guard rechecked on its 18 `ipsi` cells (plans `rows/X137/f9/guard`, retraced on this branch) reads 1.52 to 2.08 times the traced peak, inside the 1.37 to 3.38 the reference states, so no constant and no sentence on the factor changes.

Docs-waiver: docs/user-guide/longitudinal-estimators.md: no estimator option, default or result changes; the page states no IPSI memory figure.
Docs-waiver: docs/user-guide/longitudinal-plans.md: plans and policies are unchanged; only how a policy node's per-arm prediction rows are built changes, bit for bit.
Docs-waiver: docs/user-guide/longitudinal.md: the memory check and its options are unchanged.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_015s36CntgJUrMw9RZfsVpFj
