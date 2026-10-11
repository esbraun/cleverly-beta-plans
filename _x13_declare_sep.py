from pathlib import Path

ROOT = Path(r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13/tests/studies")

COMMON = (
    "**A separated fit keeps its last iterate.**  ``QuasiBinomialGLM`` keeps its last iterate,\n"
    "with ``QuasiBinomialSeparationWarning``, when its coefficients diverge while its deviance\n"
    "settles by R's ``glm.control`` rule.  R's ``glm`` returns such a fit with a warning, and the\n"
    "comparator fits ``glm``.  A fit whose deviance has not settled still raises and fails the run.\n"
)
TEXT = {
    "canonical_point_survival.py": COMMON
    + "The first declared run stopped on replication 189 of ``competing``, where the coefficient\n"
    "of ``W1`` diverged at a node with no event of one cause in one ``W1`` cell, and it published\n"
    "nothing.  A failure-only scan of every declared primary replication, which read no estimate,\n"
    "then found such a fit in replications 189, 1,008, 1,302 and 1,398 of ``competing`` and no\n"
    "failed fit.  Their rows are kept and read as every other row.\n",
    "canonical_point_survival_crossfit.py": COMMON
    + "A failure-only scan of every declared primary replication, which read no estimate, found no\n"
    "such fit and no failed fit.\n",
    "canonical_point_survival_policies.py": COMMON
    + "A failure-only scan of every declared primary replication, which read no estimate, found\n"
    "one such fit, in the ``mtp`` scenario, and no failed fit.  Its rows are kept and read as\n"
    "every other row.\n",
}

for name, text in TEXT.items():
    p = ROOT / name
    s = p.read_text(encoding="utf-8")
    anchor = "Publication policy is ``reporting``."
    assert s.count(anchor) == 1, name
    s = s.replace(anchor, text + "\n" + anchor)
    p.write_bytes(s.encode("utf-8"))
