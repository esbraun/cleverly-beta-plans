from pathlib import Path


def edit(path, pairs):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for o, n in pairs:
        assert s.count(o) == 1, (path, o[:70])
        s = s.replace(o, n)
    p.write_text(s, encoding="utf-8", newline="\n")


edit("tests/studies/few_cluster_crossfit_ltmle.py", [
    ('on a t reference at 10 to 30 clusters.', 'on a t reference at 20 and 30 clusters.'),
    ('''#: The declared grid. 4 to 9 clusters take ``"few_cluster_plugin"``, and F28 records that no
#: cross-fitted cell measures them. A grid cell with any failure in the declared failure-only
#: probe (:data:`FAILURE_PROBE`) is dropped before the run and becomes an F28 limit.
CLUSTER_COUNTS = (10, 20, 30)''', '''#: The declared grid. 4 to 9 clusters take ``"few_cluster_plugin"``. A grid cell with any
#: failure in the declared failure-only probe is dropped before the run and becomes an F28 limit.
#: The probe of 2,000 draws per cell found 3 failures at ``equal40``, 10 clusters, and 8 at
#: ``unequal40``, 10 clusters, and none at 20 or 30, so both 10-cluster cells are dropped. No
#: cross-fitted cell measures 4 to 19 clusters, and F28 records that.
CLUSTER_COUNTS = (20, 30)
#: The failure-only probe record: failed fits out of :data:`FAILURE_PROBE_DRAWS` per declared
#: cell, on the cell's own first streams, recorded before the declaration.
FAILURE_PROBE = {
    "equal40/J10": 3,
    "equal40/J20": 0,
    "equal40/J30": 0,
    "unequal40/J10": 8,
    "unequal40/J20": 0,
    "unequal40/J30": 0,
}'''),
])
edit("tests/studies/few_cluster_crossfit_properties.py", [
    ("with ``J`` in 10, 20 and 30, of", "with ``J`` in 20 and 30, of"),
    ("five whole-cluster\nfolds, so a validation fold holds 2 to 6 clusters.", "five whole-cluster\nfolds, so a validation fold holds 4 to 6 clusters."),
])
edit("tests/studies/evidence/descriptions.py", [
    ("_CROSSFIT_FEW_CLUSTER_COUNTS = (10, 20, 30)", "_CROSSFIT_FEW_CLUSTER_COUNTS = (20, 30)"),
])
edit("docs/technical-reference/longitudinal-tmle.md", [
    ("measures the $t$ reference at 10, 20 and 30 clusters.", "measures the $t$ reference at 20 and 30 clusters."),
    ('''| 4 to 9 clusters | the fit takes `"few_cluster_plugin"`, and no cross-fitted study measures that range.''',
     '''| 4 to 19 clusters | below 10 the fit takes `"few_cluster_plugin"`. From 10 to 19 it reports $t$ intervals that no cross-fitted study measures: a probe of 2,000 draws at 10 clusters found 3 and 8 draws that admit no fit, and the harness refuses a cell that loses a replication.'''),
])
edit("tests/canonical/few_cluster_crossfit_ltmle/README.md", [
    ("crosses 10, 20 and 30 clusters", "crosses 20 and 30 clusters"),
])
edit("tests/unit/test_clustered_crossfit_ltmle_design.py", [
    ('''        # 4 is the status floor of the package, and below 10 every fit takes the status: the
        # grid starts at the interval floor.
        assert min(few.CLUSTER_COUNTS) == 10''', '''        # The declared probe dropped both 10-cluster cells.
        assert few.CLUSTER_COUNTS == (20, 30)'''),
])
print("ok")
