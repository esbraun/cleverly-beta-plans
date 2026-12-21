Verdict — needs another review

Blocker 0 · Major 1 · Minor 0 · Nit 0

X199 stage 1, plan rev 2 at 37f5e6e36c0e. Reviewed fbfcb13694e...cafeaf9023e on audit/x199. The checked-out head also contains the separate docs and support prose changes. Neither reviewed file differs from cafeaf9023e. Documentation impact, support prose, registered evidence and wider checks are separate assignments.

## Verified, no finding

* The fit and placebo paths select present positive-weight rows, retain the raw nonzero check and then check joint variation and full-sample information before fitting. With no untreated subgroup row the alternative response shifts the slope by two without changing observations. Three untreated rows break that identity but supply 3 × 1944 / 1947 information. With 200 the tests compare a nonzero slope, intercept, both group effects, curves, covariance and SEs including a reversed nonunit coding.
* Each cell uses completed feature products. The intercept permits independent recoding of completed columns. The stack drops the reference coordinate and compares against the full feature rank times K−1. Exact elimination reads represented values when scaled ranks are ambiguous. For ill-conditioned information the direct rational solve on independent columns implements the same contrast quadratic. The additive, product-only, nearly dependent and three-level examples distinguish marginal from joint support. No change to the fitted score, drift or inference.
* Positive membership precedes squaring. Scaling only marked arms preserves ordinary Kish arithmetic and the original weights remain available to break ties. Zero-weight rescue, subnormal and underflow cases, same-runtime helper replay, and the floor switch are covered. The production tie logic worked in the probe below.
* Training checks use complement rows with a full-design span comparison, then the fold-local joint check. The latter implies joint support on the projected full columns when the span survives. There is no fold floor. Frozen, drawn, replacement and one-row-left examples exercise these distinctions. In-memory removal of the discrete-factor or training checks exposed a learner call in the shifted zero and held-low tests respectively. Forcing the floating helper on every decision failed the reversed coding tie.
* Only additions in the existing structural unit module. No existing assertion, exemption, floor, threshold, provenance or coverage map changed. No new plot route. Nuisance grep found explicit test regressions only. No learner implementation, tracking, certification or label change in this diff. Changed docstrings distinguish the proxy and warning from a guarantee. Dataclass fields use numpydoc. No version-specific API or cross-platform last-digit pin identified.

## Findings

### Major 1 — The weighted near-tie test can pass using rounded counts alone

`tests/unit/test_structural_nested_mean.py:2624–2633`. The 1e−9 perturbation already yields floating Kish 9.999999999999995 and information 4.999999999999998 here. Replacing `_exact_information(t)` in memory with the same function applied to `dataclasses.replace(t, groups=None)` passed all 59 recoded tests. That loses the original weights. At 1e−8 the floating count was 10.000000000000002 and the statistic was 5, so this mutation would accept a strictly subfloor contrast. No sibling test covers this exact-weight path.

Keep the public test. Add a portable witness with the same unequal-weight table from `_recoded_table(data)`. Use `replace(table, counts=table.counts.round())` to force the ambiguous rounded 10 per arm while preserving the original groups. Assert `module._cell_measure(rounded, decide=True)[0] < 5` directly. Verified this is true in production and false after dropping the groups. This avoids depending on the sign of floating-point error on any platform.

## Remediation

| Finding | Fixed in commit | Reason |
| --- | --- | --- |
| Major 1 | d2ea7d44900 | The public refusal can succeed on rounded counts alone. The test now also forces a 10 per arm tie in the smaller cell and requires information strictly below five from the original unequal weights. Only the test changed. |

Checks with `.venv/Scripts/python.exe` on Windows

* `-m pytest -q tests/unit/test_structural_nested_mean.py` passed all 185 tests with six data warnings.
* `-m ruff check tests/unit/test_structural_nested_mean.py` and `-m ruff format --check tests/unit/test_structural_nested_mean.py` both passed.
* In a fresh process before and after the edit, saved `original = module._exact_information`, set `module._exact_information = lambda t: original(dataclasses.replace(t, groups=None))` in memory and called `pytest.main(['-q', 'tests/unit/test_structural_nested_mean.py::test_recoded_kish_floor_distinguishes_a_tie_from_roundoff'])`. The mutant passed before the edit and failed afterward at the added assertion with `Fraction(5, 1) < 5`.
