"""Report all conditional denominators before declaration. No sampling."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import binom
from tests.studies import x433 as s

def error(size,q,p,control):
    n=np.arange(1,size+1) if q!=1 else np.array([size])
    k=binom.isf(.005,n,.92)+1
    miss=binom.sf(k-1,n,p) if control else binom.cdf(k-1,n,p)
    return (1-q)**size+binom.pmf(n,size,q)@miss

def faults(j,x):
    s.check_hooks(j,x)
    for field in ('hook','calls','moves','added','omitted'):
        y=x.copy()
        y[field]=0 if y[field].sum() else 1
        try:
            s.check_hooks(j,y)
        except ValueError:
            continue
        raise AssertionError((j,field))

def main():
    root=Path(__file__).parent
    d=pd.concat([pd.read_csv(root/f"smoke-{side}.csv",names=s.columns,keep_default_na=False) for side in range(2)])
    assert len(d)==5600 and not d.duplicated(['j','i','key']).any()
    s.design()
    v=s.summary(d)
    v.to_csv(root/'smoke-summary.csv',index=False)
    for (j,key),x in d.groupby(['j','key']):
        assert sorted(x.i)==list(range(400))
        faults(j,x)
        print(j,key,'no calls',sum(x.calls==0),'totals',*x[['hook','calls','moves','added','omitted']].sum(),'5 faults rejected')
    print('cell key group hits/n p point_error planned_error')
    gates=v.loc[v.gate]
    assert len(gates)==18
    for r in gates.itertuples():
        q=1. if r.group=='all' else (1-(.0005 if r.j in (0,1,4) else .00012))**2000
        control=r.j>=4
        e=error(s.R,q,r.coverage,control)
        planned=error(s.R,q,.92 if control else .95,control)
        print(r.j,r.key,r.group,f'{r.hits}/{r.n}',f'{r.coverage:.5f} {e:.8g} {planned:.8g}')
        if e>.02:
            for size in range(4900,10001,100):
                risk=error(size,q,r.coverage,control)
                if risk<=.02:
                    print('First 100-fit multiple at smoke rate',size,risk)
                    break
if __name__=='__main__':
    main()
