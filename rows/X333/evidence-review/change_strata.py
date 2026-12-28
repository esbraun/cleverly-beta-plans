from change_common import *
x = frame([0, 1], treated=[0., 1.]).assign(S=np.arange(N) % 2)
for name, o in [("diff",contrast()),("logratio",contrast("log_ratio")),("msm",msm()),("msm_add",msm(additive=True))]:
    try: r = fit(x, n_bootstrap=60, columns={"strata":"S"}, cross_fit=False, **o).single()
    except Exception as e: print(name, type(e).__name__, str(e)[:150]); continue
    b=r.bootstrap; print(name, b.n_requested, b.n_failed, getattr(b,"n_unidentified",None))
    for n,e in r.estimates.items(): print("  ",n,e.bootstrap.ci,e.supplies_inference)
    n0=next(iter(r.estimates)); a=r.contrast(lambda t:t[0],[n0]); print("  contrast",a.bootstrap.ci, getattr(a.bootstrap,"withheld_reason",None))
