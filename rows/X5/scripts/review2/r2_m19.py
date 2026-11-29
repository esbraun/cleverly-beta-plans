import numpy as np, pop, disc
disc.NW=8
P,b=disc.tables(20261129); L=disc.law_from(P,b)
blocks=[(1,1),(1,0),(0,0)]
th=np.array([disc.theta_static(P,b,*k) for k in blocks])
wrong=disc.perturbed(L,7)
nu={k:v.copy() for k,v in L.truth.items()}; nu["Q"]=wrong["Q"]
for us in ("plan","lemma1"):
    print(us, "q-only TMLE limit minus truth per block:", np.round(pop.static_fit(L,nu,blocks,ustyle=us)-th,6))
