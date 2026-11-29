import numpy as np, pop
from pop import ex, lg
L=pop.law_S("S"); G=L.Gtrue; W1w,W2w=L.Ww[0],L.Ww[1]
g1=ex(lg(G)-4*W1w*W2w); n=2000; lb=5/(np.sqrt(n)*np.log(n))
print(f"bound {lb:.4f}; true g in [{G.min():.4f},{G.max():.4f}]; g1 in [{g1.min():.4f},{g1.max():.4f}]")
print(f"P_W(min(g1,1-g1)<bound) = {np.sum(L.pw*(np.minimum(g1,1-g1)<lb)):.4f}; P_W(<0.05) = {np.sum(L.pw*(np.minimum(g1,1-g1)<0.05)):.4f}")
print(f"E_W[g/g1 + (1-g)/(1-g1)] = {np.sum(L.pw*(G/g1+(1-G)/(1-g1))):.2f} (truth 2)")
