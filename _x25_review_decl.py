from pathlib import Path


def edit(path, pairs):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for o, n in pairs:
        assert s.count(o) == 1, (path, o[:80])
        s = s.replace(o, n)
    p.write_text(s, encoding="utf-8", newline="\n")


edit("tests/studies/few_cluster_crossfit_ltmle.py", [
    ('''#: The failure-only probe record: failed fits out of :data:`FAILURE_PROBE_DRAWS` per declared
#: cell, on the cell's own first streams, recorded before the declaration.
FAILURE_PROBE = {''',
     '''#: The failure-only probe record: failed fits per declared cell, recorded before any run. The
#: first probe read the first :data:`FAILURE_PROBE_DRAWS` streams of each cell. A second probe
#: read streams 2,000 to 3,999 of each kept cell, so every declared property stream is probed,
#: and found no failure. If a failure still occurs in the run, that cell is dropped to F28 and
#: the run repeats without it, with no other change.
FAILURE_PROBE = {'''),
    ('''    "unequal40/J30": 0,
}''', '''    "unequal40/J30": 0,
}
#: The second probe: failed fits on streams 2,000 to 3,999 of each kept cell.
FAILURE_PROBE_UPPER_STREAMS = {
    "equal40/J20": 0,
    "equal40/J30": 0,
    "unequal40/J20": 0,
    "unequal40/J30": 0,
}
#: Failed fits on all 1,000 declared primary streams, recorded before any run.
PRIMARY_FAILURE_PROBE = 0
#: The control design record, RM36's rule: on a design-labelled stream
#: (``stream_seed(STUDY, "design", "<sizes>/J<count>", i)``, 300 draws per cell), the mean
#: reported SE over the empirical SD of the target, for the cluster-robust and the IID SE.
CONTROL_DESIGN = {
    "equal40/J20": (1.0252, 0.6769),
    "equal40/J30": (1.0222, 0.6733),
    "unequal40/J20": (0.9429, 0.5953),
    "unequal40/J30": (0.9597, 0.5945),
}'''),
])

edit("tests/unit/test_clustered_crossfit_ltmle_design.py", [
    ('''    def test_every_cell_reads_t_with_j_minus_two(self) -> None:''',
     '''    def test_every_declared_stream_was_probed_without_failure(self) -> None:
        kept = {f"{sizes}/J{clusters}" for sizes in few.SIZE_LAWS for clusters in few.CLUSTER_COUNTS}
        assert set(few.FAILURE_PROBE_UPPER_STREAMS) == kept
        assert set(few.FAILURE_PROBE_UPPER_STREAMS.values()) == {0}
        assert few.FAILURE_PROBE_DRAWS + 2_000 == few.PROPERTY_REPLICATES
        assert few.PRIMARY_FAILURE_PROBE == 0

    def test_the_control_has_design_power(self) -> None:
        """The IID control's 99% SE-ratio upper bound sits well under its 0.80 ceiling.

        A normal approximation to the bootstrap interval of a ratio of a mean SE to an empirical
        SD at R replications: half-width ``z_0.995 * ratio / sqrt(2 R)``.
        """
        z = norm.ppf(0.995)
        for cell, (cluster_ratio, iid_ratio) in few.CONTROL_DESIGN.items():
            upper = iid_ratio * (1.0 + z / np.sqrt(2 * few.PROPERTY_REPLICATES))
            assert upper < few_properties.IID_CONTROL_CEILING - 0.05, cell
            # The positive arm reads a calibrated ratio on the same stream.
            assert 0.90 < cluster_ratio < 1.10, cell

    def test_every_cell_reads_t_with_j_minus_two(self) -> None:'''),
])
print("ok")
