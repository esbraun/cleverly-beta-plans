from pathlib import Path


def edit(path, pairs):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for o, n in pairs:
        assert s.count(o) == 1, (path, o[:90])
        s = s.replace(o, n)
    p.write_text(s, encoding="utf-8", newline="\n")


RE_RUN = (
    "python -m tests.canonical.lmtp_clustered_ltmle.regenerate --skip-reference"
)

edit("tests/studies/evidence/red_cells.py", [
    ('''        *_keys(
            "clustered-cross-fitted-ltmle",
            "property",
            "simultaneous_coverage/clustered_regimens__simultaneous_band",
        ),
''', ""),
    ("    # DR-TMLE IID controls, and the cluster multiplier band of the cross-fitted clustered LTMLE.\n",
     "    # DR-TMLE IID controls.\n"),
    ('''    # Four default bands that cover just under the band, read as finite-sample by
    # ``tests/unit/test_band_shortfall_reading.py``.
    "band-finite-sample": (''', '''    # Four default bands and the cluster multiplier band of the cross-fitted clustered LTMLE,
    # which cover just under the band, read as finite-sample by
    # ``tests/unit/test_band_shortfall_reading.py``.
    "band-finite-sample": (
        *_keys(
            "clustered-cross-fitted-ltmle",
            "property",
            "simultaneous_coverage/clustered_regimens__simultaneous_band",
        ),'''),
])

edit("tests/unit/test_band_shortfall_reading.py", [
    ('''from tests.unit.test_simultaneous_cell_design import EXACT
''', '''from tests.unit.test_clustered_crossfit_ltmle_design import BAND_DESIGN
from tests.unit.test_simultaneous_cell_design import EXACT
'''),
    ('''    "arms": (
        "drtmle_mar_multi_arm",''', '''    # The cross-fitted clustered LTMLE band. ``c*`` is the design critical value pinned before the
    # run from ten fits of the study's own subject.
    "clustered_regimens": (
        "lmtp_clustered_ltmle",
        lambda: BAND_DESIGN[1],
        2.409,
        2.387,
        0.9333,
        0.9392,
    ),
    "arms": (
        "drtmle_mar_multi_arm",'''),
])

edit("tests/studies/clustered_crossfit_ltmle.py", [
    ('''the same finite-sample shortfall of a cluster multiplier band. So the record is ``reporting``,
F28 owns the cell, and the declared run is repeated once with nothing else changed.''',
     '''which also covers below 0.95 and passes. So the record is ``reporting``, and the declared run
is repeated once with nothing else changed.

**Two facts recorded after the re-run.** The declared route named F28 as the owner. The
diagnosis matched the reading of the ``band-finite-sample`` owner instead: the oracle band also
covers below 0.95 (0.9392), and the package critical value explains less of the shortfall than
the oracle band shows. R ``lmtp`` shows the same pointwise shortfall on the same draws (SE ratio
0.978 to 1.000). So ``band-finite-sample`` owns the cell, and no verdict, margin or budget moved.
The re-run reused the R ``lmtp`` rows that the first run wrote, with
``{RE_RUN}``, and refit the Python and property phases. The red cell reads no R input.'''.replace("{RE_RUN}", RE_RUN)),
])

edit("docs/technical-reference/method-evidence/clustered-cross-fitted-longitudinal-tmle.md", [
    ('''record moved to `reporting` before one re-run, as the route declared.
[F28](../../roadmap.md#f28-finite-sample-limits-of-clustered-intervals) owns the red cell.''',
     f'''record moved to `reporting` before one re-run, as the route declared. The re-run reused the R
`lmtp` rows of the first run (`{RE_RUN}`) and refit the Python and property phases. The red cell
reads no R input. The route named F28 as the owner. The diagnosis matched the reading of the
[`band-finite-sample`](../../roadmap.md#red-cell-owners) owner, which now holds the cell.'''),
    ('''| `clustered_regimens__simultaneous_band` | the band covered 0.9333, with a 99% interval from 0.919 to 0.946, against the band 0.92 to 0.98. Its mean critical value is 2.387 against the design oracle 2.409. The max-t statistic has a 95% quantile of 2.50, because the five pointwise SE ratios read 0.976 to 0.997 at 100 clusters. With the oracle critical value the band covers 0.939. The point-treatment clustered band of the [default-band study](default-simultaneous-bands.md) reads 0.938 at 200 clusters. The diagnosis found no defect in the band construction |''',
     '''| `clustered_regimens__simultaneous_band` | the band covered 0.9333, with a 99% interval from 0.919 to 0.946, against the band 0.92 to 0.98. Its mean critical value is 2.387 against the design oracle 2.409. The max-t statistic has a 95% quantile of 2.50, because the five pointwise SE ratios read 0.976 to 0.997 at 100 clusters. R `lmtp` reads the same pointwise shortfall on the same draws, with SE ratios 0.978 to 1.000. With the oracle critical value the band covers 0.939, so the multiplier explains a small part of the shortfall. The point-treatment clustered band of the [default-band study](default-simultaneous-bands.md) also covers below 0.95 at 200 clusters, 0.938, and passes. The diagnosis found no defect in the band construction. `tests/unit/test_band_shortfall_reading.py` rebuilds the reading |'''),
])

edit("docs/technical-reference/longitudinal-tmle.md", [
    ("and F28 owns that cell. The", "and the `band-finite-sample` owner holds that cell. The"),
])

edit("docs/technical-reference/method-evidence/validation-grid.md", [
    ("the cluster multiplier band is red under `F28`]", "the cluster multiplier band is red under `band-finite-sample`]"),
])

road = Path("docs/roadmap.md")
s = road.read_text(encoding="utf-8")
o = "| `band-finite-sample` | the `simultaneous_coverage/all_reported__simultaneous_band` cell of `canonical-ltmle-survival`, and the `categorical_ltmle__simultaneous_band`, `categorical_ltmle_crossfit__simultaneous_band` and `cde_z0__simultaneous_band` cells of `default-simultaneous-bands` |"
n = "| `band-finite-sample` | the `simultaneous_coverage/all_reported__simultaneous_band` cell of `canonical-ltmle-survival`, the `categorical_ltmle__simultaneous_band`, `categorical_ltmle_crossfit__simultaneous_band` and `cde_z0__simultaneous_band` cells of `default-simultaneous-bands`, and the `clustered_regimens__simultaneous_band` cell of `clustered-cross-fitted-ltmle` |"
assert s.count(o) == 1
s = s.replace(o, n)
road.write_text(s, encoding="utf-8", newline="\n")
print("ok")
