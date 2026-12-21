import numpy as np, pandas as pd, sys
D="/home/user/cleverly-tmle/tests/canonical/few_cluster_point_estimands/"
cols=['cell','role','replicates','all_draw_coverage','bias','bias_se','bias_margin','shown_se_ratio','se_ratio_ci_upper','paired_se_ratio','paired_se_ratio_ci_upper','passed']
d=pd.read_csv(D+'properties.csv',usecols=cols); d=d[d.role!='diagnostic'].copy()
p=d.cell.str.split('__',expand=True); d['fam']=p[0].str.split('-').str[0]; d['opt']=p[0].str.split('-').str[1]
d['est']=p[0].str.split('-',n=2).str[2]; d['law']=p[1]; d['J']=p[2].str[1:].astype(int)
d['base']=d.fam.str.replace('_known','').str.replace('_estimated','')
R=8000; zf=2.576
def comps(r):
    out=[]
    if r.role=='t_reference' or r.role=='positive':
        c=min(max(r.all_draw_coverage,1e-4),1-1e-4); out.append((c-0.90)/np.sqrt(c*(1-c)/R))
        if r.bias_se>0: out.append((r.bias_margin-abs(r.bias))/r.bias_se)
        s=(r.se_ratio_ci_upper-r.shown_se_ratio)/zf
        if s>0: out.append((1.20-r.shown_se_ratio)/s)
    else:
        s=(r.paired_se_ratio_ci_upper-r.paired_se_ratio)/zf
        if s>0 and r.paired_se_ratio<=0.72: out.append((0.80-r.paired_se_ratio)/s)
    return out
Z=[comps(r) for r in d.itertuples()]
d['Z']=Z
cost=pd.read_csv(D+'property-timing.csv')
cost['optkey']=cost.law+'|'+cost.option+'|'+cost.clusters.astype(str)
d['dk']=d.law+'|'+d.opt+'|'+d.J.astype(str)
d['fc']=d.fam+'|'+d.dk
nfc=d.groupby('dk').fc.nunique()
cmap=cost.set_index('optkey').cpu_seconds
d['fccost']=d.dk.map(cmap)/d.dk.map(nfc)

def run(cp,cf,seed,prune,minfail,lk):
    global looks
    looks=np.array(lk)/R; L=len(looks)
    rng=np.random.default_rng(seed)
    # per cell: decision look index and result
    dec=[];res=[]
    for zs in d.Z:
        if not zs: dec.append(0);res.append(True);continue
        k=len(zs); zF=np.array(zs)[:,None]
        inc=rng.standard_normal((k,L))*np.sqrt(np.diff(np.r_[0,looks]))
        W=np.cumsum(inc,1); Zt=(zF*looks+W)/np.sqrt(looks)
        di=L-1; r=bool((Zt[:,L-1]>=zf).all())
        for i in range(L-1):
            if (Zt[:,i]>=cp).all(): di=i;r=True;break
            if looks[i]*R>=minfail and (Zt[:,i]<=-cf).any(): di=i;r=False;break
        dec.append(di);res.append(r)
    d['dec']=dec;d['res']=res
    # key-level: per (base,opt,est) highest decided fail count and the look it was decided
    fcstop={}
    for fc,g in d.groupby('fc'): fcstop[fc]=g.dec.max()
    if prune:
        # iterate looks: a fc is moot at look i if for every key it feeds, some cell of that key at higher J failed decided by look i
        keyfail={}
        for (b,o,e),g in d.groupby(['base','opt','est']):
            f=g[~g.res]
            keyfail[(b,o,e)]=[(f.J[f.dec<=i].max() if (f.dec<=i).any() else -1) for i in range(L)]
        for fc,g in d.groupby('fc'):
            J=g.J.iloc[0]; keys=set(zip(g.base,g.opt,g.est))
            for i in range(L):
                if all(keyfail[k][i]>J for k in keys):
                    fcstop[fc]=min(fcstop[fc],i);break
    s=pd.Series(fcstop); c=d.groupby('fc').fccost.first()
    frac=(c*looks[s.reindex(c.index).values]).sum()/c.sum()
    # floors: key floor = 1+max fail J (by final result)
    return frac


L5=[1000,2000,3000,5000,8000]
for cp,mf in ((3.89,3000),(3.29,3000),(3.29,1000)):
    print("looks",L5,"interim pass z",cp,"fails from",mf,f"CPU fraction {run(cp,3.29,0,False,mf,L5):.3f}",flush=True)
