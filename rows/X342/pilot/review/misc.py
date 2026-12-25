import warnings; warnings.simplefilter('ignore')
import numpy as np
from dataclasses import replace
from hardlib import *
from cleverly import _support
rows={r.id:r for r in _support.registered_rows()}
for k in ("G08.in_sample","G08.cross_fitted","T12"): print(k,sorted(rows[k].key.family),sorted(rows[k].kinds),rows[k].kind_families,rows[k].evidence,rows[k].band_options)
g=replace(rows["G08.cross_fitted"],kind_families=(("band",frozenset({"end_of_study","regimens","static"})),))
for f in ({"end_of_study","regimens","static"},{"end_of_study","regimens","static","stochastic"},{"end_of_study","regimens"}): print(sorted(f),rows["G08.cross_fitted"].licenses("band",frozenset(f)),g.licenses("band",frozenset(f)))
# T12 edge: whole-treated clusters at 29% treated
from collections import Counter
for J,p in ((80,.5),(110,.37),(140,.29),(149,.28)):
    c=Counter()
    for s in range(60):
        r=np.random.default_rng([5,J,s]); a=(r.permutation(J)<round(p*J)).astype(int); cl=np.repeat(np.arange(J),20); w=r.normal(size=(J,2))[cl]
        u=r.uniform(.15,.65,J)[cl]+.1*a[cl]; f=L._covariate_frame(w); f["A"]=a[cl]; f["Y"]=(r.random(J*20)<u).astype(float); f["cluster"]=cl
        x=fit(f)["ate"].support; c[x.row,x.label]+=1
    print("whole",J,p,dict(c))
# 40 clusters, small clusters: does any draw qualify?
from cleverly.inference.cluster import effective_clusters
for m in (20,60,200):
    n=0
    for s in range(300):
        r=np.random.default_rng([6,m,s]); cl=np.repeat(np.arange(40),m); a=r.random(40*m)<r.uniform(.42,.58,40)[cl]
        import pandas as pd
        n+= bool(L.shares_vary(pd.DataFrame({"A":a.astype(int),"cluster":cl})) and int(np.floor(effective_clusters(cl,arms=[a,~a]).effective+.5))>=40)
    print("j40 rows",m,"qualify",n,"/300")
