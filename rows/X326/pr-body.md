<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqJLmQW4SLGJpi7XfRgKHsKq)_

## What this changes

Start with `moved_mean_half_width` in `src/cleverly/sensitivity/_limits.py`.

`omitted_variable_bounds` reported confidence limits that were too narrow for a binary arm mean, and
for the regime, shift, stratum and learned-rule values that share its code. They read the logit scale
at the end of the bound, which the bias term has moved toward 0 or 1. The half-width then shrinks,
but the sampling error of that end does not. A stated 95% limit covered as little as 85%.

The limit now joins two intervals, by the MOVER rule with their correlation: the estimate's own
one-sided limit, and a log-scale limit of the bias term. At zero strength it is still the estimate's
own limit. To first order it is the limit of Theorem 4 of Chernozhukov et al. (2026). A limit of a
probability can now lie outside [0, 1], as the bound itself can, and the pages say so. Where the bias
term is poorly estimated, the exponential of its log interval continues along its tangent, so the
limit cannot explode.

Estimates, standard errors, bounds and influence curves do not change. Neither do the limits of
`ate`, `att` and `atc`, of a continuous outcome, or of the marginal sensitivity bound.

## Evidence

Lowest one-sided coverage of a stated 95% limit over 20 ends and strengths of `ey1` and `ey0`
(2,800 to 3,840 draws a law, `tests/diagnostics/x326_moved_mean_limits`):

@@TABLE@@

@@TESTS@@

Registered studies on the changed path, none regenerated and no artifact changed:

- `ovb-limit-default-level` and `learned-rule-ovb-limits` stand, each with a row in
  `tests/canonical/recorded-before.md`. A refit of 1,000 committed draws of every cell with such a
  limit replays the committed estimates and standard errors exactly. The 99% interval of the
  repaired coverage lies inside the band of every gated cell. @@PRIMARY@@
- `ovb-limit-coverage` stands unchanged: it gates the end plus or minus 1.96 standard errors. A
  replay of 20 draws a cell gives the same numbers on main and here.
- The coverage of the repaired limit on plain fits gets its own registered study next.

Shared tests and evidence code edited:

- `tests/tiers.py` lists the new test module that reads a committed artifact.
- `tests/studies/evidence/asymmetric_refit.py` and `asymmetric_audit.py` log the new rule. No
  committed verdict moves.
- `test_rule_widened_interval.py` changes the string of one mutation control, because the margin
  is now outside the root.
- `test_learned_rule_ovb_limits_registry.py` reads its strength at 0.5 and not 0.575, because the
  repaired limit reaches 0 sooner.
- The harnesses of the three studies and of the `x26_crossfit_bias` diagnostic rebuild the new limit.

No threshold, band, seed or allowance changes.

## Docs

Updated: the small-sample scale section of `inference.md`, `validation-methods.md`, the pages of the
three studies, and the sensitivity guide.

Docs-waiver: docs/development/pull-requests.md: the tier list only gains one module name
Docs-waiver: docs/development/testing-strategy.md: the tier list only gains one module name

@@CHECKS@@

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4brfy7ioZT6EpZgKJJ
