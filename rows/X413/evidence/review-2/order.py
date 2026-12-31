exec(open("scratch/panel.py").read().split("def panel")[0])
from sklearn.dummy import DummyClassifier
r=np.random.default_rng(892)
n=272
x=np.repeat([0,1,2],[64,128,80])
g=np.choose(x,[.5,.25,.5])
p=np.choose(x,[.125,.5,.5])
def fit(d):
 f=LTMLE({"always":1,"never":0},reference="never",n_folds=1,outcome_learner=DummyClassifier(strategy="prior"),pseudo_learner=GLM(),simultaneous=False,random_state=1).fit(d,outcome="Y",baseline=["X"],treatment=["A1","A2"],time_varying=[[],[]],treatment_probabilities={"A1":{0:"g0",1:"g1"},"A2":{0:"p0",1:"p1"}})
 e=next(e for k,e in f.estimates.items() if k.startswith("ey") and "always" in k)
 return f,e
o=[]
for i in range(int(sys.argv[1])):
 d=pd.DataFrame(dict(X=x,A1=r.binomial(1,g),A2=r.binomial(1,p),Y=r.binomial(1,.45,n),g0=1-g,g1=g,p0=1-p,p1=p))
 f,e=fit(d)
 if not e.supplies_inference:continue
 D=np.asarray(e.influence_curve)
 a,u=counts(f,"always",D,d,n)
 z=d.A1.values==1
 b=half_followers((1/(g*p))[z][::-1],p[z][::-1])
 v=1/(g[z]**2*p[z])
 k=v==32
 w=k.sum()*32
 h=np.where(k,v.sum()/(2*w),0) if w>=v.sum()/2 else np.where(k,1,(v.sum()/2-w)/(v.sum()-w))
 fixed=(h*p[z]).sum()
 if a<12<=b and u<=.6 and not any(l[1]!=l[2] for l in o):
    d2=d.iloc[::-1].reset_index(drop=True)
    f2,e2=fit(d2)
    print(i,e.support.label,e2.support.label,e.ci,e2.ci,a,u,counts(f2,"always",np.asarray(e2.influence_curve),d2,n),fixed,flush=True)
 o.append((e.ci[0]<=.45<=e.ci[1],a>=12 and u<=.6,b>=12 and u<=.6,fixed>=12 and u<=.6,e.support.label=="supported"))
C,*ks=np.array(o).T
print(len(C),C.mean(),sum(ks[0]!=ks[1]))
for k in ks:
 if k.any():
    v=C[k].mean()
    print(k.sum(),v,np.sqrt(v*(1-v)/k.sum()))
 else:print(0)
