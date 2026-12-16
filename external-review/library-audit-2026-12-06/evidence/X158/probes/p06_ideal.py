import numpy as np
from scipy.stats import norm
from common import law
import sys; GRID=np.array([float(x) for x in sys.argv[1].split(",")]); K=GRID.size; q=np.empty(K); q[0]=(GRID[1]-GRID[0])/2; q[-1]=(GRID[-1]-GRID[-2])/2; q[1:-1]=(GRID[2:]-GRID[:-2])/2; NN=int(sys.argv[2])
f=law(400000, 7); A=f.A.values; W1=f.W1.values; W2=f.W2.values; Y=f.Y.values
Q=lambda a: 1/(1+np.exp(-(-0.5+0.6*np.sin(a)+0.5*W1-0.4*W2)))
mean=2.5+0.6*W1-0.5*W2; g0=norm.pdf(A-mean)
X=np.column_stack([np.ones(K),GRID]); M=(X.T*q)@X
t=np.array([Q(a).mean() for a in GRID]); beta=np.linalg.solve(M, X.T@(q*t))
inr=(A>=GRID[0])&(A<=GRID[-1])
res=(np.column_stack([np.ones_like(A),A])*(inr*(Y-Q(A))/g0)[:,None])
plug=sum(q[j]*np.outer(Q(GRID[j])-X[j]@beta, X[j]) for j in range(K))
D=(res+plug)@np.linalg.inv(M).T
print("beta", beta, "ideal sd", D.std(0)/np.sqrt(NN), "residual-only sd", (res@np.linalg.inv(M).T).std(0)/np.sqrt(NN), "max 1/g0 in range", (inr/g0).max())
