from pathlib import Path

ROOT = Path(r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13/tests/studies")
RULE = (
    "Every red cell is diagnosed before it is routed.  A genuine defect (an algorithm\n"
    "defect, an inconsistent estimator, or a test or design bug that makes the cell measure the\n"
    "wrong thing) is fixed and re-run under a fresh declaration commit that records the change.\n"
    "Nothing changes to make a cell easier to pass: no margin, budget, law or cell moves.\n"
)


def edit(name: str, old: str, new: str) -> None:
    p = ROOT / name
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == 1, (name, old[:60])
    p.write_bytes(s.replace(old, new).encode("utf-8"))


edit(
    "canonical_point_survival.py",
    """Publication policy is ``reporting``.  The red-cell route was declared before any run.  A red
band cell is owned by ``band-finite-sample``, a red clustered cell by the X24/X25 cluster owner
that applies, and any other red cell by ``X13-finite-sample``, which closes when a
re-declared cell passes.  A replication that raises is never redrawn: a failed replication
fails the run.  No budget, margin, law, learner or seed changes after a verdict is seen.
""",
    "Publication policy is ``reporting``.  The red-cell route was declared before any run.\n"
    + RULE
    + """A finite-sample red with no defect stays published red: a band cell under
``band-finite-sample``, a clustered cell under the X24/X25 cluster owner that applies, and any
other cell under ``X13-finite-sample``, which closes when a re-declared cell passes.  A
replication that raises is never redrawn: a failed replication fails the run.
""",
)
edit(
    "canonical_point_survival_crossfit.py",
    """Publication policy is ``reporting``.  The red-cell route was declared before any run: a red
band cell is owned by ``band-finite-sample``, and any other red cell by ``X13-finite-sample``.
A replication that raises is never redrawn: a failed replication fails the run.
""",
    "Publication policy is ``reporting``.  The red-cell route was declared before any run.\n"
    + RULE
    + """A finite-sample red with no defect stays published red: a band cell under
``band-finite-sample``, and any other cell under ``X13-finite-sample``.  A replication that
raises is never redrawn: a failed replication fails the run.
""",
)
edit(
    "canonical_point_survival_policies.py",
    """Publication policy is ``reporting``.  The red-cell route was declared before any run: a red
paired ``lmtp`` row is owned by the X12 owner of that comparator, and any other red cell by
``X13-finite-sample``.  A replication that raises is never redrawn: a failed replication fails
the run.
""",
    "Publication policy is ``reporting``.  The red-cell route was declared before any run.\n"
    + RULE
    + """A red paired ``lmtp`` row with no defect stays published red under an owner row named
for its diagnosed reading, as ``RM18-comparator-density`` is.  Any other red cell with no
defect stays published red under ``X13-finite-sample``.  A replication that raises is never
redrawn: a failed replication fails the run.
""",
)
