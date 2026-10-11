from pathlib import Path

p = Path("tests/unit/test_inference_status_registry.py")
s = p.read_text(encoding="utf-8")


def sub(old: str, new: str) -> None:
    global s
    assert s.count(old) == 1, old
    s = s.replace(old, new)


sub(
    '''#: here. The order is the row order of the status table in ``inference.md``: the two collaborative
#: statuses, the estimated weight of a guarded DR-TMLE fit, and then the two cluster statuses.
PRECEDENCE = (
    "working_mechanism_plugin",
    "generated_design_plugin",
    "estimated_weight_plugin",
    "unequal_cluster_plugin",
    "few_cluster_plugin",
)''',
    '''#: here. The order is the row order of the status table in ``inference.md``: the two collaborative
#: statuses, the estimated weight of a guarded DR-TMLE fit, and then the cluster status.
PRECEDENCE = (
    "working_mechanism_plugin",
    "generated_design_plugin",
    "estimated_weight_plugin",
    "few_cluster_plugin",
)''',
)
start = s.index("class TestTheFewClusterThreshold:")
end = s.index('        assert written == ["FEW_CLUSTER_THRESHOLD: Final[int] = 40"]\n') + len(
    '        assert written == ["FEW_CLUSTER_THRESHOLD: Final[int] = 40"]\n'
)
s = (
    s[:start]
    + '''class TestTheFewClusterThreshold:
    """The two constants hold the threshold and the floor, and the text is formatted from them."""

    def test_the_threshold_is_the_sourced_count(self) -> None:
        # Nugent et al. (2024), Section 2.2: "fewer than 40 clusters randomized (N < 40)".
        assert _inference_status.FEW_CLUSTER_THRESHOLD == 40

    def test_the_floor_gives_two_degrees_of_freedom(self) -> None:
        assert _inference_status.MINIMUM_INTERVAL_CLUSTERS - 2 == 2

    def test_the_reason_states_the_floor_and_the_threshold_it_applies(self) -> None:
        threshold = _inference_status.FEW_CLUSTER_THRESHOLD
        floor = _inference_status.MINIMUM_INTERVAL_CLUSTERS
        reason = NON_INFERENTIAL["few_cluster_plugin"].reason
        assert (
            f"when it reads fewer than {floor} clusters with positive weight mass, "
            "in the fit or in one reported baseline stratum"
        ) in reason
        assert f"Below {threshold} such clusters" in reason
        assert f"fewer than {threshold}" in _inference_status.T_REFERENCE_NOTE
        assert f"fewer than {threshold}" in _inference_status.NO_T_REFERENCE_BANDS

    @pytest.mark.parametrize(
        ("literal", "constant"),
        [
            ("40", "FEW_CLUSTER_THRESHOLD: Final[int] = 40"),
            ("4", "MINIMUM_INTERVAL_CLUSTERS: Final[int] = 4"),
        ],
    )
    def test_no_count_is_written_by_hand_in_the_module(self, literal: str, constant: str) -> None:
        """Each literal appears once, on its constant, so the text cannot drift from it."""
        source = Path(_inference_status.__file__).read_text(encoding="utf-8")
        code = [line for line in source.splitlines() if not line.lstrip().startswith("#")]
        written = [line for line in code if re.search(rf"\\b{literal}\\b", line)]
        assert written == [constant]
'''
    + s[end:]
)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
