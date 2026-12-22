import numpy as np,os,pickle
import tests.studies.sparse_arm_support as T
from scipy import stats
S=os.environ['S']; d=pickle.load(open(f'{S}/ir/d.pkl','rb')); c=T.BY_NAME['ct_equal100']; un=np.zeros(4000,bool); cf=[]
for e in T.ATT4:
    z=T.arrays(c,d[c.name],e); m=(z['lab']==1)&(z['c_lab']>=c.floor(e)); un|=m
    lm=z['lab']==1; cf+=[(z['c_fac'][lm].max(),z['c_fac'][~lm].min(),(lm==(z['c_fac']<2)).all())]
    r=T.covers(z,'raw_')[m]; w=(z['hi']-z['lo'])[m]; rw=(z['raw_hi']-z['raw_lo'])[m]
    print(e,m.sum(),'raw',r.mean().round(4),np.round(T.cp(int(r.sum()),len(r)),3),*[(v,T.covers(z,v+'_')[m].mean().round(3)) for v in('hc2','row_factor')],'width',np.median(w).round(3),np.median(rw).round(3),'full/half ratio med,min,max',np.round([np.median(w/rw),(w/rw).min(),(w/rw).max()],2), 'widened share>5x',)
    # alternative: m=3 hold with raw-reference df  ; exact factor no hold
    mid=(z['lo']+z['hi'])/2; h1=(z['hi']-z['lo'])/2/stats.t.ppf(.975,z['df'])  # se at m=3
    rawse=h1/np.sqrt(3); x=z['c_fac']; rows={}
    for nm,mm,df in(('m=3,few df31',np.full(4000,3.),31),('m=3,t(2)',np.full(4000,3.),2),('exact no hold df31',(x+1)/(x-1),31)):
        h=rawse*np.sqrt(mm)*stats.t.ppf(.975,df); print('   ',nm,'cov',(abs(mid-z['truth'])<=h)[m].mean().round(3),'med width ratio',np.median(2*h[m]/rw).round(2))
    q=z['raw_hi'][m]; s=T.supported(z); hw=T.half_width(z); print('    psi sd supp',z['psi'][s].std(),'conc',z['psi'][m].std(),'SE ratio raw conc approx', (rw/2/1.96).mean()/np.sqrt(np.mean((z['psi']-z['truth'])[m]**2)))
print('reps',un.sum(),cf)
