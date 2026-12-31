"True coverage of ey1 against the risk of the thin group, for group sizes and chances. 600 draws each."
from proto import *
def f(z):
    n,s,p,b,risk,bounds,known,i=z; law,names,fit=group(n,s,p,b,risk-b,bounds,known); d,t,k=law(np.random.default_rng([77,i])); ci=fit(d,k)["ey1"].ci
    return ci[0]<=t["ey1"]<=ci[1]
if __name__=="__main__":
    with Pool(4) as P:
        for lab,a in {"5% of 2000, chance .03 (3 expected)":(2000,.05,.03,.1),"8% of 1200, chance .01 (1 expected)":(1200,.08,.01,.1),"5% of 2000, chance .08 (8 expected)":(2000,.05,.08,.1)}.items():
            print(lab,{r:round(float(np.mean(P.map(f,[(*a,r,(.005,.995),True,i) for i in range(600)],chunksize=25))),3) for r in (.1,.3,.5,.7,.9,1.)},flush=True)
