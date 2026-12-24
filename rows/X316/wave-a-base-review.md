Needs another review after fixes to the Wave A base checks.

0 blockers, 2 majors, 0 minors, 0 nits.

Reviewed library `b8da26d12e79..5680410cf9d` against X316 rev 2 at `2d3e1d1bfac1`, its inventory and plan-review2. Scope covers the adapter and three deterministic test modules. No launch approval. Live fits, controls, declarations, full stream audit, tiers and documentation remain separate stages.

## Verified, no finding

* Eight designs cover 51 base levels plus 12 larger-sample coordinates. Traced the three weighted owner routes, in-sample and five-fold static routes, and S3 rule/policy route. The owner calls preserve targeting, folds, seed zero for the split, reference and fixed weights. No new learner, learner-based support decision, plot, public code or exemption.
* Primary seed construction agrees with `evidence/seeds.py` for one scenario. Stage roots differ and the other stages retain four words. The five checked replicate indices are spot checks only.
* The forward law propagates survivor mass before each next transition. The variance calculation centers the held mixture within baseline strata, squares normalized weights and uses inverse retention increments on remaining conditional variance. The policy redraw and common-bias examples expose distinct errors. Scored targets use zero-based cause, exact visit and actual released endpoints.
* Whole-node counts include all evolving histories. At 16,000 the minimum expected G17 evaluation event count at visit 3 is still about 0.77. The unstratified split justifies scaling marginal expectations by fold size.

## Findings

1. **Major** — `tests/studies/curve_levels.py:214–240`, `tests/unit/test_curve_levels_design.py:101–123`. Extraction validates only scored levels. For either G17 size the successful fixture returns only arm1 targets. A fit retaining arm0 and arm1 but dropping arm2 on the same three-category data can still match the row, folds and every checked target. This misses the full owner plan requirement in §3.2. Check the complete fitted level descriptor set separately from the scored subset for every design. Populate all three G17 arms in the success fixture and reject missing, extra and substituted fitted plans while still returning just the three arm1 observations.
2. **Major** — `tests/unit/test_curve_levels_support.py:77–116,146–160`. The numerical pins cover whole-node counts. Plan-specific checks mostly constrain cardinality, ordering or recompute probabilities from the same minima. In separate in-memory mutations, changing the rule to `arm == 1 - W1` and omitting cumulative retention from the weight denominator each passed all eight deterministic support cases. An incorrect plan or effective size can therefore inform the §5.2 sparse-cell assessment. Pin independent expectations for each plan and visit including retained and event masses, minima, and effective size. Scale these to both splits and verify empty probabilities against the independent masses. Require both mutations to fail.

No fits, study draws or simulations were run. The reported 51 passing checks are the implementer's baseline.

## Remediation for fresh review

| Finding | Library pin and change | Deterministic verification |
| --- | --- | --- |
| 1. Complete fitted plans | `3c1353f0066`, `tests/studies/curve_levels.py:233–239`, `tests/unit/test_curve_levels_design.py:102–174`. Extraction compares the complete map of level names to resolved descriptors, visits and cause positions before reading the scored subset. Both G17 fixtures supply all nine levels and return only the three arm1 levels. | `python -m pytest -q tests/unit/test_curve_levels_design.py -x --tb=short` passed 51 tests. Each design rejected deletion, an extra alias and descriptor substitution for every fitted coordinate, including G17 arm2. |
| 2. Plan support | `09422328d69`, `tests/unit/test_curve_levels_support.py:43–153,242–254,288,309–326`. Independent full-path products give the per-2,000 pins for 28 plan visits. Each split scales retained and event totals and minima and the effective size. Separate minima for retained rows, events and survivors give three marginal empty probabilities. | `python -m pytest -q tests/unit/test_curve_levels_support.py --tb=short` passed 10 tests. Both S3 visit-three mutants failed the numerical pins. Reversing the rule changed the retained mass. Removing cumulative retention from the denominator changed only the effective size. The unmodified calculation passed. |

Ruff formatting and lint passed on the three edited files. Tests used the library worktree virtual environment. No live fits, draws, simulations or support changes. Independent repeat review pending.
