"""Fix the limit F of plan rev 16 on laws with several treatment nodes, and test it on fresh ones.

The rule read here. With several nodes the added part T of plan section 2 is formed as before. A fit is FLAGGED when
sqrt(1 + T / V) > F, with V the variance of the contrast's curve. A flagged fit keeps the added part and reads
`experimental`. Any other fit adds nothing and reads what it reads without the check.

DECLARED BEFORE THE FIRST RUN (2026-12-29).
 Grid of F: 1.02, 1.05, 1.1, 1.2, 1.3, 1.4, 1.6, 2.
 Read for each law and F: the share of fits that are not flagged, and the coverage of the interval with nothing added
 AMONG THEM ("coverage"). A law counts at F when at least 10% of its fits are not flagged. For the other laws the
 share of all fits that are not flagged and miss is read instead.
 Two stages. Stage 1 draws R fits a law. A law whose stage 1 coverage is under .945 at some F where it counts is drawn
 again with a new stream until 6,000 fits or more are not flagged at that F (at most 60,000 fits), and only the new
 draws are read. So a law is not called weak because it was picked for its noise.
 F is the largest value of the grid at which, over the laws of `fix`,
   (a) no law that counts covers under .92, and
   (b) at most 1 in 200 of the laws that count covers under .93, and
   (c) at no other law more than 5% of all fits miss without a flag.
 If no value passes, F is 1: every fit with an added part is flagged. F is not moved after `test`.

OUTCOME OF THE FIRST DECLARATION (flag-fix-first.log): no value of the grid passes, because of (a). 2 to 8 of about 25,000
laws read .898 to .919 at every F up to 1.4, the smallest F of 1.02 included. At nearly all of them the interval with
nothing added is right for all fits together (.95 to .97), and 70% to 90% of the fits are flagged. The few that are left
miss more often because the check has picked them by their outcomes. That is a price of any label that reads the
outcomes, not of F: `fix` was run again with F = 1 in the grid to see it there too. So (a) could not choose F.

SECOND DECLARATION, WRITTEN AFTER THAT READING AND BEFORE `test` (2026-12-29). `usual` laws are those where at least half
of the fits are not flagged. F is the largest value of the grid at which, over the laws of `fix`,
   (a) no usual law covers under .92 among the fits that are not flagged,
   (b) at no law more than 7% of all fits miss without a flag, and
   (c) at most 1 in 200 of the laws that count (10% or more not flagged) covers under .93.
 The lowest coverage of the laws that count is reported beside it, as a limit that the docs state.
 `test` reads one F, at new seeds and with new kinds. A third stage draws each law that stage 2 leaves under .93 or over
 6.5% again, until 40,000 fits are not flagged (at most 400,000 fits), so that no verdict rests on a noisy extreme.
 It passes when (a), (b) and (c) hold there too, and
   (d) at most 1 in 100 of the laws that count covers under .94.
 (d) was added after `fix` was read again (F = 1.3, where 1 in 600 does) and before any draw of `test`: Eric chose this form
 on a card that said "about .95 or more". A failure stands: F is not moved, no other rule is tried on these draws, and
 the row goes back to Eric.
 `test` reads the same table at new seeds and at new kinds of laws for the F that `fix` gave. It passes when (a), (b)
 and (c) hold there too.

OUTCOME OF `test` (flag-test.log, run at plans commit 72caa45c): FAILED, on (a) and (b). (c) and (d) hold. One usual law of
18,827 covers .909, and at three laws over 7% of all fits miss without a flag (.071, .075, .091). F was not moved.
All of them have 1,000 rows, and most of the variance of their contrast sits on 2 to 15 rows. The rule as built covers .920
to .934 there.

Laws. cov: two nodes with a covariate between them (nodes_covariate.py). path: K nodes without one (nodes_search.py).
 fix: the sets of plan section 2a.3, at their seeds, and the same with the risk of the event mirrored (q -> 1 - q).
 Mirroring is a symmetry of the rule, so a mirrored law is a second reading of the same law with new draws.
 test: new seeds, no mirrored laws, plus kinds that section 2a.3 did not hold: `rule` (deterministic, may read
 the covariate) against a stochastic, tilted or static policy, `late` (the policies differ at node 2 alone), `early`
 (at node 1 alone), `subset` (one rule treats at node 2 in 1% to 5% of the rows where the other does not), and for paths `static` against `static` with a common start, and `mixed` (stochastic against static).

    python flag_search.py fix OUT.csv [--scale 1.0]
    python flag_search.py test OUT.csv --F F [--scale 1.0]
    python flag_search.py read OUT.csv [F]
"""
from pathlib import Path
import sys,warnings;warnings.filterwarnings("ignore")
H_=Path(__file__).resolve().parent;sys.path[:0]=[str(H_),str(H_.parent/"evidence-review")]
import numpy as np,pandas as pd
from multiprocessing import get_context
from cand import candidates
import nodes_covariate as nc,nodes_search as ns
SEED=101 # of `test`; a smoke run sets another
GRID=(1.,1.02,1.05,1.1,1.2,1.3,1.4,1.6,2.)
def judge(tr,I,ok,factor,out):
    """Add this batch's counts: fits, and for each F the fits not flagged and those that cover."""
    hit=lambda i:(i[0]<=tr)&(tr<=i[1]);n0,b0,m0=hit(I["none"]),hit(I["built"]),hit(I["mover"])
    out["fits"]+=ok.sum();out["none"]+=n0[ok].sum();out["built"]+=b0[ok].sum();out["mover"]+=m0[ok].sum();out["fsum"]+=factor[ok].sum()
    for F in GRID:
        u=ok&(factor<=F*(1+1e-9));out[f"u{F}"]+=u.sum();out[f"c{F}"]+=n0[u].sum();out[f"b{F}"]+=b0[u].sum();out[f"r{F}"]+=np.where(factor<=F*(1+1e-9),n0,b0)[ok].sum()
def cov_batch(law,R,rng,out):
    n,l,g1,g2,p1,p0,q=law;v=lambda p:sum(nc.pr(p[0],nc.A1)*nc.pr(l[nc.A1],nc.L)*nc.pr(np.asarray(p[1])[nc.L],nc.A2)*q);tr=v(p1)-v(p0)
    N,E=nc.sample(n,l,g1,g2,q,R,rng);k=(N>0).all(1);N,E=N[k],E[k]
    if not len(N): out["drawn"]+=R;return
    F=N-E;yb,o,z,gr=nc.fit(n,l,g1,g2,p1,p0,N,E);c=lambda y,x:x["w"]*(y-yb)+x["w1"]*x["r"];I1,I0=[c(y,o) for y in(1,0)],[c(y,z) for y in(1,0)]
    D=[a-b for a,b in zip(I1,I0)];mo=lambda x,j:(E*x[0]**j+F*x[1]**j).sum(1);_,T=nc.parts(n,yb,gr,N,E)
    finish(tr,n,o["psi"],z["psi"],[mo(D,j) for j in(2,3,4)],mo(I1,2),mo(I0,2),T,out);out["drawn"]+=R
def path_batch(law,R,rng,out):
    n,g,p1,p0,q=law;K,P,pr,prod=ns.setup(g,p1,p0);G=prod(g,0,K);W1,W0=prod(p1,0,K),prod(p0,0,K);L1,L0=W1/G,W0/G;D=L1-L0;tr=((W1-W0)*q).sum()
    N=rng.multinomial(n,G,R).astype(float);need=(W1+W0)>0;N=N[(N[:,need]>0).all(1)];out["drawn"]+=R
    if not len(N): return
    E=rng.binomial(N.astype(int),q).astype(float);F=N-E;yb=np.divide(E,N,out=np.zeros_like(E),where=N>0)
    mo=lambda c,j:(c**j*(E*(1-yb)**j+F*(-yb)**j)).sum(1);*_,T=ns.parts(n,g,p1,p0,N,E)
    finish(tr,n,(W1*yb).sum(1),(W0*yb).sum(1),[mo(D,j) for j in(2,3,4)],mo(L1,2),mo(L0,2),T,out)
def finish(tr,n,a,b,s,s1,s0,T,out):
    s2=np.maximum(s[0],1e-300);v=s2/n/n;acc=s[1]/(6*s2**1.5);nu=2/np.maximum(s[2]/s2**2-1/n,1e-12);v1,v0=s1/n/n,s0/n/n
    ok=(v1>0)&(v0>0)&(v>1e-12*np.maximum(v1,v0))&(a>0)&(a<1)&(b>0)&(b<1);r=np.clip((v1+v0-v)/2/np.sqrt(np.maximum(v1*v0,1e-300)),-1,1)
    ci=lambda x:candidates(a-b,np.sqrt(x),a,np.sqrt(v1),b,np.sqrt(v0),r,acc,nu);J=ci(v)
    judge(tr,dict(none=J["skew_t"],mover=J["mover"],built=ci(v+T)["skew_t"]),ok,np.sqrt(1+T/v),out)
def cov_law(s,seed,kind,flip):
    if kind in("any","tilt","cancel"): x=list(nc.law(s,seed,kind))
    else:
        x=list(nc.law(s,seed,"any"));rng=np.random.default_rng([seed,s,11]);n,l,g1,g2,p1,p0,q=x;b=lambda k:rng.integers(0,2,k).astype(float)
        if kind=="rule":
            p1=(float(b(1)[0]),b(2));t=lambda g:3*g/(3*g+1-g);p0=[p0,(t(g1),t(g2)),(p1[0],b(2)),(float(b(1)[0]),b(2))][rng.integers(4)]
        if kind=="late": p0=(p1[0],p0[1])
        if kind=="early": p0=(p0[0],p1[1])
        if kind=="subset":
            x[0]=int(rng.choice([3000,8000]));x[1]=rng.choice([.01,.02,.05],2);u=float(rng.choice([1.,.5]));f=float(rng.choice([1.,.8]));p1,p0=(u,np.r_[f,f]),(u,np.r_[f,0.])
        x[4:6]=p1,p0
    if flip: x[6]=1-x[6]
    return x
def path_law(K,s,seed,kind,flip):
    if kind in("same","any","cancel"): x=list(ns.law(K,s,seed,kind))
    else:
        x=list(ns.law(K,s,seed,"any"));rng=np.random.default_rng([seed,K,s,11]);d=int(rng.integers(1,K));a=rng.integers(0,2,K).astype(float);b=rng.integers(0,2,K).astype(float)
        if kind=="static": b[:d]=a[:d];b[d]=1-a[d];x[2:4]=a,b
        if kind=="mixed": x[3]=b
    if flip: x[4]=1-x[4]
    return x
def one(a):
    fam,K,s,R,seed,kind,flip,only=a;grid=GRID if only is None else (only,);law=cov_law(s,seed,kind,flip) if fam=="cov" else path_law(K,s,seed,kind,flip);p1,p0=(law[4],law[5]) if fam=="cov" else (law[2],law[3])
    if all(np.allclose(x,y) for x,y in zip(p1,p0)): return None
    batch=cov_batch if fam=="cov" else path_batch;new=lambda:dict.fromkeys(["drawn","fits","none","built","mover","fsum",*(f"{c}{F}" for F in GRID for c in"ucbr")],0.)
    base=[seed,s,K,{"any":0,"tilt":1,"cancel":2,"same":3,"rule":4,"late":5,"early":6,"static":7,"mixed":8,"subset":9}[kind],int(flip),1+(fam=="path")]
    t=new();batch(law,R,np.random.default_rng([*base,1]),t);id_=dict(family=fam,K=K,s=s,seed=seed,kind=kind,flip=flip,n=law[0])
    if t["fits"]<.8*t["drawn"]: return None
    look=[F for F in grid if t[f"u{F}"]>=.05*t["fits"] and t[f"c{F}"]<.945*t[f"u{F}"]];stage=1
    if look:
        t=new();stage=2;rng=np.random.default_rng([*base,2])
        while t["drawn"]<60000 and min(t[f"u{F}"] for F in look)<6000: batch(law,min(2000,4*R),rng,t)
    if only is not None and stage==2:
        u=max(t[f"u{only}"],1);bad=t[f"c{only}"]/u<.93 and u>=.1*t["fits"] or (u-t[f"c{only}"])/t["fits"]>.065
        if bad:
            t=new();stage=3;rng=np.random.default_rng([*base,3])
            while t["drawn"]<400000 and t[f"u{only}"]<40000: batch(law,min(2000,4*R),rng,t)
    return dict(id_,stage=stage,**t)
def jobs(what,scale,only):
    c=lambda k:int(round(k*scale));J=[]
    if what=="fix":
        for flip in(0,1):
            for kind,seed in(("any",1),("tilt",1),("cancel",1),("cancel",2)): J+=[("cov",2,s,1000,seed,kind,flip,None) for s in range(c(2500 if not flip else 1250))]
            for K,L,sets in((2,1360,(("any",1),("any",2),("same",1),("cancel",1))),(3,800,(("any",1),("same",1),("cancel",1))),(4,205,(("any",1),("cancel",1)))):
                for kind,seed in sets: J+=[("path",K,s,1000,seed,kind,flip,None) for s in range(c(L if not flip else L//2))]
    else:
        for kind in("any","tilt","cancel","rule","late","early","subset"): J+=[("cov",2,s,1000,SEED,kind,0,only) for s in range(c(2000))]
        for K,L in((2,1000),(3,1000),(4,300)):
            for kind in("any","same","cancel","static","mixed"): J+=[("path",K,s,1000,SEED,kind,0,only) for s in range(c(L))]
    return J
def read(T,F=None):
    print(len(T),"laws,",int((T.stage==2).sum()),"drawn twice; rule as built, laws under .93, under .92, lowest: %d, %d, %.3f; nothing added: %d, %d, %.3f; MOVER: %d, %d, %.3f"%tuple(x for c in("built","none","mover") for x in(((T[c]/T.fits)<.93).sum(),((T[c]/T.fits)<.92).sum(),(T[c]/T.fits).min())))
    rows=[]
    for f in GRID if F is None else (F,):
        u=T[f"u{f}"];share=u/T.fits;cov=T[f"c{f}"]/u.clip(lower=1);k=share>=.1;usual=share>=.5;miss=(u-T[f"c{f}"])/T.fits
        rows.append(dict(F=f,counts=int(k.sum()),flagged_mean=1-share.mean(),flagged_median=1-share.median(),usual=int(usual.sum()),usual92=int((cov[usual]<.92).sum()),usual_low=cov[usual].min(),share94=(cov[k]<.94).mean(),under93=int((cov[k]<.93).sum()),under92=int((cov[k]<.92).sum()),lowest=cov[k].min(),share93=(cov[k]<.93).mean(),others=int((~k).sum()),others_miss=miss[~k].max(),any_miss=miss.max(),reported_lowest=(T[f"r{f}"]/T.fits).min()))
    t=pd.DataFrame(rows);t["passes"]=(t.usual92==0)&(t.any_miss<=.07)&(t.share93<=.005)&(t.share94<=.01);print(t.round(4).to_string(index=False));return t
if __name__=="__main__":
    pd.set_option("display.width",250)
    if sys.argv[1]=="read":
        T=pd.read_csv(sys.argv[2]);F=float(sys.argv[3]) if len(sys.argv)>3 else None;read(T,F)
        for key,x in T.groupby(["family","K","kind","flip"]): print(key);read(x,F)
        sys.exit()
    scale=float(sys.argv[sys.argv.index("--scale")+1]) if "--scale" in sys.argv else 1.
    only=float(sys.argv[sys.argv.index("--F")+1]) if "--F" in sys.argv else None;SEED=int(sys.argv[sys.argv.index("--smoke-seed")+1]) if "--smoke-seed" in sys.argv else SEED;J=jobs(sys.argv[1],scale,only)
    with get_context("fork").Pool(4) as p: T=pd.DataFrame([x for x in p.imap_unordered(one,J,chunksize=4) if x])
    T.sort_values(["family","K","kind","flip","seed","s"]).to_csv(sys.argv[2],index=False);read(T,only)
