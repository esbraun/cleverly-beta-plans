root = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-rm40a/"
path = "tests/unit/test_remainder_drtmle.py"
a = """    remainder, so the pair subtracts it twice.  On a continuous law each projection is onto
    the coarser :math:`\\sigma`-algebra of one estimated nuisance, so the pair does not double
    the removal there -- which is why ``drtmle`` solves both by default."""
b = """    remainder, so the pair subtracts it twice.  With one nuisance consistent, the correction
    built from that nuisance's residual tends to zero (Benkeser et al. 2017, Appendix C), so
    the pair costs nothing asymptotically -- which is why ``drtmle`` solves both by default."""
s = open(root + path, encoding="utf8").read()
assert s.count(a) == 1
s = s.replace(a, b)
a2 = """remain (``docs/technical-reference/dr-tmle/theorem.md`` lists when it vanishes); here it is
exact arithmetic,"""
b2 = """remain (``docs/technical-reference/dr-tmle/theorem.md`` lists when it vanishes).  The pair
costs nothing asymptotically, because with one nuisance consistent the correction built from
its residual tends to zero (Appendix C).  Here it is exact arithmetic,"""
assert s.count(a2) == 1
s = s.replace(a2, b2)
open(root + path, "w", encoding="utf8", newline="\n").write(s)
print("ok")
