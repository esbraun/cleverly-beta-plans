from pathlib import Path
exec(Path("plans/rows/X369/evidence-review/pair.py").read_text().split("rng=")[0])
for j in [30,100]:
    rng=np.random.default_rng(369)
    y=rng.normal(size=(j,2))
    d=pd.DataFrame(dict(W=np.tile([-1,1],2*j),id=np.repeat(np.arange(j),4),A=np.tile([0,0,1,1],j),Y=y.ravel().repeat(2)))
    r=LTMLE([DynamicRegimen("q",(policy(best),))],outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),
        n_folds=5,q_bounds=(-10.,10.),random_state=0,simultaneous=False).fit(d,outcome="Y",baseline=["W"],treatment=["A"],id="id")
    e=next(iter(r.estimates.values()))
    f=r.repeats[0].folds.assignment[::4]
    x=np.array([y[f==k,y[f!=k].sum(0).argmax()] for k in range(5)])
    se=np.linalg.norm(x-x.mean(1,keepdims=True))/j
    print(j,e.psi,x.mean(),e.std_error,se,e.std_error/se,e.reference_df)
