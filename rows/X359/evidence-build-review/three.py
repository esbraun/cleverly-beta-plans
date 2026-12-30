import sys; sys.path.insert(0,"/home/user/runs/rev"); from own import *
from sklearn.linear_model import LinearRegression; from own import _first_order_curves
rng=np.random.default_rng(5); n=1500; v,w=rng.normal(size=(2,n)); e=np.column_stack([0*v,.4*v,-.3*w]); P=np.exp(e); P/=P.sum(1)[:,None]; a=(rng.random(n)[:,None]>P.cumsum(1)).sum(1).astype(float); y=.3*a*(1+v)+v*w+rng.normal(size=n)
d=pd.DataFrame(dict(V=v,W=w,A=a,Y=y,p0=P[:,0],p1=P[:,1],p2=P[:,2]))
with _first_order_curves():
  for g in (("Q","g"),("g",),()):
    est=DRTMLE(outcome_learner=LinearRegression(),treatment_learner=Logit(),reduced_outcome_learner=Cubic(),reduced_mechanism_residual_learner=Cubic(),reduced_treatment_learner=Logit(),guard=g,cross_fit=False,simultaneous=False,random_state=0,g_bounds=(.001,.999),effect_modification=EffectModification(Linear(["V"]),Modifiers(["V"]),"difference",treatment=2.,reference=1.))
    r=est.fit(d,outcome="Y",treatment="A",covariates=["V","W"],treatment_probabilities={0.:"p0",1.:"p1",2.:"p2"}).single(); nu=r.nuisance; k=nu.scaler.range; Y=nu.scaler.scale(r.data.outcome); phi=np.column_stack([np.ones(n),v]); M=phi.T@phi/n
    q={t:logit(nu.outcome.arms[t]) for t in (1.,2.)}; H=phi*(((a==2)/P[:,2])-((a==1)/P[:,1]))[:,None]; m=(a>0); off=np.where(a==2,q[2.],q[1.])
    ep,_=irls(H[m],Y[m],np.ones(m.sum()),off[m]); Q={1.:expit(q[1.]-phi@ep/P[:,1]),2.:expit(q[2.]+phi@ep/P[:,2])}; D=0
    for t,s in ((2.,1),(1.,-1)):
        I=a==t; p=P[:,int(t)]; u=np.unique(p[I]); at=u[np.argmin(abs(u[None]-p[:,None]),1)]
        qr=np.column_stack([Cubic().fit(p[I],(phi[:,j]*(Y-Q[t]))[I]).predict(at) for j in (0,1)]) if "Q" in g else 0*phi
        D=D+s*(phi*Q[t][:,None]+qr+(I/p)[:,None]*(phi*(Y-Q[t])[:,None]-qr))
    b=np.linalg.solve(M,D.mean(0)); D=(D-phi*(phi@b)[:,None])@np.linalg.inv(M)*k; print(g,"point/SE, row/SE, rms/SD, SE rel",*("%.1e"%x for x in gaps(r,b*k,D)),{e.support.label for e in r.estimates.values()})
