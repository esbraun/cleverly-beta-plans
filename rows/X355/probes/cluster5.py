"""few_cluster_longitudinal_designs, k3_l3 designs: screen draws for an empty history, fit those with the study's own fits, and judge EVERY estimate
that the study declares (estimands()), including the contrasts it composes itself (compose()), by its own clustered standard error. Only the shifts of
the regimens, cause and horizon that the estimand names are added. cluster5.py DESIGNSUFFIXES DRAWS|FIRST:LAST CLUSTERS [out.csv]"""
import sys, warnings; warnings.filterwarnings("ignore")
import proto3 as z, proto2, numpy as np, pandas as pd, collections
from cleverly.longitudinal import sequential as S
from tests.studies import few_cluster_longitudinal_designs as D, clustered_panel_laws as law
class Stop(BaseException): pass
proto2.MODE="iter"; screen=[True]
def pf(*x):
    if screen[0]: proto2.LOG.clear(); proto2.patched(*x); raise Stop
    return z.cap(*x)
S.preflight_policy_support=pf
a0,b0=([0]+[int(v) for v in sys.argv[2].split(':')])[-2:]; N=b0-a0; R=[]   # DRAWS or FIRST:LAST
for name in D.S_L2.designs:
    de=law.DESIGNS_BY_NAME[name]
    if de.continuous or not name.startswith("k3_l3") or name.split("_",2)[2] not in sys.argv[1].split(","): continue
    for sizes in ("equal40","unequal40"):
      for J in map(int,sys.argv[3].split(",")):
        emp=0; err=collections.Counter()
        for r in range(a0,b0):
            d=law.draw(de,J,sizes,D.draw_seed(name,sizes,J,r,"property")); d=d[0] if isinstance(d,tuple) else d
            screen[0]=True; k=law.columns(de); o=k.pop("outcome")
            try: D.subject(de,J,"ltmle_in_sample","known").fit(d,outcome=o,id=law.ID,**k)
            except Stop: pass
            except Exception as e: err["screen "+type(e).__name__]+=1; continue
            if not any(u>0 for _,u,_ in proto2.LOG): continue
            emp+=1; screen[0]=False
            for fit in D.fits_of(de,J):
                try: res,dropped=D.fit_draw(de,d,J,D.family_of(fit),D.mechanism_of(fit))
                except Exception as e: err[fit+" "+type(e).__name__]+=1; continue
                z.MECH.update({id(x):res.repeats[0].mechanism for x in res.fits.values()}); sh={}
                for x in res.fits.values():
                    sh[(x.regimen.label,x.cause,x.horizon)]=z.unit(x).sum(1).mean()*max(x.psi_scaled*(1-x.psi_scaled),0)**.5 if z.draws(z.CAP["plans"][x.regimen.label]) else 0.
                for q in D.estimands(name):
                    if q.regimen in dropped or q.versus in dropped: continue
                    e=res.estimates.get(q.name); own=e is None
                    if own: e=D.compose(res,q)
                    b=sh[(q.regimen,q.cause,q.horizon)]+(sh[(q.versus,q.cause,q.horizon)] if q.versus is not None else 0.)
                    if b>0: R.append((name,sizes,J,r,fit,q.kind,q.name,"composed" if q.composed else "contrast" if q.versus else "mean",own,b/e.plugin_std_error if e.plugin_std_error>0 else np.inf,e.inference,e.supplies_inference))
        x=pd.DataFrame([a for a in R if a[:3]==(name,sizes,J)],columns="design sizes J draw fit kind est route own B inf shown".split())
        w=x[x.B>=.5]; print(name,sizes,"J",J,"draws",sys.argv[2],"empty",emp,"max B",x.groupby("route").B.max().round(2).to_dict(),"withheld draws by route",w.groupby("route").draw.nunique().to_dict(),"errors",dict(err),flush=True)
if len(sys.argv)>4: pd.DataFrame(R,columns="design sizes J draw fit kind est route own B inf shown".split()).to_csv(sys.argv[4],index=False)
