"""The three raised keys at 39 equal clusters: stochastic_mean by the study's own reading.
python finished_repeat_floors.py OUT DESIGN FAMILY FIRST LAST JOBS   (run in the checkout, appends per block)"""
import os, sys, time, warnings
for k in ("OMP","OPENBLAS","MKL"): os.environ.setdefault(f"{k}_NUM_THREADS","1")
sys.path[:0] = ["src", "."]; warnings.simplefilter("ignore")
from concurrent.futures import ProcessPoolExecutor
import pandas as pd
from tests.studies import few_cluster_longitudinal_designs as S
J, SIZE = 39, "equal40"
def one(key):
    dn, fam, rep = key; d = S.law.DESIGNS_BY_NAME[dn]
    fr = S.law.draw(d, J, SIZE, S.draw_seed(dn, SIZE, J, rep, S.PROPERTY_STREAM), latent="scaled")
    m = next(m for m in S.estimands(dn) if m.kind == "stochastic_mean")
    try: r, _ = S.fit_draw(d, fr, J, fam, "estimated")
    except Exception as e: return dict(design=dn, family=fam, i=rep, error=repr(e)[:200])
    e = r.estimates[m.name]; q = S.readings(e, J)[S.floor.REFERENCE_ARM]; half = q.critical * float(e.plugin_std_error)
    hit = abs(e.psi - S.estimand_truths(dn)[m.name]) <= half
    old = max(r._max_truncated(f)[0] for f in r.fits.values() if f.regimen.label == m.regimen) > .05
    return dict(design=dn, family=fam, i=rep, status=str(e.inference), shown=bool(e.supplies_inference), hit=bool(hit), covered=bool(hit and e.supplies_inference), old_withheld=bool(old), ratio=e.bound_ratio, reach=e.omission_reach)
if __name__ == "__main__":
    out, dn, fam, a, b, jobs = sys.argv[1:]; t = time.time()
    with ProcessPoolExecutor(int(jobs)) as p: d = pd.DataFrame(p.map(one, [(dn, fam, i) for i in range(int(a), int(b))], chunksize=5))
    d.to_parquet(out)
    print(dn, fam, len(d), d.get("error", pd.Series(dtype=object)).notna().sum(), d.drop(columns=["design","family","i","status","error"], errors="ignore").astype(float).mean().round(4).to_dict(), "%.0fs" % (time.time() - t))
