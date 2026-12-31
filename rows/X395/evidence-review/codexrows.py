# the plan's own committed draws, with the plan's switch and side but today's t
import sys; sys.path.insert(0,".")
sys.argv=["x"]
from compare import *
print("law sup old plan mine | all old plan mine | len plan mine | rej old plan mine | maxtail mine")
for k in "rare rare_r trial trial_15 trial_15b small wide tiny common near reverse weak upper edge high".split():
    x,n=evaluate(k,"three"); ref=x.ref.fillna(np.inf); q=t.ppf(.975,ref); y=np.log(x.psi)
    a=np.where(x.on,x.acc,0)*K; l=y-x.se*(q+np.maximum(0,-a))-x.margin; h=y+x.se*(q+np.maximum(0,a))+x.margin
    T=np.log(x.truth); hit=(l<=T)&(h>=T); u=x.sup
    L,H=np.log(x.lo),np.log(x.hi)
    print(k,u.sum(),*(round(v,4) for v in (x.hit[u].mean(),x.new[u].mean(),hit[u].mean(),x.hit.sum()/n,x.new.sum()/n,hit.sum()/n,x.len.mean(),((h-l)/(H-L)).mean(),x.oldrej.mean(),x.rej.mean(),((l>0)|(h<0)).mean(),max((l>T).mean(),(h<T).mean()))))
