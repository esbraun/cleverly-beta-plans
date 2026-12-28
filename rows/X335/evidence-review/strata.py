"""Smallest arm stratum in any pair's complement, and pairs whose own rules lose their followers."""
import numpy as np, regimen_copy as R, run_copy as C, itertools
for law,n,V in (("rare",2000,10),("null",500,5),("rare",500,5)):
    R.set_law(**C.LAWS[law]); low=[]; one=0
    for i in range(400):
        x=R.L.draw(n,i); f=np.random.default_rng([i,335]).permutation(np.arange(n)%V); ok=(x.C2==1).to_numpy(); m=n; o=False
        for a,b in itertools.product((0,1),repeat=2):
            s=ok&(x.A1==a).to_numpy()&(x.A2==b).to_numpy(); y=np.nan_to_num(x.Y.to_numpy())
            for u,v in itertools.combinations(range(V),2):
                t=s&(f!=u)&(f!=v); m=min(m,t.sum()); o|=t.sum()>0 and y[t].min()==y[t].max()
        low.append(m); one+=o
    print(law,n,V,"smallest complement stratum: min",min(low),"median",np.median(low),"samples with an empty one",np.mean(np.array(low)==0),"with a one-class stratum",one/400)
