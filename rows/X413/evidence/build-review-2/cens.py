import cross as C,sys,numpy as np,pandas as pd
from unittest.mock import patch
R=C.R; import paired2; from tests.studies import clustered_panel_laws as L, few_cluster_longitudinal_designs as FS
for d in paired2.DES:
    if d.censoring=="none" and not d.name.startswith("k1"): continue
    for sz in("equal40",):
        cap={}; o=R.overlap_cautions
        def rec(w,f,s,sh=None): cap[w]=(f,s); return o(w,f,s,sh)
        fr=L.draw(d,30,sz,771)
        with patch.object(R,"overlap_cautions",rec): r,_=FS.fit_draw(d,fr,30,"ltmle_in_sample","estimated")
        for name,e in r.estimates.items():
            if not name.startswith("ey"): continue
            lab=name.split("[")[1][:-1]; th=[v for w,v in cap.items() if w==name or w.startswith(name+", ")]; F=next(f for f in r.fits.values() if f.regimen.label==lab)
            if not th: print(d.name,lab,"none",[a for a in e.assumptions if "check" in a]); continue
            if lab=="stochastic": print(d.name,lab,{w:tuple(np.round(v,3)) for w,v in cap.items() if "stoch" in w}); continue
            m=paired2.counts(F,fr,np.asarray(e.influence_curve),float(e.plugin_std_error),len(fr),d); t=min(v[0] for v in th),max(v[1] for v in th)
            if abs(t[0]/m[0]-1)>1e-6 or abs(t[1]/m[1]-1)>1e-6: print("DIFF",d.name,lab,t,m)
print("done")
