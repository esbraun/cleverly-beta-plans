"""The shipped fit and the TMLE projection with trees of 5 and 40 rows a leaf, law two continuous, 1,000 rows, in sample."""
import sys;sys.path.insert(0,"../evidence")
import numpy as np, warnings, measure as M, fixed as F
from multiprocessing import Pool
from sklearn.tree import DecisionTreeRegressor as R, DecisionTreeClassifier as C
def go(s):
    warnings.simplefilter("ignore"); f,_=M.draw("two","continuous",1000,np.random.default_rng([s,1000])); o=[]
    for m in(5,40):
        try: r=M.fit(f,"continuous","two",reduced_outcome_learner=R(min_samples_leaf=m,random_state=0),reduced_treatment_learner=C(min_samples_leaf=m,random_state=0),reduced_mechanism_residual_learner=R(min_samples_leaf=m,random_state=0)); E=list(r.estimates.values()); o.append([e.psi for e in E]+[e.plugin_std_error for e in E])
        except Exception as z: o.append([np.nan]*6)
    return o
with Pool(2) as p: X=np.array(p.map(go,range(300000,300150),chunksize=4))
t=np.array([1,1,.5])
for i,m in enumerate((5,40)): b,se=X[:,i,:3],X[:,i,3:]; print("shipped, leaf",m,"draws",len(b),"failed",int(np.isnan(b[:,0]).sum()),"plain Wald cover",np.nanmean(abs(b-t)<1.96*se,0).round(3),"SE/spread",(np.nanmean(se,0)/np.nanstd(b,0)).round(3))
