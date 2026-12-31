"""Independent build check. Expected decision recomputed from the raw frame alone. Seeds [408777, cell, i]."""
import sys,pickle,hashlib,warnings
import numpy as np,pandas as pd
from common import *
from cleverly.longitudinal import SDR
from cleverly.msm import MSM
import cleverly; warnings.filterwarnings("ignore")
part,parts,R,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
def frame(seed,K,static):
    g=np.random.default_rng(seed); n=240; w=np.repeat([0,1],n//2); a=g.integers(0,2,n); f=(a==1) if static else a==w
    p=[.5]*(K-1)+[g.choice([1.,.985,.9])]; q=g.choice([.1,.4]); q=[q]*(K-1)+[g.choice([q,1.])]
    al=np.ones(n,bool); cum=np.zeros(n,bool); kd=np.where(g.random(n)<g.choice([.5,.1]),"P","Q"); d=dict(W=w,A=a)
    for k in range(K):
        e=al&(g.random(n)<np.where(f,p[k],q[k])); al&=~e; cum|=e
        for c in "PQ": d[f"{c}{k+1}"]=(cum&(kd==c)).astype(int)
        d[f"E{k+1}"]=cum.astype(int)
    d=pd.DataFrame(d); d["cl"]=np.arange(n)%60; d["wt"]=g.choice([.5,1.,3.],n)
    # survivors of weight 0 make a set full
    if g.random()<.5: d.loc[(d[f"E{K}"]==0)&f,"wt"]=0
    return d
def paths(d,K,static,wt):
    r={}
    for nm,f in dict(rule=(d.A==1) if static else (d.A==d.W),ctl=d.A==0).items():
        x=d[f&(wt>0)]; seen=[]; 
        for t in range(1,K+1):
            risk=x if t==1 else x[x[f"E{t-1}"]==0]
            seen+=[(c,t) for c in "PQ" if (risk[f"{c}{t}"]==1).any()]
        s=(risk[f"E{K}"]==0).any(); r[nm]=(seen,s,len(risk)>0 and not s)
    return r
def expected(P,K,b,exempt,zero):
    """b: {(plan,cause,h): [signed terms]}"""
    G=W=0.
    for pl,(seen,s,full) in P.items():
        B={k:v for k,v in b.items() if k[0]==pl}
        if not B or (full and pl in exempt): continue
        if zero and full and {c for c,_ in seen}<={k[1] for k in B if k[2]==K}: return True
        S=[0.] if s else []
        for c,t in seen:
            v=[z for k,l in B.items() if k[1]==c and k[2]>=t for z in l]; A=sum(v); S.append(0. if abs(A)<=1e-6*sum(map(abs,v)) else A)
        if not S: continue
        W+=max(S)-min(S)
        if full: G=max(G,min(S),-max(S))
    return G>0 and W<(1-1e-6)*G
def dig(e): return (float(e.psi).hex(),float(e.variance).hex(),hashlib.md5(np.asarray(e.influence_curve).tobytes()).hexdigest() if getattr(e,"influence_curve",None) is not None else None,float(e.plugin_std_error).hex())
LINKS={"identity":(lambda z:z,lambda m:1+0*m),"logit":(lambda z:1/(1+np.exp(-z)),lambda m:m*(1-m)),"log":(np.exp,lambda m:m)}
cells=[(m,st,K,x) for K in (2,3) for st in (0,1) for m in ("iterated","hazard") for x in ("plain","wt","cl")]+[("iterated",0,2,"folds"),("iterated",1,2,"sdr"),("iterated",0,2,"msm-identity"),("iterated",0,2,"msm-logit"),("iterated",0,2,"msm-log"),("hazard",1,2,"msm-identity"),("iterated",0,2,"msmwt-identity")]
res=[]
for ci,(m,st,K,x) in enumerate(cells):
    if ci%parts!=part: continue
    for i in range(R):
        d=frame([408777,ci,i],K,st); useW=x in("wt",) or x.startswith("msmwt"); wt=d.wt if useW else pd.Series(1.,d.index)
        kw=dict(weights="wt") if useW else {}
        if x=="cl": kw=dict(id="cl")
        if x=="folds": kw=dict(n_folds=4,random_state=3,repeats=2)
        link=None
        if x.startswith("msm"):
            link=x.split("-")[1]; kw.update(msm=MSM(design=lambda p,h,z:np.column_stack([np.ones(len(z)),np.full(len(z),float(p!="ctl"))]),terms=("base","risk"),design_kind="known",link=link),horizons=[K],reference=None)
        try: r=fit(d,"hazard" if m=="hazard" else "it",regimens={"rule":1 if st else RULE,"ctl":0},cls=SDR if x=="sdr" else LTMLE,**kw)
        except Exception as e: res.append((ci,i,"FIT",type(e).__name__+str(e)[:60])); continue
        P=paths(d,K,st,wt); ex=(({"ctl","rule"} if st else {"ctl"}) if m=="hazard" and not link else set())
        for n,e in r.estimates.items(): res.append((ci,i,"E "+n,None,e.supplies_inference,e.inference,dig(e),repr(e.ci) if e.supplies_inference else None,None))
        g=np.random.default_rng([408778,ci,i]); keys=list(r.estimates); fam=[]
        if link:
            inv,sl=LINKS[link]; beta={k:r[k].psi for k in keys}
            def lv(term,c,b):
                D={"ctl":np.array([1.,0]),"rule":np.array([1.,1])}; bb=np.array([beta[f"msm_regimen[{t}, {c}]"] for t in("base","risk")])
                s={p:float(sl(inv(D[p]@bb))) for p in D}; Gm=sum(s[p]*np.outer(D[p],D[p]) for p in D); j=("base","risk").index(term)
                return {(p,c,K):[b*float((D[p]@np.linalg.inv(Gm))[j])] for p in D}
            for _ in range(8):
                q=g.choice(keys,g.integers(1,5),replace=False); b=g.choice([1.,-1,.5,2],len(q)); fam.append((list(q),b))
            fam.append(([f"msm_regimen[{t}, {c}]" for c in "PQ" for t in("base","risk")],np.ones(4)))
            fam.append(([f"msm_regimen[risk, {c}]" for c in "PQ"],np.ones(2)))
        else:
            for _ in range(10):
                q=g.choice(keys,g.integers(1,min(6,len(keys))+1),replace=False); b=g.choice([1.,1.,1.,-1,.5,.9,0],len(q)); fam.append((list(q),b))
            for h in range(1,K+1): fam+=[([f"cif_regimen[{p}, {c} @ t={h}]" for c in "PQ"],np.ones(2)) for p in("rule","ctl")]
            fam+=[([f"ate_regimen[rule vs ctl, {c} @ t={K}]" for c in "PQ"],np.ones(2)),([f"cif_regimen[{p}, {c} @ t={h}]" for p in("rule","ctl") for c in "PQ" for h in range(1,K+1)],np.ones(4*K)),([f"cif_regimen[rule, {c} @ t={h}]" for c in "PQ" for h in range(1,K+1)],np.zeros(2*K))]
        for q,b in fam:
            if any(k not in r.estimates for k in q): continue
            L={}
            for k,z in zip(q,b):
                if link:
                    t,c=k[12:-1].split(", "); new=lv(t,c,z)
                else:
                    kind,rest=k.split("[",1); pl,rest=rest.split(", ",1); c=rest[0]; h=int(rest.split("t=")[1][:-1])
                    new={("rule",c,h):[z],("ctl",c,h):[-z]} if kind.startswith("ate") else {(pl,c,h):[z]}
                for a,v in new.items(): L.setdefault(a,[]).extend(v)
            try: e=r.contrast(lambda y,b=b:float(b@y),q,gradient=lambda y,b=b:np.asarray(b,float)) if not link else r.contrast(lambda y,b=b:float(b@y),q,scale="level")
            except Exception as err: res.append((ci,i,"C",type(err).__name__+str(err)[:80])); continue
            res.append((ci,i,"C "+str((q,list(b))),bool(expected(P,K,L,ex,not np.any(b))),e.supplies_inference,e.inference,dig(e),repr(e.ci) if e.supplies_inference else None,[P[p][2] for p in P]))
        if not link:
            T=r.incidence_total(); res.append((ci,i,"TAB",T.to_csv()))
pickle.dump(res,open(out,"wb"))
