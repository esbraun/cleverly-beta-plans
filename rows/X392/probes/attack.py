from paired import *
t.mode="safe"
from cleverly.inference.results import estimate_covariance,smooth_contrast
import pickle

def report(x):
    p=x.deciding[0] if x.deciding else None
    return (x.psi,x.ci if x.supplies_inference else None,x.inference,x.support.label,
            None if p is None else (p.deciding_df,p.silent_share))
def skew(j,n):
    rng=np.random.default_rng([392,j,17])
    v=rng.exponential(1,n)
    a=rng.integers(2,size=n)
    y=rng.binomial(1,expit(-1+.15*v+a*(.3+.2*v)))
    return pd.DataFrame(dict(S=v,A=a,Y=y,p0=.5,p1=.5))
if __name__=="__main__":
    for proj in (True,False):
        for n in (100,300):
            c=Counter()
            for j in range(150):
                d=skew(j,n)
                a,b=compare(d,proj,LogisticRegression())
                if isinstance(a,str) or isinstance(b,str):
                    c[str((type(a),type(b)))]+=1
                    continue
                c["fit"]+=1
                for i,(x,y) in enumerate(zip(a,b)):
                    c["interval"]+=x.supplies_inference
                    if x.supplies_inference and not y.supplies_inference:
                        if not c["lost"]: print("loss",proj,n,j,i,report(x),report(y),history,flush=True)
                        c["lost"]+=1
                    if not x.supplies_inference and y.supplies_inference: c["gain"]+=1
            print(proj,n,c,flush=True)
