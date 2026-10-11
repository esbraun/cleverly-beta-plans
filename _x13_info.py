from pathlib import Path

ROOT = Path(r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")


def edit(rel: str, old: str, new: str) -> None:
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == 1, (rel, old[:70])
    p.write_bytes(s.replace(old, new).encode("utf-8"))


edit(
    "src/cleverly/validation/longitudinal.py",
    """#: predicts retention one, its empirical rate, and fits no learner.  The node's model row
#: stays, from the folds that did fit.
""",
    """#: predicts retention one, its empirical rate, and fits no learner.  Its held-out fold then
#: holds every censored unit at the node.  The node's model row stays, from the folds that
#: did fit.
""",
)
edit(
    "docs/technical-reference/validation-methods.md",
    "| `LONGITUDINAL_NO_CENSORING_IN_FOLD` | `censoring` at one node | one training fold had no censored unit and predicts one. The node's model row stays |",
    "| `LONGITUDINAL_NO_CENSORING_IN_FOLD` | `censoring` at one node | one training fold had no censored unit and predicts one. Its held-out fold holds every censored unit at the node. The node's model row stays |",
)
edit(
    "src/cleverly/estimators/_nuisance.py",
    """    def one_value(rows: IntArray) -> float | None:
        \"\"\"The single target value of ``rows`` with positive weight, or ``None``.\"\"\"
""",
    """    def one_value(rows: IntArray) -> float | None:
        \"\"\"The single target value of ``rows`` with positive weight, or ``None``.

        A censoring fold whose rows are all censored gets the value 0 here.  No result
        reaches that case: such a fold has no follower at the node, so the outcome
        regression's follower check refuses the fit first.
        \"\"\"
""",
)
