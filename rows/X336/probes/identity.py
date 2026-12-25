from pilot import *
rng=np.random.default_rng(3); psu,n,v=base(rng,SEVEN); w=rng.normal(size=n); x=rng.uniform(-1,1,n); a=rng.binomial(1,.4,n); y=.5*w+a*(.4+.5*v+.6*x)+rng.normal(size=n)
f=pd.DataFrame(dict(Y=y,A=a,V=v,X=x,W=w)); f,des=attach(f,"JK1",psu,rng,np.ones(n))
o=dict(outcome_learner=GLM(),treatment_learner=GLM(family="binomial"),random_state=0,q_bounds=(-14.,14.),outcome_by_arm=True)
d=lambda a,V:np.column_stack([np.ones(len(V)),np.full(len(V),a),np.asarray(V["V"],float),a*np.asarray(V["V"],float)])
for cf in (False,True):
  R=[]
  for kw in (dict(weights="wt",replicates=des),dict(id="psu")):
    r=TMLE(msm=MSM(design=d,terms=("1","a","v","av"),design_kind="known"),estimands=["msm"],n_folds=5,cross_fit=cf,**o).fit(CausalData.from_frame(f,outcome="Y",treatment="A",covariates=["W","V","X"],**kw)).single(); R.append({k:(e.variance,e.psi,e.reference_df,[p.deciding_df for p in e.deciding]) for k,e in r.estimates.items()})
  for k in R[0]: print(cf,k,R[0][k][0]/R[1][k][0],R[0][k][1:3],R[1][k][1:3])
