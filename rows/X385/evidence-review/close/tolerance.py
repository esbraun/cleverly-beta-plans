from pathlib import Path
exec(Path("scratch/models.py").read_text().split("for case,draws")[0])
for s in range(10):
    g=np.random.default_rng(38500+s)
    a,v=g.integers(2,size=(2,400))
    w=g.random(400)
    y=np.where((v==1)&(a==1)&(w>.5),0.,g.gamma(2,2.5,400))
    def design(l,t,h):
        return np.c_[np.ones(400),.7*np.asarray(h['V'])]
    def weights(l,t,h):
        return np.where(np.asarray(h['V'])==1,1e8,1.)
    msm=MSM(design=design,terms=('low','slope'),design_kind='known',
            link='identity',weights=weights,weights_kind='known')
    r=LTMLE({'r':rule},msm=msm,n_folds=1,random_state=0,q_bounds=(-1,2000),
        outcome_learner=LinearRegression(),treatment_learner=LogisticRegression()).fit(
        pd.DataFrame(dict(A=a,V=v,W=w,Y=y)),outcome='Y',
        treatment=['A'],baseline=['V','W'],time_varying=[[]])
    J=m.projection.jacobian
    b=m.model.weighted_design[:,0].T
    e=r.estimates['msm_regimen[low]']
    def ratio(L): return '%.2g'%(abs(L[0,v==1]).max()/abs(L[0,v==0]).max())
    print(s,ratio(np.linalg.solve(J,b)),ratio(np.linalg.inv(J)@b),
          e.supplies_inference,e.ci[0]<=5<=e.ci[1])
