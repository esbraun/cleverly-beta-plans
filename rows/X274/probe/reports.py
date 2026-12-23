import runpy, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): g=runpy.run_path("requests.py")
fit=g["fit"]
def s(t,e): print(f"{t:44s} {e.psi:.10f} se={e.std_error:.10f} ci={[round(float(x),8) for x in e.ci]} {e.support.label} {e.support.row} {e.support.evidence}")
for n in (1000,999):
  import tests.studies.support_cases as c
  d=c.frame(n,seed=78021)
  for sch in ("fold","pooled"):
    a=fit(("ate","ey"),d,targeting_scheme=sch); b=fit(("ate","ey"),d,targeting_scheme=sch,cv_evaluation=False)
    for k in ("ate","ey[1]"):
        print("--",n,sch,k)
        s("cv_eval=True headline",a[k]); s("  its cv_targeting.pooled",a.cv_targeting.pooled[k]); s("  its cv_targeting.fold_evaluated",a.cv_targeting.fold_evaluated[k])
        s("cv_eval=False headline",b[k])
        if b.cv_targeting: s("  its cv_targeting.pooled",b.cv_targeting.pooled[k]); s("  its cv_targeting.fold_evaluated",b.cv_targeting.fold_evaluated[k])
