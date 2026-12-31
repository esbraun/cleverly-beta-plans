"""Separate the review's explicit five folds from the library default."""
import inspect
from amend import retry, kernel, coverx, settings, here
from cleverly.estimators import CTMLE

core=kernel()
assert CTMLE(strategy='oat').n_folds==10
src=inspect.getsource(coverx.one).replace('cross_fit=True,n_folds=5,','')
ns=vars(coverx).copy()
exec(src,ns)
path=here/('default-'+core+'.csv')
if not path.exists():
    path.write_text('law,seed,k,gap,noise,err,se,covered,status\n',newline='\n')
done={tuple(map(int,t.split(',')[:2])) for t in path.read_text().splitlines()[1:]}
with path.open('a',newline='\n') as f:
    for j in (0,3):
        for i in range(100):
            if (j,i) in done: continue
            retry.audit.clear()
            k,e,se,c,status=ns['one'](*settings[j][1:-1],i)
            gap,noise=(max((a[h] for a in retry.audit),default=0.) for h in (1,2))
            print(j,i,k,gap,noise,e,se,float(c),status.replace(',',' '),file=f,sep=',',flush=True)
            if i%25==0: print(j,i,status,flush=True)
