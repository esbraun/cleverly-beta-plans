# Is the rev-3 grid's lower edge (1/4) binding? Law NA, default dictionary, fixed c1 in
# {1/2, 3/8, 1/4, 3/16, 1/8}: mean relative error per arm at n = 2000, 4000 (training 0.9 n), R draws.
import sys
exec(open('/home/user/cleverly-beta-plans/rows/R1/proto/rev3/common.py').read())
R=int(sys.argv[1]); rng=np.random.default_rng(7); g1=ex(LAWS["NA"][0]()); PA={1:g1,0:1-g1}; G=(0.5,0.375,0.25,0.1875,0.125)
for n in (2000,4000):
    m=int(0.9*n); J=max(4,int(m**0.2)); E={}
    for r in range(R):
        W,A,_=sample(m,"NA",rng); Bs=cos_dense(W,W,J); Bq=cos_dense(Wq,W,J)
        for a in (1,0):
            for c,rho in path(Bs*(A==a)[:,None],Bs,G).items(): E.setdefault((a,c),[]).append(relerr(Bq@rho,PA[a]))
    for a in (1,0): print(f"NA n={n} arm{a}: "+" ".join(f"{c:g}:{np.mean(E[(a,c)]):.3f}" for c in G))
