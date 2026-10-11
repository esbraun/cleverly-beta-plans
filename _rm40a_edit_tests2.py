root = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-rm40a/"
edits = {
    "tests/unit/test_oracle_reductions.py": [
        (
            """    the estimator.  That module shows on this law that one guard removes the whole first-order
    remainder at exact reductions; here""",
            """    the estimator.  That module shows on this law that one guard removes the whole first-order
    remainder at exact reductions, because the consistent nuisance separates every cell (on a
    continuous law the conditioning term of :mod:`tests.unit.test_conditioning_remainder_drtmle`
    can remain); here""",
        ),
    ],
    "tests/unit/test_remainder_drtmle.py": [
        (
            """vanish, and the estimator stops being asymptotically linear.  Doubly robust inference
(van der Laan 2014; Benkeser, Carone, van der Laan & Gilbert 2017) repairs that by
estimating the first-order part of :math:`R_2` with *reduced-dimension* regressions and
solving their score equations too.""",
            """vanish, and the estimator stops being asymptotically linear.  Doubly robust inference
(van der Laan 2014; Benkeser, Carone, van der Laan & Gilbert 2017) estimates the part of
:math:`R_2`'s first-order term that is a function of the consistent nuisance with
*reduced-dimension* regressions, and solves their score equations too.  The rest, a
conditioning term linear in the consistent nuisance's error, is zero on the laws below
because the consistent nuisance separates every cell;
:mod:`tests.unit.test_conditioning_remainder_drtmle` adds a law where it is not.""",
        ),
        (
            """**One guard removes the whole first-order remainder; two over-correct.**  That is the""",
            """**On a finite law whose consistent nuisance separates every cell, one guard removes the
whole first-order remainder; two over-correct.**  That is the""",
        ),
        (
            """whole of :math:`R_2` and subtracting both leaves :math:`-R_2`.  Asymptotically that is
harmless, because at most one of the two errors fails to vanish and so at most one projection
is non-negligible; here it is exact arithmetic,""",
            """whole of :math:`R_2` and subtracting both leaves :math:`-R_2`.  On a continuous law one
guard removes the projection on :math:`\\sigma(\\hat g)` only, and the conditioning term can
remain (``docs/technical-reference/dr-tmle/theorem.md`` lists when it vanishes); here it is
exact arithmetic,""",
        ),
        (
            """    remainder outright.  That is what "doubly robust inference" buys, in the one setting
    where it can be checked to machine precision rather than simulated.""",
            """    remainder outright.  That holds because the conditioning nuisance separates every cell;
    on a continuous law the conditioning term can remain
    (:mod:`tests.unit.test_conditioning_remainder_drtmle`).""",
        ),
        (
            """    remainder, so the pair subtracts it twice.  Asymptotically at most one of the two nuisance
    errors fails to vanish, so at most one projection is non-negligible and the pair costs
    nothing -- which is why ``drtmle`` solves both by default.""",
            """    remainder, so the pair subtracts it twice.  On a continuous law each projection is onto
    the coarser :math:`\\sigma`-algebra of one estimated nuisance, so the pair does not double
    the removal there -- which is why ``drtmle`` solves both by default.""",
        ),
        (
            """    This is the theorem's actual mechanism, and it is why the reduced regressions may be
    estimated at univariate rates however badly the primary nuisances do: what survives a
    guard is a **product** of that guard's reduced error with a primary nuisance error, so
    each factor only has to shrink at :math:`n^{-1/4}`.""",
            """    This is the theorem's mechanism for the reduced regressions' own error.  What survives a
    guard is a **product** of that guard's reduced error with a primary nuisance error only
    when the consistent nuisance's error keeps the level sets of its truth, or on a law where
    the term vanishes (H1); this law is one, because its nuisances separate every cell.
    Otherwise a term linear in that error remains
    (:mod:`tests.unit.test_conditioning_remainder_drtmle`).""",
        ),
    ],
    "tests/studies/drtmle_properties.py": [
        (
            """#: very different things happened: a second-order remainder that has not yet decayed, which is
#: what Theorem 1 predicts and leaves the interval eventually valid, or an estimator that is
#: not consistent at all.""",
            """#: very different things happened: a second-order remainder that has not yet decayed, which is
#: what Theorem 1 predicts on this law and leaves the interval eventually valid, or an estimator
#: that is not consistent at all.  The law is H1 in both branches by symmetry
#: (``tests/unit/test_drtmle_h1_symmetry.py``), so its conditioning terms vanish and the
#: one-correct cells measure second-order terms only.""",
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
