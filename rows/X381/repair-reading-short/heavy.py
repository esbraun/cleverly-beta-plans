from common import *
if hasattr(ec,'_pair_lost'):
 ns=vars(ec).copy()
 exec(inspect.getsource(ec._pair_lost).replace('    return outside, missed','    stats[:]=[outside,own,missed];return outside, missed'),ns)
 ec._pair_lost=ns['_pair_lost']
stats=[]
for j in (40,80):
 one=frame(pattern(30,0.,1.),seed=5)
 d=pd.concat([one]*j,ignore_index=True).assign(psu=np.repeat(np.arange(j),30))
 for scale in SCALES:
  for factor in (1000.,10000.):
   stats.clear()
   if hasattr(ec,'_pair_lost'):ns['stats']=stats
   try:
    q=assess(d.assign(Z=-d.S,wt=np.where(d.S,.9,.9*factor)),scale,cluster='psu',weights='wt')
    result=(q.status,q[key].psi,q[key].plugin_std_error)
   except Exception as e: result=str(e)[:80]
   print(j,scale,factor,stats,result)
