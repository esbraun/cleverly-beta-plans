import numpy as np, time, pandas as pd
from cleverly.datasets import offers_truth, make_sequential_offers, OFFER_PLANS
t=offers_truth()
ex=lambda x:1/(1+np.exp(-x))
t0=time.time()
# 1. policy= draws
for k in OFFER_PLANS:
    ys=[]
    for s in range(20):
        p,_=make_sequential_offers(50_000, seed=10_000*hash(k)%999+s, policy=k)
        last=p[p.week==3]
        assert len(last)==50_000 and last.full_price.notna().all()
        ys.append(last.full_price.to_numpy())
    y=np.concatenate(ys); m=y.mean(); se=y.std()/np.sqrt(len(y))
    print(f"policy {k:14s} MC {m:.5f} se {se:.5f} truth {t['ey_regimen['+k+']']:.5f} z {(m-t['ey_regimen['+k+']'])/se:+.2f}")
print('t',time.time()-t0)
# 2. logged data: IPW with true g (logged cols) and true censoring probabilities; Hajek + HT, contrasts
acc={k:[] for k in OFFER_PLANS}; accw={k:[] for k in OFFER_PLANS}
for s in range(300):
    p,_=make_sequential_offers(50_000, seed=500_000+s)
    p=p.sort_values(['customer','week'])
    W=p.pivot(index='customer',columns='week')
    ten=W['tenure'][1].to_numpy()
    n=50_000
    L=np.full((n,3),-1); A=np.full((n,3),None,dtype=object); C=np.zeros((n,3)); P=np.zeros((n,3,3))
    idx=W.index.to_numpy()
    for w in (1,2,3):
        col=W['engaged'][w]; ok=col.notna().to_numpy()
        L[ok,w-1]=col[ok].astype(int)
        A[ok,w-1]=W['offer'][w][ok]
        C[ok,w-1]=W['consent'][w][ok]
        for j,lv in enumerate(['none','discount','shipping']):
            P[ok,w-1,j]=W['p_'+lv][w][ok]
    Y=W['full_price'][3].to_numpy()
    obs=~np.isnan(Y)
    for k,rule in OFFER_PLANS.items():
        wgt=np.ones(n); follow=np.ones(n,bool)
        for w in range(3):
            alive=follow & (L[:,w]>=0)
            follow=alive.copy()
            d=np.asarray(rule(np.where(alive,L[:,w],0)))
            f=alive & (A[:,w]==d)
            j=np.where(d=='none',0,np.where(d=='discount',1,2))
            gp=P[np.arange(n),w,j]
            cp=ex(2.6+0.8*np.where(alive,L[:,w],0)+0.3*ten)
            wgt=np.where(f, wgt/gp/cp, 0.0)
            follow=f & (C[:,w]==1)
            wgt=np.where(follow,wgt,0.0)
        y=np.where(obs,Y,0.0)
        acc[k].append(np.mean(wgt*y)); accw[k].append(np.mean(wgt))
print('t',time.time()-t0)
ht={k:np.array(v) for k,v in acc.items()}
for k in OFFER_PLANS:
    m=ht[k].mean(); se=ht[k].std()/np.sqrt(len(ht[k]))
    print(f"logged HT-IPW {k:14s} {m:.5f} se {se:.5f} truth {t['ey_regimen['+k+']']:.5f} z {(m-t['ey_regimen['+k+']'])/se:+.2f}  meanW {np.mean(accw[k]):.4f}")
for k in ['discount','shipping','win_back','win_back_ship']:
    d=ht[k]-ht['none']; m=d.mean(); se=d.std()/np.sqrt(len(d)); tt=t[f'ate_regimen[{k} vs none]']
    print(f"logged HT-IPW contrast {k:14s} {m:.5f} se {se:.5f} truth {tt:.5f} z {(m-tt)/se:+.2f}")
