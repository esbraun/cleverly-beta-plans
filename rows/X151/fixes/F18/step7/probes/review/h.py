import numpy as np,os,pickle
import tests.studies.sparse_arm_support as T
S=os.environ['S'];d=pickle.load(open(f'{S}/ir/d.pkl','rb'))
for e in T.ATT4:
    z=T.arrays(T.BY_NAME['ct_equal100'],d['ct_equal100'],e); w=(z['hi']-z['lo'])/(z['raw_hi']-z['raw_lo']); f=z['c_fac']
    a=(f>=1.9)&(f<2);b=(f>=2)&(f<2.1); print(e,a.sum(),b.sum(),'width x below/above 2',np.median(w[a]).round(2),np.median(w[b]).round(2),'df above',np.median(z['df'][b]))
# SE of label law
for e in('ate','ey1','ey0','att'):
    p=[1-np.mean(T.arrays(T.BY_NAME[c],d[c],e)['lab']) for c in T.RULE3_CELLS]; n=[10400,4000,4000]; k=[.25,.25,.5]
    print(e,sum(a*b for a,b in zip(k,p)),'se',np.sqrt(sum(a*a*q*(1-q)/m for a,q,m in zip(k,p,n))))
