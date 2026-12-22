import numpy as np,os,pickle
import tests.studies.sparse_arm_support as T
S=os.environ['S']; data=pickle.load(open(f'{S}/ir/d.pkl','rb'))
print('CT',T.CT,'IID',T.IID, 'bar',T.RULE3_SHARE,T.RULE3_CELLS)
arr=lambda c,e:T.arrays(T.BY_NAME[c],data[c],e)
sh={}
for e in T.ATT4:
    for c in T.RULE3_CELLS:
        z=arr(c,e);F=T.BY_NAME[c].floor(e)
        sh[c,e]=(np.mean(z['c_lab']>=F),np.mean(z['lab']==0),np.mean(T.supported(z)), int((z['outranked']==1).sum()))
    for k in range(3):
        law=((sh['iid_equal100',e][k]+sh['iid_equal100_noid',e][k])/2+sh['ct_equal100',e][k])/2
        print(e,['count','lab','sup'][k],[round(sh[c,e][k],5) for c in T.RULE3_CELLS],'law',round(law,5))
    z=arr('ct_equal100',e); F=T.BY_NAME['ct_equal100'].floor(e)
    conc=(z['c_fac']<2)&(z['c_lab']>=F); cv=T.covers(z); rv=T.covers(z,'raw_')
    hw=(z['hi']-z['lo'])/2; rw=(z['raw_hi']-z['raw_lo'])/2
    print('  conc n',conc.sum(),'df',np.unique(z['df'][conc]),'raw_cov conc',rv[conc].mean(),'ship cov conc',cv[conc].mean(),'width x',np.median((hw/rw)[conc]))
    s=T.supported(z); print('  supp',s.sum(),'cov',T.coverage(s,cv),'raw cov supp',rv[s].mean(),'all cov ship',cv.mean(),'raw all',rv.mean(),'c_fac q',np.quantile(z['c_fac'],[.01,.05,.25,.5]), 'df q',np.quantile(z['df'][s],[0,.05,.5]))
    # without concentrate: HC factor uncorrected, bins
    for lo,hi in((2,2.5),(2.5,3),(3,4),(4,6),(6,10),(10,99)):
        m=(z['c_fac']>=lo)&(z['c_fac']<hi); print('    c_fac',lo,hi,m.sum(),'cov',cv[m].mean().round(4),'raw',rv[m].mean().round(4),'df med',np.median(z['df'][m]),'mult',np.median((hw/rw)[m]).round(3))
    # what-if removed hold: t(df raw)?
import inspect
for n in ('BANDS','ATT_POOL','ATT_POOL_D7','COVERAGE','CALIBRATION','MUTATIONS'):
    print(n,'ct_equal100' in repr(getattr(T,n)))
# all cells: any gate where lab differs from count rule?
