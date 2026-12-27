import pandas as pd,glob,numpy as np
pd.set_option('display.width',220)
for f in sorted(glob.glob('/tmp/ev/fcw/*.parquet')):
    d=pd.read_parquet(f); print(f.split('/')[-1],d.i.nunique(),'draws'); out=[]
    d=d[d['fit'].str.contains('cross')|True]
    for (fi,n),g in d.groupby(['fit','est']):
        b=(g.R<.95)&(g['clip']<=.05); bb=g.R<.8
        out.append(dict(fit=fi[:22],est=n,n=len(g),cov=g['cov'].mean(),open=g.open.mean(),bias_se=(g.err.mean()/g.err.std()),R95=b.mean(),covwith=g[b]['cov'].mean(),openwith=g[b].open.mean(),covshown=g[g.R>=.95]['cov'].mean(),R80=bb.mean(),cov80with=g[bb]['cov'].mean(),cov80shown=g[~bb]['cov'].mean(),sdratio=g.se.mean()/g.err.std(),osd=g.oerr.std()/g.err.std()))
    print(pd.DataFrame(out).round(3).to_string(index=False))
