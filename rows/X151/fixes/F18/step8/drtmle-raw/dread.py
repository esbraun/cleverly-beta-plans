import numpy as np,sys
S=sys.argv[1]
a=np.vstack([np.load(f'{S}/drraw/{k}.npy') for k in range(3)]); print(a.shape,len(set(a[:,0])))
from math import sqrt
for i,e in enumerate(('EY1','ATE')):
    psi,tr,lo,hi,df,lab,cl,rlo,rhi,sh=a[:,1+10*i:11+10*i].T
    cov=(lo<=tr)&(tr<=hi); rc=(rlo<=tr)&(tr<=rhi); s=lab==0
    from scipy.stats import t,norm
    se=(rhi-rlo)/2/1.959964
    print(e,'n',len(psi),'labelled',lab.mean(),'cov',cov.mean(),'cov supp',cov[s].mean(),s.sum(),'raw cov',rc.mean(),'raw supp',rc[s].mean(),
     'SEraw/SD all',np.sqrt((se**2).mean())/psi.std(ddof=1),'supp',np.sqrt((se[s]**2).mean())/psi[s].std(ddof=1),'width/raw med',np.median((hi-lo)/(rhi-rlo)),'bias',(psi-tr).mean(), 'df rng',df.min(),np.median(df),'shift',np.abs(sh).max())
