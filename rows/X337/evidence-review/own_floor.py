"""One draw of the rare law: the arm mean by floor."""
import sys; seed=int(sys.argv[1]); sys.argv=["x","rare","0","20000","t"]; exec(open("own_point.py").read())
d,t=gen(seed); print("events by arm",d.groupby("a").y.sum().tolist(),"truth",t)
g=LogisticRegression().fit(d[["w"]],d.a).predict_proba(d[["w"]])[:,1]; e=d[(d.y==1)]; print("largest weights of the control events",np.sort(1/(1-g[e.index[e.a==0]]))[-3:])
for al in ("auto",.9995,1-1e-9):
    r=TMLE(treatment_learner=LogisticRegression(),outcome_learner=LogisticRegression(),n_folds=2,random_state=0,estimands=["ate","ey"],alpha=al).fit(d,outcome="y",treatment="a",covariates=["w"]).single(); show(str(al),r,["ey[0]"]); info(r)
