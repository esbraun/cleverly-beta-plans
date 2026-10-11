def edit(p, pairs):
    s = open(p, encoding="utf-8", newline="").read()
    for old, new in pairs:
        assert s.count(old) == 1, (p, old[:70])
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8", newline="").write(s)


edit("tests/studies/mar_attributable_properties.py", [(
    """    The default band of three joint fits at 2,400 replications each: in-sample L1 (``ey_obs``,
    ``ey0``, ``par``, ``paf``), in-sample L3 (``ey_obs``, three arm means, ``par[low]``,
    ``paf[low]``) and stacked L1.  ``tests/unit/test_simultaneous_cell_design.py`` holds each
    cell's design from the exact efficient influence covariance.""",
    """    The default band of five joint fits at 2,400 replications each: in-sample L1 (``ey_obs``,
    ``ey0``, ``par``, ``paf``), in-sample L3 (``ey_obs``, three arm means, ``par[low]``,
    ``paf[low]``), stacked L1, and the weighted and clustered in-sample L1 fits.
    ``tests/unit/test_simultaneous_cell_design.py`` holds each cell's design from the exact
    covariance, and maps the stacked L3 shape to the L3 design.""",
)])

edit("docs/technical-reference/method-evidence/missing-outcome-attributable-effects-tmle.md", [(
    "| `simultaneous_coverage` | the default band of the in-sample L1 fit, the in-sample L3 fit and the stacked L1 fit, each with its pointwise joint control |",
    "| `simultaneous_coverage` | the default band of five fits, each with its pointwise joint control: in-sample L1, in-sample L3, stacked L1, and the weighted and clustered in-sample L1 fits |",
), (
    """in `tests/unit/test_simultaneous_cell_design.py`. Pointwise joint coverage is 0.8849 on L1 and
0.8148 on L3, and the control power is 1.0 at 2,400 replications. The stacked L1 cell has the
in-sample limit, so it reads the L1 design.""",
    """in `tests/unit/test_simultaneous_cell_design.py`. The table gives the limiting pointwise joint
coverage of each cell. The control power is 1.0 at 2,400 replications in each cell.

| cell | covariance | pointwise joint coverage |
| --- | --- | ---: |
| `attributable_binary`, `attributable_binary_cvtmle` | exact efficient influence covariance on L1. The stacked fit has the in-sample limit | 0.8849 |
| `attributable_three_arm` | exact efficient influence covariance on L3 | 0.8148 |
| `attributable_weighted` | the tilted functional's curves under the sampling law | 0.8829 |
| `attributable_clustered` | the covariance of the cluster sums of 20 rows that share $W$ | 0.8855 |

The stacked three-arm fit creates one more band shape. It has the in-sample three-arm limit, and
the stacked binary cell measures its construction, so the gate maps it to those two cells.""",
)])

edit("docs/technical-reference/validation-methods.md", [(
    "| a bare `tipping_gamma()` whose default would fall to the one reported arm mean | the same `CapabilityError`, rather than a silent switch to the arm mean |",
    "| a bare `tipping_gamma()` whose default would fall to the one reported arm mean | the row reads `deferred` and requires `estimand`. The call raises the row's reason, which names the natural-course targets and the arm mean to choose, rather than a silent switch to the arm mean |",
), (
    "| 7 | `tiltable_parameters` | a fit that reports no arm-indexed mean and no linear contrast, such as a regime, MSM, or ratio-only fit | `unavailable` |",
    "| 7 | `tiltable_parameters` | a fit that reports no arm-indexed mean and no linear contrast, such as a regime, MSM, ratio-only, or PAR-and-PAF-only fit. On the last kind the sentence names the natural-course targets | `unavailable` |",
)])

edit("docs/technical-reference/scope-and-refusals.md", [(
    "An explicit tilt request that names one of them, and a bare `tipping_gamma()` on a fit that reports one, raise a sentence that names them.",
    "An explicit tilt request that names one of them raises a sentence that names them. On a fit that reports one of them, the `tipping_gamma` row reads `deferred` and requires `estimand`, and the bare call raises the row's reason.",
)])
