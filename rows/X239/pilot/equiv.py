import warnings; warnings.simplefilter("ignore")
from cleverly.estimators import TMLE,DRTMLE
from sklearn.linear_model import LogisticRegression,LinearRegression
from tests.studies import canonical_composite_drtmle as c
f,_=c.draw_from_seed(c.THREE_ARM,4000,5)
f["W1"]=(f.W==1)*1.;f["W2"]=(f.W==2)*1.
def go(d,ref,guard):
    L=lambda:LogisticRegression(C=1e6,max_iter=5000,tol=1e-12)
    k=dict(cross_fit=False,outcome_learner=L(),treatment_learner=L(),missingness_learner=L(),estimands=("ey","ate","rr","or"),simultaneous=False,g_bounds=(.01,.99),nuisance_bound=.01,random_state=0,reference=ref,tol=1e-10,max_iter=100)
    if guard:k.update(reduced_outcome_learner=LinearRegression(),reduced_mechanism_residual_learner=LinearRegression(),reduced_treatment_learner=LogisticRegression(C=1e6,max_iter=2000),max_outer=100)
    return (DRTMLE if guard else TMLE)(**k).fit(d,outcome="Y",treatment="A",covariates=["W1","W2"],delta="Delta",treatment_delta="DeltaA").single()
g=f.copy(); m={"low":"zz","mid":"aa","high":"mm"}; g["A"]=g.A.map(m)
for G in (0,1):
    a=go(f,"high",G).estimates; b=go(g,"mm",G).estimates; h=go(f,"mid",G).estimates
    def tr(n):
        for k,v in m.items(): n=n.replace(k,v)
        return n
    print("guard",G,"relabel",max(abs(a[n].psi-b[tr(n)].psi)+abs(a[n].std_error-b[tr(n)].std_error) for n in a),
      "ref change levels",max(abs(a[n].psi-h[n].psi)+abs(a[n].std_error-h[n].std_error) for n in a if n.startswith("ey")),
      "reverse rr", abs(a["rr[mid vs high]"].psi*h["rr[high vs mid]"].psi-1), [round(1/x,12) for x in h["rr[high vs mid]"].ci][::-1],[round(x,12) for x in a["rr[mid vs high]"].ci], list(h), h["ate[low vs mid]"].support.label)
