import numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
from scipy.stats import norm
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.longitudinal import LTMLE, Separable
from ref import best
def run(seed,wt,cens,n=1500,T=3):
    r=np.random.default_rng(seed);X=r.choice(3,n,p=[.8,.1,.1]);A=r.binomial(1,r.uniform(.05,.7,3)[X])
    hd=np.exp(r.uniform(np.log(.002),np.log(.3),(3,2)));hy=np.exp(r.uniform(np.log(.002),np.log(.3),(3,2)))
    D=np.zeros((n,T));Y=np.zeros((n,T));C=np.ones((n,T));alive=np.ones(n,bool);un=np.ones(n,bool)
    d=np.zeros(n);y=np.zeros(n)
    for t in range(T):
        go=alive&un;dead=~alive
        if cens:
            un=un&~(go&(r.random(n)<.05)); go=alive&un
        nd=go&(r.random(n)<hd[X,A]);d=np.where(nd,1,d);ny=go&~nd&(r.random(n)<hy[X,A]);y=np.where(ny,1,y);alive&=~(nd|ny)
        C[:,t]=np.where(dead,np.nan,un)
        known=un
        D[:,t]=np.where(known,d,np.nan);Y[:,t]=np.where(known,y,np.nan)
    f=pd.DataFrame({"X1":(X==1)*1.,"X2":(X==2)*1.,"A":A,"w":r.uniform(.5,2,n)})
    for t in range(T): f[f"D{t}"]=D[:,t];f[f"Y{t}"]=Y[:,t];f[f"C{t}"]=C[:,t]
    lr=make_pipeline(PolynomialFeatures(2,interaction_only=True),LogisticRegression(C=100,max_iter=500))
    kw=dict(censoring_learner=lr) if cens else {}
    R=LTMLE({"a0":0,"a1":1,"s10":Separable(arms={"D":1,"Y":0},first="D"),"s01":Separable(arms={"D":0,"Y":1},first="D")},reference="a0",survival_model="hazard",targeting="one_step",n_folds=1,simultaneous=False,random_state=0,outcome_learner=lr,treatment_learner=lr,**kw).fit(f,outcome={"D":[f"D{t}" for t in range(T)],"Y":[f"Y{t}" for t in range(T)]},treatment="A",baseline=("X1","X2"),**(dict(censoring=[f"C{t}" for t in range(T)]) if cens else {}),**({"weights":"w"} if wt else {}))
    M=R.repeats[0].mechanism
    out=[]
    E=dict(R.estimates)
    for c in 'DY':
        for t in range(1,T+1):
            try: E[c+str(t)]=R.contrast(lambda p:p[0]-p[1],[f'cif_regimen[s10, {c} @ t={t}]',f'cif_regimen[s01, {c} @ t={t}]'])
            except Exception as x:
                if 'not defined' not in str(x): raise
    for k,e in E.items():
        if not e.components or not e.supplies_inference: continue
        r1,r0=(q._record for q in e.components); lv=(r1.factor_levels,r0.factor_levels)
        cause=r1.population.target[1];H=r1.population.target[0]
        w=f.w.to_numpy() if wt else np.ones(n);w=w/w.mean()
        tr=r1.factors.trials; lam,hh=tr.targeted; z=norm.isf(.025)
        risk=np.ones((n,H),bool)
        for t in range(H):
            prev=(np.nan_to_num(D[:,t-1])+np.nan_to_num(Y[:,t-1])==0) if t else np.ones(n,bool)
            risk[:,t]=prev&~np.isnan(D[:,t])
        def N(pl):
            a,b=pl;S=np.ones(n);o=np.zeros((2,n,H));F=np.zeros((n,H+1));SS=np.zeros((n,H+1));SS[:,0]=1
            for t in range(H):
                ld=lam[:,t,a];h=hh[:,t,b]
                F[:,t+1]=F[:,t]+S*(ld if cause=="D" else (1-ld)*h);S=S*(1-ld)*(1-h);SS[:,t+1]=S
            for t in range(H):
                rest=(F[:,H]-F[:,t+1])/SS[:,t+1]
                cy=(cause=="Y")-rest;cd=(cause=="D")-rest
                o[1,:,t]=SS[:,t]*(1-lam[:,t,a])*cy;o[0,:,t]=SS[:,t]*(cd-hh[:,t,b]*cy)
            return o
        N1,N0=N(lv[0]),N(lv[1]);G=[]
        for j in(0,1):
            for a in(0,1):
                g=(N1[j] if lv[0][j]==a else 0)-(N0[j] if lv[1][j]==a else 0)
                if np.isscalar(g): continue
                g=np.where(abs(g)<1e-13,0,g)
                S=np.ones((n,H))
                for t in range(1,H): S[:,t]=S[:,t-1]*(1-lam[:,t-1,a])*(1-hh[:,t-1,a])
                if j: S=S*(1-lam[:,:H,a])
                ini=tr.initial(a,H)[j]
                ev=np.nan_to_num((D if j==0 else Y)[:,:H])==1
                fol=(A==a)[:,None]&risk
                if j: fol&=~(np.nan_to_num(D[:,:H])==1)
                y=np.where(fol,ev*1.,np.nan)
                for sg in(1,-1):
                    m=w[:,None]*np.clip(sg*g,0,None);U=m>0
                    if not U.any(): continue
                    cb=m/(tr.bounded[a][:,:H]*S);cr=m/(tr.raw[a][:,:H]*S)
                    rr=max(best(cb[U],m[U],y[U],.05),best(cr[U],m[U],y[U],.05),best(-ini[U],m[U],y[U],.05,0),best(ini[U],m[U],y[U],.05,1))
                    G.append((j,sg,np.where(fol,cb*(ev-(lam if j==0 else hh)[:,:H,a]),0).sum(1),(rr/w.sum()/z)**2))
        t=sum(s*x for _,s,x,_ in G) if G else np.zeros(n);q=sum(x*x for _,_,x,_ in G) if G else np.ones(n)
        fc=np.where(q>0,np.minimum(1,t*t/np.where(q>0,q,1)),1);V=[0,0]
        for j,_,x,b in G: V[j]+=max(0,b-(fc*x*x).sum()/w.sum()**2)
        v=(V[0]**.5+V[1]**.5)**2
        rem=(e.influence_curve-t)/w
        out.append((lv,cause,H,e.interval_scale,v,e._added,max(np.ptp(rem[X==x]) for x in range(3))))
    return out
def job(x):
    import traceback
    try:return run(*x)
    except Exception: return [("ERR",traceback.format_exc()[-400:])]
if __name__=="__main__":
    import multiprocessing as mp
    J=[(s,w,1) for s in range(4) for w in(0,1)]
    with mp.Pool(4) as p:o=[y for x in p.map(job,J,chunksize=1) for y in x]
    er=[x for x in o if x[0]=="ERR"];print(len(o),"err",len(er),er[:1])
    o=[x for x in o if x[0]!="ERR"]
    sk=[x for x in o if x[3]=="skew_t" and len({*x[0][0]})+len({*x[0][1]})>2]
    print("sep",len(sk),"pos",sum(x[5]>0 for x in sk),"bad",sum(not np.isclose(x[4],x[5],rtol=1e-7,atol=1e-15) for x in sk),"identity",max(x[6] for x in sk))
    print([x for x in sk if not np.isclose(x[4],x[5],rtol=1e-7,atol=1e-15)][:4])
