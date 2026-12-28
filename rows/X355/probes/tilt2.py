"""A strong tilt of a rare level (.5% of 2,000), then a policy that treats .9: nobody holds (1, 1). U with the tilted share, and coverage with logistic learners."""
exec(open("tilt.py").read().split("for ln in")[0])
hi=Stochastic(lambda h:(lambda z:np.c_[1-z,z])(np.where(np.asarray(h["A1"])==1,.9,.5)),"hi",density_kind="known"); lr=lambda:LogisticRegression(C=np.inf,max_iter=1000)
def one(s,n=2000,D=100.):
    g=np.random.default_rng(s); W=g.integers(0,2,n); A1=np.zeros(n,int); A1[g.choice(n,10,replace=False)]=1; A2=np.where(A1==1,0,g.integers(0,2,n)); Y=(g.random(n)<.3)*1.
    proto.LOG.clear(); e=next(iter(IPSI({"q":DynamicRegimen("q",(Incremental(D),hi))},outcome_learner=lr(),pseudo_learner=LinearRegression(),treatment_learner=lr(),n_folds=1,random_state=0,simultaneous=False).fit(pd.DataFrame(dict(W=W,A1=A1,A2=A2,Y=Y)),outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],[]]).estimates.values()))
    p=.005*D/(.005*D+.995); t=.3+p*.9*.3; return proto.LOG[0][1],p*.9,proto.LOG[0][1]*(e.psi*(1-e.psi))**.5/e.plugin_std_error,e.ci[0]<=t<=e.ci[1]
print("U, by hand, B, coverage (risk .6 in the empty history)",np.mean([one(s) for s in range(30)],0).round(3))
