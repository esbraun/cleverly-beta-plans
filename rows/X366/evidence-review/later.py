from base import *
def seeds(i):
    return [int(j)%(2**31-1) for j in np.random.SeedSequence(i).generate_state(2)]
z=d.copy()
z.loc[fold(seeds(0)[1]),"w"]=0
class Bomb(LinearRegression):
    def fit(self,*args,**kw):
        raise RuntimeError("learner ran")
for learner in (Bomb(),LinearRegression()):
    run(z,CTMLE,repeats=2,selection_folds=5,outcome_learner=learner)
def empty(w,s,V):
    return [j for j,(_,ix) in enumerate(random_partition(n,V,seed=s))
            if not np.any(w[ix]>0)]
print([empty(z.w.to_numpy(),s,5) for s in seeds(0)])
for k in (20,50,240):
    w=np.arange(n)<k
    print(k,sum(not empty(w,s,5) and bool(empty(w,t,5))
                for s,t in map(seeds,range(1000))))
