import sys; sys.path.insert(0,"/tmp/x336")
from pilot import *
import warnings
rng=np.random.default_rng(5); psu,n,v=base(rng,(10,10,10,9,9,8)); x,w=rng.uniform(-1,1,n),rng.normal(size=n); a=rng.binomial(1,.4,n)
y=.5*w+a*(.4+.5*v+.6*x)+rng.normal(size=n); f=pd.DataFrame(dict(Y=y,A=a,V=v,X=x,W=w))
f,des=attach(f,"JKn",psu,rng,np.ones(n))
def go(model,mk,**d):
    with warnings.catch_warnings(record=True) as W:
        warnings.simplefilter("always")
        r=CausalStudy(f,design=PointTreatment(outcome="Y",treatment="A",adjustment=("W","V","X"),weights="wt",**d)).identify(ConditionalContrast(Modifiers(mk),model=model)).estimate(n_folds=5,outcome_learner=GLM(),treatment_learner=GLM(family="binomial"),random_state=0,q_bounds=(-14.,14.),outcome_by_arm=True)
    print("warnings:",[str(m.message)[:110] for m in W]); return r
for nm,d in (("rep",dict(replicates=des)),("cluster",dict(cluster="psu"))):
    r=go(Linear(["V","X"]),["V","X"],**d); print("==",nm)
    for k,e in r.estimates.items(): print("  ",k,round(np.sqrt(e.variance),4),e.inference,"ref",e.reference_df,"design",e.design_df,"score",e.score)
    c=r.contrast(lambda t:t[0]+t[1],["cate_projection[(intercept)]","cate_projection[V]"]); print("  contrast se",np.sqrt(c.variance),"ref",c.reference_df,c.inference,(c.ci if c.supplies_inference else None))
    cu=r.effect_curve(); g={"V":[1.,0.],"X":[0.,0.]}; print(cu.predict(g,interval=True).round(4).to_string()); print("  refdf",cu.model.reference_df,cu.model.references(g))
    h=r.heterogeneity_test(); print("  het",h.p_value,h.reference,h.reference_df)
