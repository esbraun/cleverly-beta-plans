# Seconds per FLEX fit as declared in rev 3 (10 outer folds, both arms, Newton to 1e-9) on NA, and
# Newton iterations used; the rev-2 knot rule with the same vanishing penalty for comparison.
import time
exec(open('/home/user/cleverly-beta-plans/rows/R1/proto/rev3/common.py').read())
rng=np.random.default_rng(3)
for n in (1000,2000,4000):
    W,A,Y=sample(n,"NA",rng); folds=rng.permutation(n)%10
    for name,k in (("rev-3",flex_k(int(0.9*n))),("rev-2 knots",flex_k_rev2(n))):
        t0=time.time()
        for v in range(10):
            tr=folds!=v
            for a in (1,0): ridge_logit(flex_basis(W[tr&(A==a)],W[tr],k),Y[tr&(A==a)])
        print(f"n={n} {name} k={k}: {time.time()-t0:.2f} s per fit")
