# Cost of one direct point-mean representer fit with the rev-2 prototype (riesz_proto.py): dense
# tensor dictionary at k(n) = max(0, floor(n_train^(1/5)) - 4), unit-second-moment scaling, CNS A.1.1
# tuning with A.2 coordinate descent, c1 CV on 5 inner folds of each of 10 outer training folds.
import numpy as np, time, sys
exec(open('riesz_proto.py').read())
rng=np.random.default_rng(1); levels=int(sys.argv[1]) if len(sys.argv)>1 else 2
for n in (500,1000,2000,4000):
    W=np.column_stack([rng.uniform(-1,1,n),rng.uniform(-1,1,n),rng.integers(0,levels,n)])
    g=1/(1+np.exp(-(0.2+0.5*W[:,0]-0.4*W[:,1]+1.6*W[:,0]*W[:,1]*(2*(W[:,2]>0)-1)))); A=rng.binomial(1,g)
    folds=rng.permutation(n)%10; t0=time.time(); k=max(0,int((0.9*n)**0.2)-4); lv=tuple(range(levels))
    for v in range(10):
        tr=np.where(folds!=v)[0]; ref=W[tr]; inner=rng.permutation(len(tr))%5
        for c1 in (1.25,1,0.75,0.5):
            for u in range(5):
                itr=tr[inner!=u]; Bs=dense(W[itr],ref,k,levels=lv); fit(Bs*(A[itr]==1)[:,None],Bs,c1)
        Bs=dense(W[tr],ref,k,levels=lv); fit(Bs*(A[tr]==1)[:,None],Bs,1.0)
    print(f"levels={levels} n={n} k={k} p={Bs.shape[1]} seconds per member={time.time()-t0:.2f}")
