"""python boundary.py after grid_read.py. Print paired ATE counts and width-rule splits."""
import pandas as pd
for mode in ('known','estimated'):
    x=pd.read_csv('grid-'+mode+'.csv')
    b=x[x.slot.isin(['qr','gr1','gr2'])].copy()
    assert len(b)==5400 and (b.hit>=0).all()
    print(mode)
    print(b.pivot_table(index=['n','slot'],columns='k',values='hit',aggfunc='sum'))
    print(x[x.slot.isin(['plain','cubic'])].groupby(['n','slot']).agg({'hit':'sum','support':'sum'}))
    for name,g in b.groupby('slot'):
        for rule,test in [('fixed',g.k<=4),('ratio',g.small==1),('extra',(g.small==1)&(g.k>4))]:
            print(name,rule,[(j,len(v),int(v.hit.sum()),int(v.support.sum()),int((v.hit*v.support).sum())) for j,v in g.groupby(test)])
    z=b[b.k>4]
    print('flexible',len(z),z.support.sum(),(z.support*z.hit).sum(),z.hit.sum())
    if mode=='known':
        p=x[x.slot=='plain'].set_index(['n','i'])
        a=p.loc[z.set_index(['n','i']).index]
        print('after',a.support.sum(),(a.support*a.hit).sum(),a.hit.sum(),
              'lost',sum((z.support.values==1)&(a.support.values==0)),
              'gained',sum((z.support.values==0)&(a.support.values==1)))
        print('SE 4 vs ordinary',b[b.k==4].groupby('n').se.mean(),p.groupby('n').se.mean())
        print('change at ratio',sum(b[b.small==1].hit)+sum(p.loc[b[b.small==0].set_index(['n','i']).index].hit))
