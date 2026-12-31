import numpy as np
x=np.load('scratch/t1_0_1.npz')
for n in (2,3,4,5,6):
 y=np.load(f'scratch/t{n}_0_1.npz')
 print(n,[(k,np.abs(y[k]-x[k]).max().item(),np.count_nonzero(y[k]!=x[k])) for k in x])
 if n==4: print(np.c_[x["trace"],y["trace"]][:5])
