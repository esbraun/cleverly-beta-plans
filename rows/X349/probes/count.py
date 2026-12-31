import sys, time
from collections import Counter
from reproduce import *

def run(cost, risk, count, interior=False):
    start=time.process_time()
    stats=Counter()
    warnings.simplefilter('ignore')
    for i in range(count):
        try:
            res=fit(i,cost,risk,modify=lambda f,r: f.update({'Y':f.Y+.5}) if interior else None,
                    **({'q_bounds':(0,3)} if interior else {}))
            e=read(res)
        except Exception as err:
            print(i,type(err).__name__,str(err)[:100])
            stats['error']+=1
            continue
        from cleverly.inference._projection_leverage import DecidingCombination
        part=DecidingCombination(next(iter(res.estimates.values())).deciding[0].design,effect)
        from cleverly.exceptions import CapabilityError
        try: shown=np.isfinite(e.ci[0])
        except CapabilityError: shown=False
        stats[e.inference]+=1
        if i==0:
            print(cost,risk,e.psi,e.inference,e.plugin_std_error,str(e.support)[:300],part.silent_share)
        ic=np.column_stack([v.influence_curve for v in res.estimates.values()])@effect
        stats['raw hit']+=int(not shown and abs(e.psi)<=1.96*np.linalg.norm(ic)/len(ic))
        stats['shown']+=int(shown)
        stats['df ok']+=int(part.deciding_df>=2)
        stats['loads']+=int(part.extrapolates)
        stats['loads and <=.1']+=int(part.extrapolates and part.silent_share<=.1)
        stats['hidden hit']+=int(not shown and abs(e.psi)<=1.96*e.plugin_std_error)
        if i%50==49 or i==count-1:
            print(cost,risk,i+1,stats,time.process_time()-start,flush=True)
if __name__=='__main__':
    if len(sys.argv)>2:
        run(True,.05,int(sys.argv[1]),True)
        run(True,.5,int(sys.argv[1]),True)
        run(False,.5,int(sys.argv[1]))
    else:
        for cost in (True,False): run(cost,.05,int(sys.argv[1]))
