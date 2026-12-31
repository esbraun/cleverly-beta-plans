from common import *
ns=vars(ec).copy()
exec(inspect.getsource(ec._pair_lost).replace('    return outside, missed','    stats[:]=[outside,own,missed];return outside, missed'),ns)
stats=ns['stats']=[]
ec._pair_lost=ns['_pair_lost']
for seed in range(4):
 j=40
 v=np.tile(np.indices((3,2,2,2)).reshape(4,-1),j).astype(float)
 rng=np.random.default_rng(seed)
 ix=np.concatenate([24*i+rng.permutation(24) for i in range(j)])
 s,a,b,r=v[:,ix]
 s=(s>0).astype(float)
 b=(1-s)*(2*b-1)
 y=.5+s*(2*r-1)*.00025
 d=pd.DataFrame(dict(Y=y,A=a,W=b,S=s,psu=np.arange(len(s))//24))
 call=pair_of(d,'difference',pytest.MonkeyPatch(),cluster='psu',q_bounds=(0.,1.))
 for power in (11,15):
  g=1+10.**-power-1
  z=s*(1+g)+g*.002*b
  stats.clear()
  try: result=call(s,z).status
  except Exception as e:result=str(e)[:24]
  print(seed,power,stats,result)
