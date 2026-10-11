p = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-rm40a/src/cleverly/inference/influence.py"
s = open(p, encoding="utf8").read()
reps = [
    (
        """    efficient there.  So a doubly-robust interval is one entitled to be believed under weaker
    conditions -- not a narrower one, and not an efficient one.""",
        """    efficient there.  So a doubly-robust interval is not a narrower one and not an efficient
    one.  With one nuisance wrong it is valid only in the cases
    ``docs/technical-reference/dr-tmle/theorem.md`` lists.""",
    ),
    (
        """    #: but the price of an interval that survives one bad nuisance -- and leaving it out""",
        """    #: but the term the extra score equations remove from the curve -- and leaving it out""",
    ),
    (
        r"""    :math:`Q_r = \bar Q_0 - \bar Q^*` cancel.  That is what "an interval valid when only one
    nuisance is consistent" means, written as an identity, and
    ``tests/unit/test_influence_gateaux_drtmle.py`` checks it""",
        r"""    :math:`Q_r = \bar Q_0 - \bar Q^*` cancel.  The identity holds because the consistent
    nuisance separates every cell of ``tests/discrete_law.py``.  On a continuous law the
    conditioning term of ``docs/technical-reference/dr-tmle/theorem.md`` can remain
    (``tests/unit/test_conditioning_remainder_drtmle.py``).
    ``tests/unit/test_influence_gateaux_drtmle.py`` checks the identity""",
    ),
]
for a, b in reps:
    assert s.count(a) == 1, a[:70]
    s = s.replace(a, b)
open(p, "w", encoding="utf8", newline="\n").write(s)
print("ok")
