from pathlib import Path


def edit(path: str, pairs: list[tuple[str, str]]) -> None:
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (path, old[:100])
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")


edit(
    "docs/technical-reference/longitudinal-tmle.md",
    [
        (
            "| status | a replicate carries no status. The fit's status names the bootstrap columns. Under `few_cluster_plugin` the summary prints `bootstrap sd` and `percentile range` |",
            "| status | a replicate carries no status. The fit's status names the bootstrap columns. Under `few_cluster_plugin`, and on a fit with a Student $t$ reference below 40 clusters, the summary prints `bootstrap sd` and `percentile range` |",
        ),
    ],
)
edit(
    "docs/technical-reference/validation-methods.md",
    [
        (
            'or a clustered fit under `"unequal_cluster_plugin"` or `"few_cluster_plugin"` | report `unavailable`.',
            'or a clustered fit under `"few_cluster_plugin"` | report `unavailable`.',
        ),
        (
            "`tests/unit/test_simulation_summary.py` runs a study whose cluster count straddles 40. It holds",
            "`tests/unit/test_simulation_summary.py` runs a study whose cluster count straddles 4. It holds",
        ),
        (
            """`guard` and varying weights declared estimated. It also includes a clustered `TMLE` or `DRTMLE`
under `"unequal_cluster_plugin"` or `"few_cluster_plugin"`. The procedure adjusts one p-value per candidate with""",
            """`guard` and varying weights declared estimated. It also includes a clustered `TMLE` or `DRTMLE`
under `"few_cluster_plugin"`. The procedure adjusts one p-value per candidate with""",
        ),
    ],
)
print("ok")
