"""Finding 3: the band that a fit builds itself under band_reference="t"."""
from common import *  # noqa
fr, rep = design(units())
for s in ({}, {"cross_fit": True, "n_folds": 2, "repeats": 3}):
    for terms in (("V", "X"), ("V",)):
        r = point(fr, rep, terms=terms, band_reference="t", simultaneous=True, **s); v = "cate_projection[V]"
        print(terms, bool(s), describe(r.estimates[v])); b = r.simultaneous
        print("   band", None if b is None else (b.bands[v], b.reference_df))
