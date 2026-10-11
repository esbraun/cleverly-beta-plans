root = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-rm40a/"
edits = {
    "tests/unit/test_drtmle_fit.py": [
        (
            """The statistical claim -- that the interval stays valid when one nuisance is inconsistent --
is a coverage statement and belongs in the nightly tier.""",
            """The statistical claim -- that the interval is valid under Theorem 1's conditions, and with
one nuisance inconsistent only in the cases ``docs/technical-reference/dr-tmle/theorem.md``
lists -- is a coverage statement and belongs in the nightly tier.""",
        ),
        (
            """    :math:`\\hat\\Psi`; what the reductions buy is an influence curve entitled to be believed
    when only one nuisance is consistent.""",
            """    :math:`\\hat\\Psi`; what the reductions change is the influence curve, whose interval is
    valid with one nuisance inconsistent only in the cases the contract lists.""",
        ),
    ],
    "tests/unit/test_influence_gateaux_drtmle.py": [
        (
            """*efficient* influence function at the true nuisances -- which is exactly what "an interval
valid when only one nuisance is consistent" means, and which""",
            """*efficient* influence function at the true nuisances.  That holds on a law where the
consistent nuisance separates every cell, as here; on a continuous law the conditioning term
of ``docs/technical-reference/dr-tmle/theorem.md`` can remain
(:mod:`tests.unit.test_conditioning_remainder_drtmle`).  The efficient curve is what""",
        ),
    ],
    "tests/unit/test_influence_drtmle.py": [
        (
            """The variance is the whole of what this variant buys, so the curve is the one part of it
that can be wrong in a way nothing else here would notice.""",
            """The variance is the whole of what this variant buys, and the interval it buys is valid in
the cases the contract lists.  So the curve is the one part of it that can be wrong in a way
nothing else here would notice.""",
        ),
    ],
}
for path, reps in edits.items():
    s = open(root + path, encoding="utf8").read()
    for a, b in reps:
        assert s.count(a) == 1, (path, a[:60])
        s = s.replace(a, b)
    open(root + path, "w", encoding="utf8", newline="\n").write(s)
print("ok")
