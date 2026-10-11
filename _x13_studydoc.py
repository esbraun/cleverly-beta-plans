from pathlib import Path

ROOT = Path(r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")


def edit(rel: str, old: str, new: str) -> None:
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == 1, (rel, old[:70])
    p.write_bytes(s.replace(old, new).encode("utf-8"))


edit(
    "tests/studies/canonical_point_survival.py",
    """none of them (``point_survival_properties``).

Publication policy is ``reporting``.""",
    """none of them (``point_survival_properties``).

**The initial estimate is not one quantity on the two sides.**  Here ``initial_estimate`` is
the mean of the node-1 regression, which is fitted on pseudo-outcomes that the later nodes
already targeted.  The ``survtmle`` value is a second call with ``Gcomp=TRUE``, the fully
untargeted recursion.  The two coincide at visit 1, which has no later node, and differ at
later visits.  The paired rows compare the targeted estimates only, so the initial columns are
context and enter no verdict.

Publication policy is ``reporting``.""",
)
edit(
    "tests/studies/canonical_point_survival_policies.py",
    """read under the default margins.

Publication policy is ``reporting``.""",
    """read under the default margins.

**The initial estimate is one quantity on the two sides.**  Here ``initial_estimate`` is the
mean of the node-1 regression at the plan's treatment, fitted on pseudo-outcomes that the
later nodes already targeted.  The ``lmtp`` value is its first regression predicted at the
shifted treatment, which ``lmtp`` also fits on the targeted later nodes.  It enters no verdict.

Publication policy is ``reporting``.""",
)
