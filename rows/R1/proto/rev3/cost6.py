# Cost of one default direct point-mean representer fit (rev 3): tensor cosine J(n_train), scalar
# penalty, c1 by 5-fold inner CV over the six-value grid with warm starts along the grid (6 x 5
# inner solves plus 6 on the full training fold), 10 outer folds, A.2 coordinate descent.
# usage: cost6.py LEVELS (joint categorical cells: 2 or 4)
import sys, time
exec(open('/home/user/cleverly-beta-plans/rows/R1/proto/rev3/common.py').read())
L=int(sys.argv[1]) if len(sys.argv)>1 else 2; rng=np.random.default_rng(1); lv=tuple(range(L))
for n in (500,1000,2000,4000):
    W=np.column_stack([rng.uniform(-1,1,n),rng.uniform(-1,1,n),rng.integers(0,L,n)])
    g=ex(0.2+0.5*W[:,0]-0.4*W[:,1]+1.6*W[:,0]*W[:,1]*(2*(W[:,2]>0)-1)); A=rng.binomial(1,g)
    folds=rng.permutation(n)%10; t0=time.time()
    for v in range(10):
        tr=np.where(folds!=v)[0]; J=max(4,int(len(tr)**0.2)); Bs=cos_dense(W[tr],W[tr],J,levels=lv)
        cv_fit(Bs*(A[tr]==1)[:,None],Bs,rng)
    print(f"cells={L} n={n} J={J} p={Bs.shape[1]} seconds per member={time.time()-t0:.2f}")
