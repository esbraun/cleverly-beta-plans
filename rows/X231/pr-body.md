<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqS1rdPAWvh43Y75j6q2cfqN)_

## What this changes

`StructuralNestedMean` intervals were too short when few rows decide a blip: the estimating equations
are linear, so each row or cluster pulls the fit toward itself and its residual is too small by its own
leverage. The reported curves now carry the inverse root of one minus the unit's share of the Jacobian.
Point estimates, the refusal floor of 5, the degrees of freedom and the support keys do not change.
Read `src/cleverly/longitudinal/_structural_leverage.py` first, then "The leverage correction" in
`docs/technical-reference/structural-dynamic-effects.md`.

- A fit whose least-informed contrast holds under 10 rows' worth of information warns. The warning names
  the rows that decide it and the estimates that rest on them.
- An independent binary outcome reads a Student t at the curve's degrees of freedom.
- A fit in which one row or cluster alone identifies a blip is refused.
- The memory guard counts the correction, and sizes the band by clusters on a clustered fit.

## Evidence

The new gated study [`snmm-near-floor`](docs/technical-reference/method-evidence/snmm-near-floor.md) passes all 80
rows of its declared gate. Its design and replication counts were fixed and reviewed before the run, and it ran once.

| intervals | coverage of the nominal 95% interval |
| --- | --- |
| corrected, six estimates on three laws with about six rows at the rare level | 0.947 to 0.950 |
| the same fits without the correction (the control, declared to fail) | 0.932 to 0.935 |
| corrected, twelve gated thin-cell bands (six laws at two sizes) | 0.947 to 0.957 |

On a law with no thin cell the correction widens the interval by 0.05% to 0.07%.

**What stays short.** Two reported cells have no gate. With clusters, estimates that rest on a thin cell cover 0.893
to 0.897, because a fit with 40 or more effective clusters reads the normal reference however few clusters decide the estimate.
With lognormal weights they cover 0.940 and 0.941. The support rows, the technical page, the study page and the user
guide say so. The clustered reference is a separate change.

Without the correction the coverage gate of the twelve bands would also pass, so the three rare laws carry that comparison.

Regenerate the study with `python tests/canonical/snmm_near_floor/regenerate.py`.

Registered studies on the changed path:

| study | judgement | why |
| --- | --- | --- |
| `snmm-near-floor` | new, one run | measures the corrected intervals |
| `structural-nested-mean`, `structural-nested-mean-repeated` | stand | dense laws, where the correction widens the variance by about 1% at most |
| `blip-projection` | stands | only two ungated comparison scenes fit the model |
| `refuter-calibration-longitudinal` | stands | one cell fits the model. Its refitted standard errors move by under 0.1%, and it rejects the same 14 of 200 |

Each one that stands has its row in `tests/canonical/recorded-before.md`. The two decision studies `snmm_cell_floor` and
`snmm_few_folds` stand too: the correction only widens their intervals, so the floors of 5 rows and five folds hold.

The label `full-ci` is set because the change edits shared evidence code.

Shared tests edited:

- `test_method_evidence.py`: recomputes the gate of the new study, and classifies its property family.
- `test_band_family_gates.py`, `test_structural_econml_parity.py`, `test_structural_nested_mean.py`,
  `test_structural_nested_mean_design.py`, `test_structural_repeats.py` and `test_structural_refutation.py`: expect the
  corrected curves, or compare with the first-order ones where that is their subject.
- `test_record_summaries.py` and its reader: the new diagnostics fields.
- The audit screens, `clause-bindings.csv`, `tiers.py` and `docs_map.py` gain the rows a registered study needs.

## Docs

Updated: `structural-dynamic-effects.md`, `longitudinal-estimators.md`, the new study page and its index and grid rows,
`evidence.md`, the technical index, four method-evidence pages ("Recorded before" notes), the `model-based-over-time` tutorial and the EconML parity README.

Docs-waiver: docs/technical-reference/longitudinal-tmle.md: only the structural diagnostics record summary changed, not an LTMLE output
Docs-waiver: docs/user-guide/assessment.md: only the redirect text of structural fits changed, which the page does not quote
Docs-waiver: docs/user-guide/longitudinal-plans.md: only the structural diagnostics record summary changed, which the page does not show
Docs-waiver: docs/development/pull-requests.md: tests/tiers.py and tests/docs_map.py gain one entry each, no rule changes
Docs-waiver: docs/development/testing-strategy.md: tests/tiers.py gains one module, no tier or budget rule changes
Docs-waiver: docs/user-guide/longitudinal.md: only the structural diagnostics record summary changed, which the page does not show

## Checks

Targeted tests of the changed modules, the study's own recomputed gates, `ruff check`, `ruff format --check`,
`mypy src`, `python -m tests.prose`, `python -m tests.docs_impact` and the documentation build with `-W` pass. The full
suite runs in CI.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4YNrom2GiLKrp2ivFF
