"""Finding 1: a prefitted model, by where it sits, fitted again after the fit."""
from part_b_common import *
class Cached(LinearRegression):
    "a prefitted model whose fitted state holds something uncopyable"
def run(name,wrap,lock=False):
    m=LinearRegression().fit(X,Y)
    if lock: m.lock_=threading.Lock()
    try:
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always"); r=fit(wrap(m))
        w=[x for x in w if "cop" in str(x.message)]
    except Exception as e: print(name,type(e).__name__,str(e)[:200]);return
    a=refit(r)
    try: s=loads(dumps(r)); sv=refit(s)
    except Exception as e: s=None; sv=type(e).__name__
    m.fit(X[:60],2*Y[:60])
    print(f"{name:22} fit {num(r)} refit {a} after edit {refit(r)} saved-before {sv} warned {len(w)}")
G=lambda m:GridSearchCV(TransformedTargetRegressor(),{"regressor":[FrozenEstimator(m)]},cv=2)
run("frozen",FrozenEstimator)
run("grid dict",G)
run("grid list-of-dicts",lambda m:GridSearchCV(TransformedTargetRegressor(),[{"regressor":[FrozenEstimator(m)]}],cv=2))
run("grid object array",lambda m:GridSearchCV(TransformedTargetRegressor(),{"regressor":np.array([FrozenEstimator(m)],dtype=object)},cv=2))
run("TTR",lambda m:TransformedTargetRegressor(FrozenEstimator(m)))
run("frozen+lock",FrozenEstimator,True)
run("grid+lock",G,True)
run("unfrozen fitted",lambda m:m)
