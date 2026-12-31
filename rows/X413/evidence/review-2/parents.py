exec(open("scratch/laws.py").read().split("def run")[0])
def test(j,n,s,p,b,u,t,B):
 r=np.random.default_rng(8641+j)
 out=[]
 for i in range(B):
    x=r.binomial(1,s,n)
    g=np.where(x,p,.5)
    a=r.binomial(1,g)
    y=r.binomial(1,np.where(x,np.where(a,t,u),b))
    f=TMLE(cross_fit=False,estimands=("ey1","ey0","ate"),outcome_learner=LogisticRegression(C=1e6),treatment_learner=LogisticRegression(),g_bounds=(.005,.995),random_state=1).fit(pd.DataFrame(dict(X=x,A=a,Y=y)),outcome="Y",treatment="A",covariates=["X"],treatment_probabilities=g).single()
    e=f["ate"]
    if not e.supplies_inference: continue
    marks=[]
    for k,G in enumerate((1-g,g)):
        q=np.asarray(f.nuisance.outcome.arms[float(k)])
        D=np.asarray(f["ey"+str(k)].influence_curve)
        DA=(a==k)/G*(y-q)+q-q.mean()
        marks.append([fn(1/G,G,np.ones(n),q,d*d,d@d,n,1)[0]>1 for d,fn in [(D,scan),(DA,scan),(D,extended)]])
    out.append([e.ci[0]<=s*(t-u)<=e.ci[1],e.support.label=="supported",*~np.any(marks,axis=0)])
 C,S,U,V,W=np.array(out).T
 def show(k):
    a=k.sum()
    if a==0:return "0"
    v=C[k].mean()
    return f"{a} {v:.4f} {np.sqrt(v*(1-v)/a):.4f}"
 print(j,show(C|~C),show(S),show(U),show(V),show(W),sum(U!=V),flush=True)
for j,args in enumerate([(3000,.32,.03,.04,.04,.04),(2000,.05,.032,.1,.1,.6),(2000,.08,.04,.1,.12,.72),(2000,.05,.5,.1,.1,.6)]):test(j,*args,800)
