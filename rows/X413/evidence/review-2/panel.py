exec(open("scratch/laws.py").read().split("def run")[0])
from cleverly.longitudinal import LTMLE
from cleverly.learners import GLM
src=Path("plans/rows/X413/evidence/rev2/visits3.py").read_text()
exec(src[src.index("def counts"):src.index("def one")])
def panel(j,n,s,p,b,t,B):
 r=np.random.default_rng(9217+j)
 out=[]
 for i in range(B):
    x=r.binomial(1,s,n)
    a=r.binomial(1,.5,n)
    z=r.binomial(1,np.where(x,p,.5))
    y=r.binomial(1,np.where(x*a*z,t,b))
    d=pd.DataFrame(dict(X=x,A1=a,A2=z,Y=y))
    lr=LogisticRegression(C=1e6)
    f=LTMLE({"always":1,"never":0},reference="never",n_folds=1,outcome_learner=lr,pseudo_learner=GLM(),treatment_learner=lr,simultaneous=False,random_state=1).fit(d,outcome="Y",baseline=["X"],treatment=["A1","A2"],time_varying=[[],[]])
    rows=[]
    for key,e in f.estimates.items():
        if key.startswith("ey"):
            k="always" if "always" in key else "never"
            h,u=counts(f,k,np.asarray(e.influence_curve),d,n)
            T=b+s*(t-b)*(k=="always")
            flag=h<12 or u>.6
        else:
            k="diff"
            T=s*(t-b)
            flag=any(a[3] for a in rows)
        rows.append((k,e.supplies_inference and e.ci[0]<=T<=e.ci[1],e.supplies_inference,flag,e.support.label=="supported"))
    out.extend(rows)
 for k,Cs in pd.DataFrame(out,columns=list("kcsft")).groupby("k"):
    def show(a):
        if not a.sum():return "0"
        v=Cs.c[a].mean()
        return f"{a.sum()} {v:.4f} {np.sqrt(v*(1-v)/a.sum()):.4f}"
    print(j,k,show(Cs.s),show(Cs.s&Cs.t),show(Cs.s&~Cs.f),flush=True)
for j,args in enumerate([(3000,.32,.08,.04,.04),(1500,.2,.5,.2,.3)]):panel(j,*args,int(sys.argv[1]))
