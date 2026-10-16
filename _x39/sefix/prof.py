import sys, time, numpy as np, cProfile, pstats
sys.path[:0]=['/home/claude/x39-head-wt/src','/home/claude/x39-head-wt']
sys.path.insert(0,'/home/claude/cleverly-beta-plans/_x39/sefix')
import eng
from tests import discrete_law_longitudinal_horizon as law_
from tests import long_horizon_design as D
c,plans,n=D.band_config('S2')
df=law_.draw(5,3,n,901233938,c.law)
fr=eng.sample_frame(df,5,3); p=fr.p
Ps={pl:eng.Plan(fr,pl) for pl in plans}
for pl in plans: Ps[pl].run(p,warm=False,keep=True)
rng=np.random.default_rng(0)
for pl in plans:
    t0=time.time()
    for b in range(10):
        cc=rng.multinomial(n,np.full(n,1.0/n))/n; Ps[pl].run(cc)
    print(pl,(time.time()-t0)/10)
cProfile.run('[Ps["mix"].run(rng.multinomial(n,np.full(n,1.0/n))/n) for _ in range(5)]','pr.out')
pstats.Stats('pr.out').sort_stats('cumtime').print_stats(12)
