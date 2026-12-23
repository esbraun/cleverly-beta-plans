import json,glob,sys,numpy as np
from scipy.stats import t,norm
for law in ['equal','unequal','mirror','skew','conc3','dense','dense_u','five','mid','wt','small','four','three']:
    R=[];lost={}
    for f in sorted(glob.glob(f'/tmp/x318p/{law}-*.jsonl')):
        for ln in open(f):
            r=json.loads(ln)
            if 'lost' in r:
                for k,v in r['lost'].items(): lost[k]=lost.get(k,0)+v
            else: R.append(r)
    if not R: continue
    print(f'\n{law}: {len(R)} fits, lost {lost}')
    print(f"{'estimate':9} {'normal':>7} {'moment':>7} {'max(m,5)':>8} {'kish-1':>7} {'kish-1,40':>9} {'BM':>7} | med df: mom kish BM | widen(kish40) RMSse/SD  share K<3")
    for s in ['first','second','modifier','contrast','level_n','level_a']:
        a=np.array([[np.nan if x is None else x for x in r[s]] for r in R],float); e,se,df0,m,bm,_,k=a.T
        T=abs(e/se); q=lambda d:np.where(np.isfinite(d),t.ppf(.975,np.where(np.isfinite(d),d,9)),norm.ppf(.975))
        k40=np.where(k+1+.5>=40.5-0.5,np.inf,k); q0=q(df0)
        c=lambda x:np.nanmean(T<=np.maximum(q0,x))
        ok=k+1>=2.999
        cb=c(q(bm)) if np.isfinite(bm).all() else np.nan
        print(f'{s:9} {np.mean(T<=q0):7.4f} {c(q(m)):7.4f} {c(q(np.maximum(m,5))):8.4f} {c(q(k)):7.4f} {c(q(k40)):9.4f} {cb:7.4f} | {np.median(m):6.1f} {np.median(k):6.2f} {np.median(bm):6.2f} | {np.median(np.maximum(q0,q(k40))/q0):.4f} {np.sqrt(np.mean(se**2))/np.std(e):.3f} {1-ok.mean():.3f}'+('' if ok.all() or not ok.any() else f'  cov|K>=3 {np.mean((T<=np.maximum(q0,q(k40)))[ok]):.4f}'))
