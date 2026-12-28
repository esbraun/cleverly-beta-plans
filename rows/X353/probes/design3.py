"""Read the 1,000-fit pilots: legs and pass probabilities at the study's size."""
import sys,glob,numpy as np,pandas as pd; from scipy.stats import beta,binom,t as T
L=lambda p:np.log(p/(1-p)); cp=lambda k,n:beta.ppf(.005,k,n-k+1) if k else 0.; cu=lambda k,n:beta.ppf(.995,k+1,n-k) if k<n else 1.
def gate(p,n,floor): k=np.arange(n+1); ok=k[beta.ppf(.005,k,n-k+1)>=floor]; return binom.sf(ok[0]-1,n,p) if len(ok) else 0.
rng=np.random.default_rng(1); N=int(sys.argv[1])
for sd,h in ((31,3),(32,3),(33,3),(34,3),(35,3),(36,3),(37,1),(61,1)):
    g=glob.glob(f"/tmp/x353/l3_1000_{sd}_*.pkl")
    if not g: continue
    D=pd.read_pickle(g[0]); lost=1000-D.seed.nunique(); D=D[D.t==h]; s=D.psi*(1-D.psi); e=(L(D.psi)-L(D["T"])).to_numpy()
    c={k:(np.abs(e)<=1.959964*np.sqrt(D.V+v)/s).to_numpy() for k,v in dict(today=D.old,rule=D.new).items()}; se=(np.sqrt(D.V+D.new)/s).to_numpy(); se0=(np.sqrt(D.V+D.old)/s).to_numpy()
    f=(D.cell|D.absent).to_numpy(); n=len(D); out=[]
    for nm,m in (("all",np.ones(n,bool)),("flagged",f)):
        k=m.sum(); K=int(N*k/1000); b=e[m]; row=f"  {nm:8s} n {k:4d} bias/SD {b.mean()/b.std(ddof=1):+.3f} SE/SD today {se0[m].mean()/b.std(ddof=1):.2f} rule {se[m].mean()/b.std(ddof=1):.2f} cover today {c['today'][m].mean():.3f} rule {c['rule'][m].mean():.3f}"
        pr=[]
        for _ in range(400):
            p=rng.beta(c['rule'][m].sum()+.5,k-c['rule'][m].sum()+.5); q=rng.beta(c['today'][m].sum()+.5,k-c['today'][m].sum()+.5); r=(gate(p,K,.90),)
            kk=np.arange(K+1); 
            pr.append((r[0],binom.cdf(np.flatnonzero(beta.ppf(.995,kk+1,np.maximum(K-kk,1e-9))<.90).max(),K,q)))
        row+=f" | P(floor .90) {np.mean([x[0] for x in pr]):.3f} P(today's upper end < .90) {np.mean([x[1] for x in pr]):.3f}"
        bb=[(lambda z:abs(z.mean())/z.std()+2.576/np.sqrt(N*k/1000)<.25)(rng.choice(b,int(N*k/1000))+0*1) for _ in range(300)]; row+=f" P(bias leg) {np.mean(bb):.2f}"; out.append(row)
    print(g[0].split("l3_1000_")[1][:-4],"horizon",h,"lost",lost,"label supported",round((D.label=="supported").mean(),3),"gain only new",(c['rule']&~c['today']).sum(),"only today",(~c['rule']&c['today']).sum(),"length",round((np.sqrt(D.V+D.new)/np.sqrt(D.V+D.old)).mean(),2)); print("\n".join(out))
