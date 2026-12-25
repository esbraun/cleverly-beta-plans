from scipy.stats import binom,beta
import numpy as np
def ends(n,a=.01):
    k=np.arange(n+1); return beta.ppf(a/2,k,n-k+1), beta.ppf(1-a/2,k+1,n-k)
for n in (20000,60000):
    lo,hi=ends(n); lo[0]=0; hi[-1]=1; k=np.arange(n+1)
    two=(lo>=.94)&(hi<=.97); one=lo>=.94; ctl=(hi<.95)&~two; ctl90=hi<.90
    for p in (.92,.93,.935,.943,.945,.947,.95,.96,.965,.967,.968,.975,.99): 
        w=binom.pmf(k,n,p); print(n,p,'two',round(w[two].sum(),4),'low',round(w[one].sum(),4),'control',round(w[ctl].sum(),4))
