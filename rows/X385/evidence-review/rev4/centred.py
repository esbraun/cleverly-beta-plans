"""Group-specific lines, written with a centred or scaled group code. Same model as 1,V,Z,V*Z."""
from h import *
from fresh import blocks
def codes(V): return {"0/1":V,"minus .3":V-.3,"minus mean":V-V.mean(),"standardised":(V-V.mean())/V.std(),"codes 1,2":V+1,"times .1":V*.1}
truth_w={}
print("coding | draws flat | shown covered (flat) | exact catches | float catches | varying: exact float | blocks exact float")
import sys as _s
CL=(_s.argv[1:]+["line"])[0]
for name in ("0/1","minus .3","minus mean","standardised","codes 1,2","times .1"):
    c=np.zeros(8,int); nb=[set(),set()]
    for s in range(40):
        g=np.random.default_rng(938500+s); a,v=g.integers(2,size=(2,400)); w=g.random(400)
        hot=(a==1)&(v==1)&(w>.5); y=np.where(hot,1000*g.binomial(1,.01,400),g.gamma(2,2.5,400)); z=g.uniform(-1,1,400) if CL!="year" else g.integers(2015,2026,400).astype(float)
        df=pd.DataFrame(dict(A=a,V=v,W=w,Z=z,Y=y))
        def design(l,t,h):
            V=np.asarray(h["V"],float); Z=np.asarray(h["Z"]); u=codes(V)[name]
            return np.c_[np.ones_like(Z),u,Z,u*Z] if CL!="year" else np.c_[np.ones_like(Z),u,Z,u*Z,Z**2,u*Z**2]
        r=fit(df,design,tuple("abcdef"[:4 if CL!="year" else 6])); e=r.estimates["msm_regimen[b]"]
        scale={"standardised":v.std(),"times .1":10}.get(name,1); truth=2.5*scale
        flat=np.ptp(y[hot])==0; P=projection(C["d"],C["m"]); Q=fparts(C["d"],C["m"])
        raw=None
        nb[0].add(len(P[1])); nb[1].add(len(Q[1]))
        sh=e.supplies_inference; hit=sh and e.ci[0]<=truth<=e.ci[1]
        x,f=flagged(P,1,y,a),flagged(Q,1,y,a)
        X=C["m"].model.design[:,0,:]; ux,ix=np.unique(X,axis=0,return_inverse=True); part,rd=blocks(ux,1); part=part[ix.ravel()]
        o=any(np.ptp(y[q])==0 for b in rd for lv in (0,1) for q in [(part==b)&(a==(w>.5))&(a==lv)] if q.any())
        c+=np.array([flat,flat&sh,flat&hit,flat&x,flat&f,(not flat)&x,(not flat)&f,flat&o],int)
    print(CL,name,"| closing check blocks",c[7],"|",c[0],"|",c[1],c[2],"|",c[3],"|",c[4],"|",c[5],c[6],"|",nb[0],nb[1],flush=True)
