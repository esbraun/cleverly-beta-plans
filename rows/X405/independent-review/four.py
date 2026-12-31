"""J=4 worker of few-cluster-arm-means LTMLE at main, with and without the guard, plus restoration."""
import warnings
from cleverly.learners import crossfit
from tests.studies import few_cluster_arm_means_ltmle_properties as p
from tests.studies.fold_floor import few_folds_allowed
warnings.simplefilter("ignore"); s=p.study; b=crossfit.MIN_SINGLE_SPLIT_FOLDS; n=s.fit_estimates
for w in (0,1):
    if w: s.fit_estimates=few_folds_allowed()(n)
    for k in p.keys(1):
        if k[1] in (4,5):
            try: r=p._fit_key(k,p._draw(k)); print(w,k[:2],len(r),r[0]["estimate"])
            except Exception as e: print(w,k[:2],type(e).__name__,str(e)[:70])
        assert crossfit.MIN_SINGLE_SPLIT_FOLDS==b
