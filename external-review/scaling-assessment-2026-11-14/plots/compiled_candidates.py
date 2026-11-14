"""Bounded by run.py; one existing-library AUC comparison, no production change."""
import os,sys,time,json,resource,warnings
sys.path.insert(0,'/workspace/cleverly-tmle/src')
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[key]='1'
import numpy as np
from cleverly.validation.nuisance import _weighted_auc
from sklearn.metrics import roc_auc_score
rng=np.random.default_rng(721); n=int(sys.argv[2]) if len(sys.argv)>2 else 1_000_000
pred=rng.uniform(size=n); actual=rng.binomial(1,pred); weights=rng.uniform(.5,2,size=n)
rows=[]
for distribution,probabilities in [('continuous_unique',pred),('rounded_ties',np.round(pred,3))]:
 functions=[('cleverly_python_tie_loop',lambda:_weighted_auc(probabilities,actual,weights)),('existing_sklearn_roc_auc_score',lambda:roc_auc_score(actual,probabilities,sample_weight=weights))]
 if distribution=='rounded_ties':functions.reverse()
 for label,fn in functions:
  start=time.perf_counter(); value=fn();elapsed=time.perf_counter()-start
  rows.append({'distribution':distribution,'implementation':label,'seconds':elapsed,'value':value,'process_peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss})
 values=[r['value'] for r in rows if r['distribution']==distribution]
 assert abs(values[1]-values[0])<1e-12,(distribution,values)
small_p=np.array([.2,.2,.5,.8,.8]);small_y=np.array([0.,1.,0.,0.,1.]);small_w=np.array([1.,2.,0.,3.,4.])
small_cleverly=_weighted_auc(small_p,small_y,small_w)
small_sklearn=roc_auc_score(small_y,small_p,sample_weight=small_w)
assert abs(small_cleverly-small_sklearn)<1e-12
# Both return NaN when one class has zero total weight, preserving the guard's value.
with warnings.catch_warnings():
 warnings.simplefilter('ignore')
 zero_class_cleverly=_weighted_auc(np.array([.1,.9]),np.array([0.,1.]),np.array([1.,0.]))
 zero_class_sklearn=roc_auc_score(np.array([0.,1.]),np.array([.1,.9]),sample_weight=np.array([1.,0.]))
assert np.isnan(zero_class_cleverly) and np.isnan(zero_class_sklearn)
print(json.dumps({'case':'auc_compare','status':'ok','process_peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'measurements':{},'n':n,'seed':721,'order':'same process, one observation per implementation/distribution; source first unique, sklearn first tied','candidates':rows,'small_weighted_tie_zero_weight':{'cleverly':small_cleverly,'sklearn':small_sklearn},'zero_total_weight_class':'both NaN','equivalence_absolute_tolerance':1e-12}))
