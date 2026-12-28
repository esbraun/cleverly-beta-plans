"""few_cluster_longitudinal_designs, k3_l3 designs: screen draws for an empty history, fit those with the study's own fits, and read B of each stochastic estimate with its own clustered standard error. cluster5.py DESIGNSUFFIXES DRAWS"""
import re, sys, warnings; warnings.filterwarnings("ignore")
import proto3 as z, proto2, numpy as np, collections
from cleverly.longitudinal import sequential as S
from cleverly.inference.influence import influence_variance
from tests.studies import few_cluster_longitudinal_designs as D, clustered_panel_laws as law
class Stop(BaseException): pass
proto2.MODE="iter"; cap=S.preflight_policy_support; screen=[True]
def pf(*x):
    if screen[0]: proto2.LOG.clear(); proto2.patched(*x); raise Stop
    return z.cap(*x)
S.preflight_policy_support=pf
NM=set(); N=int(sys.argv[2]); T=collections.defaultdict(lambda:[0,0,0,0.])
for name in D.S_L2.designs:
    de=law.DESIGNS_BY_NAME[name]
    if de.continuous or not name.startswith("k3_l3") or name.split("_",2)[2] not in sys.argv[1].split(","): continue
    for sizes in ("equal40","unequal40"):
      for J in map(int,sys.argv[3].split(",")):
        U=0; hit=collections.Counter(); mx=0.
        for r in range(N):
            d=law.draw(de,J,sizes,D.draw_seed(name,sizes,J,r,"property")); d=d[0] if isinstance(d,tuple) else d
            screen[0]=True; k=law.columns(de); o=k.pop("outcome")
            try: D.subject(de,J,"ltmle_in_sample","known").fit(d,outcome=o,id=law.ID,**k)
            except Stop: pass
            except Exception as e: hit["screen "+type(e).__name__]+=1; continue
            if not any(u>0 for _,u,_ in proto2.LOG): continue
            U+=1; screen[0]=False
            for fit in D.fits_of(de,J):
                try: res,_=D.fit_draw(de,d,J,D.family_of(fit),D.mechanism_of(fit))
                except Exception as e: hit[fit+" err"]+=1; continue
                sh={}
                for key,x in res.fits.items():
                    if z.draws(z.CAP["plans"][x.regimen.label]): sh[(x.regimen.label,x.cause,x.horizon)]=z.unit(x).sum(1).mean()*max(x.psi_scaled*(1-x.psi_scaled),0)**.5
                fl=0
                for nm,e in res.estimates.items():
                    s=sum(v for (l,cc,hh),v in sh.items() if re.search(r"(?<!\w)"+re.escape(l)+r"(?!\w)",nm) and ("@ t=" not in nm or nm.endswith(f"@ t={hh}]")) and (cc is None or str(cc) in nm))
                    if s: B=s/e.plugin_std_error; mx=max(mx,B); fl|=B>=.5; NM.add(nm)
                hit[fit]+=fl
        print(name,sizes,"J",J,"draws",N,"with an empty history",U,"draws with a withheld estimate, by fit",dict(hit),"max B",round(mx,2),flush=True)

print(sorted(NM)[:12])
