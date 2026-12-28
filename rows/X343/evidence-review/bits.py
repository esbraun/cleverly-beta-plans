"""Digest of every number of refit and plain hazard fits, to compare a checkout with a patched one."""
import sys; sys.path.insert(0,sys.argv[1])
import hashlib,io,contextlib
with contextlib.redirect_stdout(io.StringIO()): import combos
for rep in (None,'linearized','refit'):
    for law,seed in (('cr-2_40_1000_.35_1_1-identity',7),('cr-3_24_1000_.15_.3_1-identity',1)):
        r=combos.make(rep)(law,seed); h=hashlib.sha256()
        for k,e in r.estimates.items():
            h.update(repr((k,e.psi,e.plugin_std_error,e.inference,e.reference_df,e.score_offset,[(d.deciding_df,d.row_count) for d in e.deciding])).encode()); h.update(e.influence_curve.tobytes())
        print(rep,law,h.hexdigest()[:16])
