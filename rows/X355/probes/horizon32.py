"""The two registered long-horizon sizes where U > 0: U*sqrt(n) and, with the fitted level SE of the study's fit on the first draws, B."""
import sys, warnings; warnings.filterwarnings("ignore")
import proto2 as proto, numpy as np
from cleverly.longitudinal import sequential as S
from tests.studies import long_horizon_common as C, long_horizon_properties as P
proto.MODE="iter"; tag,name,N,M=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
f=next(x for x in P.fit_sets(tag) if x.name==name); v=[];b=[]
class Stop(BaseException): pass
p=S.preflight_policy_support
for r in range(N):
    fit=r<M
    def g(*x):
        p(*x)
        if not fit: raise Stop
    S.preflight_policy_support=g; proto.LOG.clear()
    try:
        R=C.fit(P.draw((tag,name,r,1,f.n)),f.K,f.m,("low","mix"))
        e=R.estimates["ey_regimen[mix]"]; c=R.estimates["ate_regimen[mix vs low]"]; s=(e.psi*(1-e.psi))**.5
        b.append((s/e.plugin_std_error/f.n**.5,s/c.plugin_std_error/f.n**.5))
    except Stop: pass
    v.append(max(u*n**.5 for a,u,n in proto.LOG))
v=np.array(v); k=np.median(b,0); print(name,f.n,"draws",N,"U√n>=.5",np.mean(v>=.5),"max",v.max().round(2),"B/(U√n) level, contrast",k.round(2),"B>=.5",np.mean(v*k.max()>=.5),"max B",(v.max()*k.max()).round(2))
