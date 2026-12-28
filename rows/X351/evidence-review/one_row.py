"""One row of weight 1e-6 carries a feature alone; the other residuals cancel. Coded V + m. Score formed raw, by row means, or in the whitened basis."""
import sys;sys.path[:0]=["../evidence"]
import tiny_weight,means,direct,numpy as np,prototype as P
n=500;q=np.full(n,.5);w=np.ones(n);w[0]=1e-6;a=(-1.)**np.arange(n);init=tiny_weight.InitialFit(q,{1.:q,0.:q})
y0=q.copy();y0[2:]+=a[2:]*np.repeat([.25,-.25],249)
y1=q.copy();y1[0]+=2e-9
for name,y in(("cancelling",y0),("residual 2e-9",y1)):
    for m in(0,1,1.1,1.2,1.3,1.4,2,5):
        X=np.column_stack([np.ones(n),m+(np.arange(n)==0)]);H=2*X*a[:,None]
        sm=tiny_weight.Submodel(H,{1.:2*X,0.:-2*X},("a","b"),"effect_modification");o=[]
        for t in(tiny_weight,means,direct):
            for f in(0,1e-13):
                t.FLOOR=f;r=t.solve(y,init,sm,w);o.append((bool(r[1]),r[2],f"{y[0]-r[0].observed[0]:.0e}"))
        s=P.shipped(y,init,sm,w,warn=False);print(name,m,*o,"shipped",s.converged,s.n_iter)
