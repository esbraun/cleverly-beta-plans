import glob,pandas as pd
for f in sorted(glob.glob('ev_*.csv')):
    x=pd.read_csv(f); print(f,'draws',x.draws.iloc[0])
    for est,g in x.groupby('est'):
        s=g[g.shown]; fl=s[s.flag]
        print(' ',est,'shown',len(s),'newly withheld',len(fl),f'{len(fl)/len(s):.2f}','covers',f'{fl.hit.mean():.3f}','others cover',f'{s[~s.flag].hit.mean():.3f}','by visit',s.groupby('h').flag.mean().round(2).tolist(),'cov by visit',fl.groupby('h').hit.mean().round(2).tolist())
        if est=='rule':
            print('    R quantiles',fl.R.quantile([.1,.5,.9]).round(2).tolist(),'cover if R<=1.1',(fl.R<=1.1).sum(),round(fl[fl.R<=1.1].hit.mean(),3),'else',round(fl[fl.R>1.1].hit.mean(),3))
