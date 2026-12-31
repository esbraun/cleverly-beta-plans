import pandas as pd,numpy as np,sys,glob
from scipy.stats import norm,t
z=norm.ppf(.975);K=2*z*z+1
def rules(x):
    y=np.log(x.psi);s=x.se;ref=x.ref.fillna(np.inf);q=t.ppf(.975,ref);m=x.mar
    L,H=np.log(x.lo),np.log(x.hi)
    assert max(abs(y-q*s-m-L).max(),abs(y+q*s+m-H).max())<1e-9
    f=t.ppf(.975,np.minimum(ref,np.maximum(5,x.df)))
    a=x.acc; k=(x.v1-x.v0)/(2*np.sqrt(x.v)); 
    k=k*s/np.sqrt(x.v)   # reported spread
    c=a*K-k*z*z
    R=lambda q,c:(y-s*(q+np.maximum(0,-c))-m,y+s*(q+np.maximum(0,c))+m)
    on=2*abs(a)>s
    F=R(f,a*K)
    return dict(old=(L,H),full=F,plan=(np.where(on,F[0],L),np.where(on,F[1],H)),ramp=R(q,np.clip((6*abs(a)/s-1)/2,0,1)*c),smooth=R(q,c),smoothdf=R(f,c)),on
if __name__=="__main__":
    ks=sys.argv[1:] or [f[:-4] for f in sorted(glob.glob("*.csv")) if f!="grid2.csv"]
    out=[]
    for k in ks:
        d=pd.read_csv(k+".csv");x=d[d.shown==1].copy();T=np.log(x.truth);r,on=rules(x);S=(x.lab=="supported").values
        for n,(l,h) in r.items():
            hit=np.asarray((l<=T)&(h>=T)); L0,H0=r["old"]
            out.append(dict(law=k,N=len(d),shown=len(x),sup=S.sum(),on=round(on.mean(),3),rule=n,cov_sup=hit[S].mean() if S.any() else np.nan,cov_shown=hit.mean(),cov_all=hit.sum()/len(d),above=np.mean(l>T),below=np.mean(h<T),len=np.mean((h-l)/(H0-L0)),rawlen=np.mean((np.exp(h)-np.exp(l))/(x.hi-x.lo)),rej=np.mean((l>0)|(h<0))))
    print(pd.DataFrame(out).round(4).to_string(index=False))
