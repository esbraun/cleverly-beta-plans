import pickle, sys, numpy as np
from cleverly.riesz.min_distance import coordinate_descent as cd
C = pickle.load(open(sys.argv[1], "rb"))
S, D = C[("streamed", 9)], C[("dense", 9)]
print("solves", len(S), len(D), "streamed not converged", [i for i,x in enumerate(S) if not x[5]], "dense not", [i for i,x in enumerate(D) if not x[5]])
asym=[np.abs(x[0]-x[0].T).max() for x in S]; print("streamed asym per solve", ["%.1e"%a for a in asym])
for i in (16,17):
    gs,ms,rs,ss,sw,cv=S[i]; gd,md,rd,sd,swd,cvd=D[i]
    print(i,"start same?", (ss is None and sd is None) or (ss is not None and sd is not None and np.abs(ss-sd).max()), "r equal", np.array_equal(rs,rd))
    gsym=(gs+gs.T)/2
    for lab,g,m,st in [("streamed exact",gs,ms,ss),("streamed symG",gsym,ms,ss),("streamed upper-sym",np.triu(gs)+np.triu(gs,1).T,ms,ss),
                       ("streamed symG, dense m",gsym,md,ss),("dense G, streamed m",gd,ms,ss),("dense exact",gd,md,sd),("streamed symG, dense start",gsym,ms,sd)]:
        s=cd(g,m,rs,st); print("  ",lab,s.sweeps,s.converged)
    # asymmetry test on dense: add antisymmetric part of streamed vs symmetric noise only
    A=(gs-gs.T)/2; scale=np.abs(gs-gd).max()
    for seed in range(1):
        rng=np.random.default_rng(1); N=1000
        f_sym=f_asym=f_sasym=0
        for _ in range(N):
            e=rng.standard_normal(gd.shape)*scale; e=(e+e.T)/2
            f_sym += not cd(gd+e,md,rd,sd).converged
            f_asym += not cd(gd+e+A,md,rd,sd).converged
            f_sasym += not cd((gs+gs.T)/2+e,ms,rs,ss).converged
        print("  N",N,"dense+symnoise",f_sym,"dense+symnoise+streamed antisym part",f_asym,"symmetrized streamed+symnoise",f_sasym)
