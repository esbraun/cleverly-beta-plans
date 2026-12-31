"""Run inside probes. Recount review and rev 1, then aggregate paired fold runs."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.stats import binomtest
from contextlib import redirect_stdout

def earlier():
    for stem in ['in','c10','kc','strong','pooled']:
        a=pd.read_csv('../independent-review/'+stem+'.csv',header=None)
        for name,b in a.groupby(0):
            print(stem,name,len(b),b[10].sum(),b[11].sum(),round(b[6].mean()/b[5].std(),3))
    for src in ('known','estimated'):
        a=pd.read_csv('grid-'+src+'.csv')
        b=a[a.slot.isin(['qr','gr1','gr2'])]
        print(src,b.groupby('k').hit.sum().to_dict())
        old=b[b.k>4]
        print('wide',len(old),old.hit.sum(),old.support.sum())
        mid=b[b.k.between(5,20)]
        print('5 to 20',len(mid),mid.hit.sum(),mid.support.sum())
        if src=='known':
            control=a[a.slot=='plain'].set_index(['i','n']).loc[old.set_index(['i','n']).index]
            print('after',control.hit.sum(),control.support.sum())
            g=b[(b.n==4000)&(b.slot=='gr2')&(b.k==50)]
            print('50 gr2 4000',g.hit.mean(),g.se.mean()/g.p.std())
    a=pd.read_csv('ordinary.csv')
    for n,b in a[a.hit>=0].groupby('n'):
        print('ordinary',n,b.hit.sum(),len(b),b.se.mean()/b.psi.std())

def fresh(final):
    a=pd.concat([pd.read_csv('fold'+i+'.csv') for i in '01'])
    keys=['n','folds','known','slot','seed']
    assert not a.duplicated(keys).any()
    ref=pd.read_csv('reference.csv')
    pd.testing.assert_frame_equal(a[a.seed==0].iloc[:,:12].reset_index(drop=True),ref.iloc[:,:12],check_dtype=False,check_exact=True)
    print('matched public reference',len(ref),'CPU h',round(a.cpu.sum()/3600,4))
    print('n folds declared slot draws intervals h0 h1 ate coverage mcse SE/SD supported supported_hits lower95 upper95')
    assert len(a.groupby(keys[:-1]))==24
    for k,g in a.groupby(keys[:-1]):
        if final: assert set(g.seed)==set(range(200)) and g.hit.notna().all()
        b=g[g.hit.notna()]
        p=b.hit.mean()
        l,h=binomtest(int(b.hit.sum()),len(b)).proportion_ci()
        print(*k,len(g),len(b),*[int(b[x].sum()) for x in ('h0','h1','hit')],f'{p:.4f}',
              f'{np.sqrt(max(.01,p*(1-p))/len(b)):.4f}',round(b.se.mean()/b.error.std(),4),
              int(b.supported.sum()),int((b.supported*b.hit).sum()),round(l,4),round(h,4))
    print('missing intervals',len(a[a.hit.isna()]),'supported',int(a.supported.sum()))
    if final:
        for slot,path in [('t40','tree_misses2.csv'),('q100','misses2.csv')]:
            b=a[(a.known==0)&(a.folds==10)&(a.slot==slot)&(a.n==(500 if slot=='t40' else 1000))]
            m=pd.read_csv(path)
            assert set(m.seed)==set(b[b.hit==0].seed)|{1,70}
            cols=['seed','error','se','width','h0','h1','hit','supported']
            pd.testing.assert_frame_equal(m[cols].sort_values('seed').reset_index(drop=True),
                b[b.seed.isin(m.seed)][cols].sort_values('seed').reset_index(drop=True),check_exact=True)
            print(slot,'reproduced misses',len(m[m.hit==0]),'of',len(b[b.hit==0]))

if __name__=='__main__':
    if 'final' in sys.argv:
        with Path('counts2.txt').open('w',newline='\n') as h,redirect_stdout(h):
            earlier()
            fresh(True)
    else:
        earlier()
        fresh(False)
