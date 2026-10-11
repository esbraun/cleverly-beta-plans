from pathlib import Path

ROOT = Path(r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")


def edit(rel: str, old: str, new: str) -> None:
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == 1, (rel, old[:70])
    p.write_bytes(s.replace(old, new).encode("utf-8"))


SEQ = "src/cleverly/longitudinal/sequential.py"
s = (ROOT / SEQ).read_text(encoding="utf-8")
start = s.index("def constant_target(target: FloatArray, fitted_on: BoolArray) -> float | None:")
end = s.index("\n\n\n", start)
s = s[:start] + '''def constant_target(target: FloatArray, fitted_on: BoolArray) -> float | None:
    """``0.0`` or ``1.0`` when ``target`` holds that one value on ``fitted_on``, else ``None``.

    A node whose regression rows all hold 0, such as a grid node at which no follower had
    the event, or all hold 1, has that value as its maximum-likelihood regression and fits
    no learner.  The nuisance report shows ``LONGITUDINAL_CONSTANT_TARGET`` in place of its
    row.  A constant strictly inside ``(0, 1)``, such as an intercept-only regression carried
    back from a later node, is not read here: the learner fits it and the fluctuation moves
    it as any prediction, so a fit that never refused keeps its numbers bit for bit.
    """
    values = np.unique(np.asarray(target, dtype=float)[np.asarray(fitted_on, dtype=bool)])
    if values.size == 1 and values[0] in (0.0, 1.0):
        return float(values[0])
    return None''' + s[end:]
(ROOT / SEQ).write_bytes(s.encode("utf-8"))

edit(
    SEQ,
    """        # Every row the regression is fitted on has one target value, such as a grid node at
        # which no follower had the event.  The maximum-likelihood regression is that value,
        # so the node fits no learner, and the node's score is zero at that prediction.""",
    """        # Every row the regression is fitted on holds 0, such as a grid node at which no
        # follower had the event, or every row holds 1.  The maximum-likelihood regression is
        # that value, so the node fits no learner, and the node's score is zero there.""",
)

M = "src/cleverly/longitudinal/msm.py"
edit(
    M,
    """            # A cell whose followers all hold 0 or 1, such as a node with no event, has that
            # value as its regression.  The pooled logistic fluctuation would first move it
            # into its bounds, so such a cell is refused.  A constant inside (0, 1), such as
            # an intercept-only regression carried back, fluctuates as any prediction does.
            pinned = sorted(
                {
                    model.cells[k].label
                    for k in live
                    if (value := constant_target(prepared[k].pseudo_outcome, prepared[k].fitted_on))
                    is not None
                    and not 0.0 < value < 1.0
                }
            )""",
    """            # A cell whose followers all hold 0 or all hold 1, such as a node with no event,
            # has that value as its regression.  The pooled logistic fluctuation would first
            # move it into its bounds, so such a cell is refused.
            pinned = sorted(
                {
                    model.cells[k].label
                    for k in live
                    if constant_target(prepared[k].pseudo_outcome, prepared[k].fitted_on)
                    is not None
                }
            )""",
)

V = "src/cleverly/validation/longitudinal.py"
edit(
    V,
    """            if np.unique(np.asarray(target, dtype=float)[mask]).size == 1:""",
    """            if constant_target(target, mask) is not None:""",
)
edit(
    V,
    """#: Every follower at the node holds one target value, such as a grid node at which no
#: follower had the event.  The node's regression is that value, so no learner ran.
LONGITUDINAL_CONSTANT_TARGET = "every follower holds one target value, regression is that value"
""",
    """#: Every follower at the node holds 0, such as a grid node at which no follower had the
#: event, or every follower holds 1.  The node's regression is that value, so no learner ran.
LONGITUDINAL_CONSTANT_TARGET = "every follower holds 0, or every one holds 1; regression is that"
""",
)
