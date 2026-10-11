from pathlib import Path

ROOT = Path(r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")


def edit(rel: str, old: str, new: str) -> None:
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == 1, (rel, old[:70])
    p.write_bytes(s.replace(old, new).encode("utf-8"))


edit(
    "docs/technical-reference/evidence.md",
    "| a continuous dose at a held node has fast-tier evidence only (`tests/e2e/test_point_survival.py`) |",
    "| a continuous dose at a held node has fast-tier evidence only. `tests/unit/test_point_policy_mtp.py` equates a held `Shift` with `Shift(0)` at copied nodes, and `tests/unit/test_time_to_event_input.py` equates the long and wide continuous fits |",
)
edit(
    "docs/technical-reference/longitudinal-tmle.md",
    """of `rmst` take grid times, `curve()` reports the grid time in its `time` column, and `to_frame()`
adds a `time` column. A parameter name keeps the node index.
""",
    """of `rmst` take grid times, `curve()` reports the grid time in its `time` column, and `to_frame()`
adds a `time` column. A parameter name keeps the node index. `continuous_treatment=True` declares
the treatment a continuous dose. Node 1 then fits one conditional density, and a regimen is a
modified treatment policy.
""",
)
edit(
    "docs/technical-reference/longitudinal-tmle.md",
    """learner. The eligible rows are the rows at risk before the node with positive weight. On the long
layout node 1 always has this shape, because every time is at least $g_1$.""",
    """learner. The eligible rows are the rows at risk before the node with positive weight. On the long
layout node 1 always has this shape, because every censoring time is at least $g_1$.""",
)
edit(
    "docs/user-guide/longitudinal.md",
    """An event after the last grid time leaves the unit event-free at the end of the grid. `causes=`
maps each nonzero code to a cause label. Without it, codes `0` and `1` declare one event and any
other codes declare competing causes.
""",
    """An event after the last grid time leaves the unit event-free at the end of the grid. `causes=`
maps each nonzero code to a cause label. Without it, codes `0` and `1` declare one event and any
other codes declare competing causes. Declare `continuous_treatment=True` for a continuous dose,
and give each regimen as a modified treatment policy such as `Shift(0.5, cap=None)`.
""",
)
