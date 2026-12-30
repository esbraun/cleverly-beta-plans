"""Checks of ratio_hidden.py on the records of fitted regimens (X334's build). At (1, -1) it equals `hidden_variance`, and the groups' amounts sum
to the residual part of the ratio's curve when both policies share one residual."""
import sys,warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from cleverly.inference._hidden import hidden_variance
from ratio_hidden import hidden,groups
from ratio_nodes_package import fit
def curve(one,zero,b1,b0):
    p=one.population;t=0.
    for r,b in((one,b1),(zero,b0)):
        h=p.weights.copy()
        for k,q in enumerate(p.nodes):
            from cleverly.inference._hidden import _follower_ratio as F
            h=h*np.where(q.active,F(r.chances[k],q),1.);t=t+b*np.where(q.active,h*r.residuals[k],0.)
    return t
if __name__=="__main__":
    worst=[0,0]
    for s,kind in((1,"any"),(1361,"any"),(5,"part"),(3,"cancel"),(8,"static"),(9,"part"),(12,"part")):
        for K in(2,3):
            r,a,b,_=fit(K,s,1,kind,0)
            if r is None or min(r.estimates[a].psi,r.estimates[b].psi)<=0: print(K,s,kind,"no ratio");continue
            x,y=r.estimates[a]._record,r.estimates[b]._record;d=hidden_variance(x,y,.05);h=hidden(x,y,1.,-1.);b1,b0=1/r.estimates[a].psi,-1/r.estimates[b].psi
            G=groups(x,y,b1,b0,.05);t=sum(e for _,e,_,_ in G);c=curve(x,y,b1,b0);V=r.ratio(a,b)._default_variance()
            print(K,s,kind,"difference: X334 %.6e here %.6e |"%(d,h),"curve and groups: largest gap over largest value %.1e |"%(abs(t-c).max()/abs(c).max()),"log ratio, SE factor %.3f"%np.sqrt(1+hidden(x,y,b1,b0)/V))
