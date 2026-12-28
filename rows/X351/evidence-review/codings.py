"""B1 over many samples and natural codings, B2 and one-column designs with the fixes. python codings.py b1|b2|one"""
import sys,findings as F,numpy as np,probe
from multiprocessing import Pool
from cleverly.msm import MSM
def one(t):
    v,law,tol,seed,scheme,codes=t;F.ver(v);out=[]
    prev=law
    for lo,hi in codes:
        f=probe.frame(seed,300,"binary");r=np.random.default_rng(1000+seed);w=f.W;A=f.A
        V=(r.random(300)<prev).astype(float) if prev<1 else r.normal(size=300)
        f["Y"]=5+.5*w+A*(1+V)+.5*V+r.normal(size=300);f["V"]=lo+(hi-lo)*V
        x=F.fit(f,targeting="one_step" if v!="newton" else "iterative",tol=tol,**probe.axis("difference"),**({} if scheme=="in_sample" else dict(cross_fit=True,n_folds=5,targeting_scheme="pooled")))
        if isinstance(x,str): return t,x
        out.append((x[0]*(hi-lo),x[1]*abs(hi-lo),x[3],x[2]))
    return t,out
def col(t):
    v,which,b,rule=t;F.ver(v);c,names={"dose":(lambda a,x:b*np.column_stack([np.asarray(x["V"])*float(a)]),("av",)),"perarm":(lambda a,x:np.column_stack([1.-a+0*x["V"],b*a*np.asarray(x["V"])]),("a0","a1V"))}[which]
    f=probe.frame(7,300,"age");f["V"]=np.exp(.5*f.V)
    x=F.fit(f,targeting="iterative" if rule=="newton" else "one_step",target_weights=rule!="newton",**({} if rule in("newton","relative") else dict(stopping=rule)),msm=MSM(design=c,terms=names,link="identity",design_kind="known"))
    return t,x if isinstance(x,str) else (x[0]*b,x[1]*b,*x[2:])
if __name__=="__main__":
    m=sys.argv[1]
    with Pool(4) as p:
        if m=="b1":
            C=((0,1),(1,0),(37.2,41.9));R={}
            for t,o in p.imap(one,[(v,l,tol,s,"in_sample",C) for l in(.02,.05,.1,.3,1) for tol in(.005,1e-3,1e-4,1e-6) for v in("main","plan","fix") for s in range(20)]+[("newton",l,1e-10,s,"in_sample",C[:1]) for l in(.02,.05,.1,.3,1) for s in range(20)],4): R.setdefault(t[:3],{})[t[3]]=o
            for k,d in R.items():
                if k[0]=="newton": continue
                nw=R["newton",k[1],1e-10];g=[(np.ptp([x[0] for x in o])/nw[s][0][1],max(abs(x[0]-nw[s][0][0]) for x in o)/nw[s][0][1],all(x[2] for x in o),max(x[3] for x in o)) for s,o in d.items() if not isinstance(o,str) and not isinstance(nw[s],str)]
                a=np.array([x[:2] for x in g]);print(k[0],"prev",k[1],"tol",k[2],"n",len(g),"| spread over codings, SE: median %.1e max %.1e, >1e-6 in %d | from the root: median %.1e max %.1e | all converged %d | steps max %d"%(np.median(a[:,0]),a[:,0].max(),(a[:,0]>1e-6).sum(),np.median(a[:,1]),a[:,1].max(),sum(x[2] for x in g),max(x[3] for x in g)),flush=True)
        if m=="b2":
            for t,r in p.imap(F.b2,[(v,b,r,7) for r in("scaled_var","sample_size","relative") for v in("plan","fix") for b in(1,10,.1)]): print(*t,r)
        if m=="one":
            for t,r in p.imap(col,[(v,w,b,r) for w in("dose","perarm") for r in("newton","scaled_var","relative") for v in(("main",) if r=="newton" else("main","plan","fix")) for b in(1,1e-3,1e-6,1e-9)]): print(*t,r)
