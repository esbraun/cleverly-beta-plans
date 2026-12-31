"""Independent full-row prediction checks on each recovered five-fold block."""
import inspect
import numpy as np
from challenge import r, kernel, coverx, settings, here, oracle

core=kernel()
r.install()
r.done=1
src=inspect.getsource(coverx.one).replace(".single()['ate']",'.single()').replace('lo,hi=r.ci','return r')
ns=vars(coverx).copy()
exec(src,ns)
path=here/('optima-'+core+'.csv')
if not path.exists():
    path.write_text('law,seed,blocks,error,gap\n',newline='\n')
done={tuple(map(int,t.split(',')[:2])) for t in path.read_text().splitlines()[1:]}
with path.open('a',newline='\n') as out:
    for j,(_, *args,n) in enumerate(settings[:3]):
        for i in range(n):
            if (j,i) in done: continue
            r.audit.clear()
            result=ns['one'](*args,i)
            assert not isinstance(result,tuple),(j,i,result)
            st=r.st.fitted_stack(result)
            pr=st.problem
            assert st.targeted_mismatch<=1e-10 and len(pr.maps)==len(r.rescues)
            err=0.
            for arm,k in pr.maps:
                state=pr._arm_state(st.theta,arm,k)
                v=pr.arms[arm].basis(state.q)[:,1]
                train=pr.training[k].astype(bool)
                y=pr.arms[arm].indicator
                truth=oracle(v[train],y[train],pr.mass[train],3,v)
                diff=np.max(abs(truth-state.mechanism))
                assert diff<1e-10,(j,i,arm,k,diff)
                err=max(err,diff)
            print(j,i,len(pr.maps),err,st.targeted_mismatch,file=out,sep=',',flush=True)
            if i%100==0: print(j,i,err,flush=True)
