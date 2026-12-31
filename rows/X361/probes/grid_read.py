"""python grid_read.py inside probes. Final summaries from complete draws only."""
from pathlib import Path
from contextlib import redirect_stdout
import pandas as pd
import numpy as np
from collections import Counter

def key(x):
    return (x.n,x.slot,x.k)

def show(g):
    v=g[g.hit>=0]
    if not len(v): return '0 fits'
    return ' '.join(str(round(float(x),4)) for x in (
        len(g),len(v),v.h0.mean(),v.h1.mean(),v.hit.mean(),v.se.mean()/v.psi.std(),
        v.supported.sum(),v.loc[v.supported==1,'hit'].sum(),g.cpu.sum()/3600))

def grid(mode):
    x=pd.read_csv('grid-'+mode+'.csv').rename(columns={'support':'supported','p':'psi'})
    a=x.groupby(['n','slot','k'])
    print(mode,len(x),round(x.cpu.sum()/3600,5),'CPU h',x.status.value_counts().to_dict())
    assert not x.duplicated(['n','slot','k','i']).any()
    print('n slot k attempted shown ey0 ey1 ate ratio supported supported_hits cpu_h width_pass score_pass')
    print('per-cell counts',Counter(a.size()))
    for t,g in a:
        print(*t,show(g),g.small.sum(),g.score.sum())
    b=x[x.slot.isin(['gr1','gr2','qr'])].copy()
    print('paired screenings, reused seeds within n, no pooled MCSE')
    for name,mask in [('fixed',b.k<=4),('ratio',b.small==1),('interval between', (b.small==1)&(b.k>4))]:
        for side,d in b.groupby(mask):
            print(name,side,show(d))
    if mode=='known':
        plain=x[x.slot=='plain'].set_index(['n','i'])
        for n in [500,1000,4000]:
            print('n',n)
            for s in ['qr','gr1','gr2']:
                d=b[(b.n==n)&(b.slot==s)]
                result=[]
                for k,g in d.groupby('k'):
                    p=plain.loc[g.set_index(['n','i']).index]
                    v=g[g.hit>=0]
                    result.append((k,len(v),round(v.hit.mean(),3),round(p[p.hit>=0].hit.mean() if k>4 else v.hit.mean(),3),
                                   int(v.supported.sum()),int(p.supported.sum() if k>4 else v.supported.sum())))
                print(s,'k,shown,before,after,supported_before,after',result)
    return x

def main():
    print('coverage is among shown intervals, -1 means absent')
    for mode in ('known','estimated'):
        x=grid(mode)
        assert len(x)==(6000 if mode=='known' else 5700)
        print('missing by target',[(k,int((x[k]<0).sum())) for k in ['h0','h1','hit']])
    print('additional disjoint ordinary controls')
    a=pd.read_csv('ordinary.csv')
    assert not a.duplicated(['i','n']).any() and len(a)==6000
    for n,g in a.groupby('n'):
        print(n,show(g),'width',g.width.mean(),'hits',int((g.hit==1).sum()))
if __name__=='__main__':
    with Path('grid.txt').open('w',newline='\n') as h,redirect_stdout(h): main()
