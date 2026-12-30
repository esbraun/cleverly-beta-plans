import numpy as np
a,b=[np.loadtxt("scratch/"+name+".txt") for name in ("main","held")]
assert (a[:,:3]==b[:,:3]).all()
for setting in (0,5):
 s=(a[:,1]==setting)&(a[:,2]==1)
 x,y=a[s,5:],b[s,5:]
 print(setting,s.sum(),"flags",x.sum(),y.sum(),"fits",x.any(1).sum(),y.any(1).sum(),"main only",((x>y)&(y==0)).sum(),"held only",(y>x).sum(),"failed",a[s,3].sum(),b[s,3].sum())
 for i in np.where(x.any(1)!=y.any(1))[0][:6]:
    print(a[s][i,0],x[i].sum(),y[i].sum(),a[s][i,4],b[s][i,4])
