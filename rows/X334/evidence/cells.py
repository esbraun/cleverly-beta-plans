"""Label by the rarer outcome count on each side of the rows where two policies differ. Judged by fit, not by law."""
import sys;sys.path.insert(0,".")
import numpy as np,pandas as pd,itertools
from cand import candidates
from multiprocessing import get_context
C=(1,2,3,4,5,8);Z=1.959963984540054
def draw(n,pw,g,qo,q1,q0,R,seed):
    rng=np.random.default_rng(seed);ns=rng.binomial(n,pw,R);no=n-ns
    As=rng.binomial(ns,g);B=rng.binomial(As,q1);U=rng.binomial(ns-As,q0);Ao=rng.binomial(no,g);Bo=rng.binomial(Ao,qo)
    ns,no,As,B,U,Ao,Bo=[x.astype(float) for x in(ns,no,As,B,U,Ao,Bo)];ok=(As>0)&(ns-As>0)&(Bo>0)&(Bo<Ao)&(B+U>0)&(B+U<ns)
    ns,no,As,B,U,Ao,Bo=[x[ok] for x in(ns,no,As,B,U,Ao,Bo)]
    h1=B/As;h0=U/(ns-As);ho=Bo/Ao;e1=no/n*ho+ns/n*h1;e0=no/n*ho+ns/n*h0
    cnt=[B,As-B,U,ns-As-U,Bo,Ao-Bo,no-Ao];o=[(1-ho)/g+ho,-ho/g+ho,ho]
    I1=[(1-h1)/g+h1,-h1/g+h1,h1,h1]+o;I0=[h0,h0,(1-h0)/(1-g)+h0,-h0/(1-g)+h0]+o
    def mom(f):
        mu=sum(c*x for c,x in zip(cnt,f))/n;f=[x-mu for x in f];s2,s3,s4=[sum(c*x**k for c,x in zip(cnt,f)) for k in(2,3,4)]
        return s2/n/n,s3/(6*s2**1.5),s2,s4
    v1=mom(I1)[0];v0=mom(I0)[0];vd,acc,s2,s4=mom([x-y for x,y in zip(I1,I0)]);nu=2/np.maximum(s4/s2**2-1/n,1e-12)
    vl=mom([x/e1-y/e0 for x,y in zip(I1,I0)])[0]
    r=np.clip((v1+v0-vd)/2/np.sqrt(v1*v0),-1,1);c=candidates(e1-e0,np.sqrt(vd),e1,np.sqrt(v1),e0,np.sqrt(v0),r,acc,nu)
    tr=pw*(q1-q0);t1=(1-pw)*qo+pw*q1;t0=(1-pw)*qo+pw*q0
    miss=lambda k:~((c[k][0]<=tr)&(tr<=c[k][1]))
    return dict(nu=nu,r=r,new=np.where(r>.3,miss("skew_t"),miss("mover")),mover=miss("mover"),ratio=abs(np.log(e1/e0)-np.log(t1/t0))>Z*np.sqrt(vl),c=np.minimum(np.minimum(B,As-B),np.minimum(U,ns-As-U)))
def one(a):
    D=draw(*a);n,pw,g,qo,q1,q0=a[:6];o=dict(zip("n pw g qo q1 q0".split(),a),r=np.median(D["r"]),new=1-D["new"].mean(),mover=1-D["mover"].mean(),ratio=1-D["ratio"].mean(),const=(D["c"]==0).mean(),
        exp=min(n*pw*g*min(q1,1-q1),n*pw*(1-g)*min(q0,1-q0)))
    k=D["c"]>0;o["ratio_shown"]=1-D["ratio"][k].mean() if k.mean()>.05 else np.nan;o["new_shown"]=1-D["new"][k].mean() if k.mean()>.05 else np.nan
    for f in C:
        u=D["c"]>=f;o[f"mark{f}"]=1-u.mean();o[f"bad{f}"]=(D["new"]&u).mean();o[f"cov{f}"]=1-D["new"][u].mean() if u.mean()>.05 else np.nan
    u=D["nu"]>=20;o["markdf"]=1-u.mean();o["baddf"]=(D["new"]&u).mean();o["covdf"]=1-D["new"][u].mean() if u.mean()>.05 else np.nan
    return o
if __name__=="__main__":
    J=[];s=77
    for n,pw,g,qo,q1,q0 in itertools.product((1000,5000,20000),(.02,.05,.1,.3),(.02,.05,.1,.3,.5),(.05,.2,.5),(.005,.02,.05,.2,.5,.95),(.005,.02,.05,.2,.5,.95)):
        if min(n*pw*g*min(q1,1-q1),n*pw*(1-g)*min(q0,1-q0))<.75: continue
        s+=1;J.append((n,pw,g,qo,q1,q0,6000,s))
    with get_context("spawn").Pool(4) as P:D=pd.DataFrame(P.map(one,J,chunksize=16))
    D=D[D.r>.3];D.to_csv("cells.csv",index=False);good=D.new>=.93;print(len(D),"laws r>.3; under .93: new",(~good).sum(),"MOVER",(D.mover<.93).sum(),"ratio (Wald, log)",(D.ratio<.93).sum(),"| lowest new %.3f mover %.3f ratio %.3f"%(D.new.min(),D.mover.min(),D.ratio.min()))
    print("shown = no side constant: new lowest %.3f under .93: %d; ratio lowest %.3f, under .93: %d"%(D.new_shown.min(),(D.new_shown<.93).sum(),D.ratio_shown.min(),(D.ratio_shown<.93).sum()))
    print("constant side: median share",D.const.median(),"at sound laws, mostly constant",(D.const[good]>=.5).sum())
    for f in list(C)+["df"]:
        print("rule",f,"| missing and unmarked, largest share %.3f"%D[f"bad{f}"].max(),"| lowest coverage among unmarked %.3f"%D[f"cov{f}"].min(),"laws under .93 there",(D[f"cov{f}"]<.93).sum(),"under .92",(D[f"cov{f}"]<.92).sum(),"| sound laws mostly marked",(D[f"mark{f}"][good]>=.5).sum(),"of",good.sum())
    print(D.groupby(pd.cut(D.exp,[0,1.5,3,5,8,12,20,1e9])).agg(n=("r","size"),new=("new","min"),mover=("mover","min"),shown=("new_shown","min"),cov3=("cov3","min"),cov5=("cov5","min"),mark3=("mark3","median"),mark5=("mark5","median"),const=("const","median")).round(3).to_string())
