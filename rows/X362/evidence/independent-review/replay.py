import sys; sys.argv=["x","none","none"]
src=open("diff.py").read(); exec(src[:src.index('if __name__')])
from cleverly.estimators.serialize import dumps,loads
from cleverly.validation import longitudinal as VL, _weight_longitudinal as WL
# replay a saved fit at another bound; each fold must match the one-policy replay of that fold
for sc,ra in (("cat@1,2",None),("dose@2","classifier"),("mixed@2","density")):
    S=SCEN[sc]["sets"]
    r=loads(dumps(run(L.LTMLE,sc,S,"end",ra,{}))); refs=[loads(dumps(run(L.LTMLE,sc,{t:(p[k],)*V for t,p in S.items()},"end",ra,{}))) for k in range(V)]
    from cleverly.longitudinal.estimator import _refit_bound
    f=lambda z,b: [x for x in vars(_refit_bound(z,z.repeats[0],b)).values()]
    for b in ((r.config.g_bounds if hasattr(r.config,"g_bounds") else (.01,1.)),(.1,1.),(.3,1.)):
        try: rp=_refit_bound(r,r.repeats[0],tuple(b))
        except Exception as e: print(sc,b,type(e).__name__,str(e)[:200]); continue
        fits=lambda z: next(iter((z.fits if hasattr(z,"fits") else [v for v in vars(z).values() if isinstance(v,dict)][0]).values()))
        a=fits(rp); own=np.asarray(r.folds.assignment)
        w=max(max(abs(a.fold_estimates[k]-g.fold_estimates[k]),float(np.abs(a.influence_curve_scaled-g.influence_curve_scaled)[own==k].max())) for k in range(V) for g in [fits(_refit_bound(refs[k],refs[k].repeats[0],tuple(b)))])
        print(sc,b,"replay psi",a.psi_scaled,"fit psi",next(iter(r.fits.values())).psi_scaled,"worst gap to one-policy replays",w)
