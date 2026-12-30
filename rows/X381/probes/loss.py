"""Pin which solve fails on the ordinary draw and what would be lost."""
from routes import *

d=frame(pattern(240,0.,1.),seed=4)
d=d.assign(S=.15+.25*d.W,Z=.08+.22*d.W**2+.02*d.S)
args,kw=capture(d,cross_fit=True,n_folds=3,scale="log_ratio")
print("ranges",d.S.min(),d.S.max(),d.Z.min(),d.Z.max())
for name,fn in [("base",base),("risk",trial),("separate calibration",cal)]:
    for u in [1.,1e-12,1e12]:
        f,data,s=args
        try:
            a=fn(f,data,{"S":u*s["S"],"Z":s["Z"]/u},**kw)
            print(name,u,a.span,a.status)
            for col,k,e in a.rows():
                if u==1. or k==slope:
                    scale=u if k==slope else 1.
                    print(k,e.support.label,e.inference,np.array([e.psi,e.std_error,*e.ci])*scale)
        except Exception as err: print(name,u,type(err).__name__,str(err)[:250])
