# every committed table on main: hit columns that are null/non-finite/non-binary; hits with no interval; hits disagreeing with limits
import pyarrow.parquet as pq, numpy as np, pandas as pd, pathlib, re, collections
pat=re.compile(r'cover|reject|(^|_)hit',re.I)
nfile=ncol=nrow=0
for p in sorted(pathlib.Path('tests').rglob('*.parquet')):
    f=pq.ParquetFile(p); names=f.schema_arrow.names
    c=[n for n in names if pat.search(n)]
    if not c: continue
    lim=[n for n in ('ci_lower','ci_upper','truth','withheld','shown','std_error','property','estimand') if n in names]
    nfile+=1; bad=collections.Counter(); miss=dis=with1=0; who=collections.Counter()
    for b in f.iter_batches(batch_size=1_000_000,columns=list(dict.fromkeys(c+lim))):
        d=b.to_pandas(); nrow+=len(d)
        for n in c:
            if d[n].dtype==object or str(d[n].dtype) in('str','string','category'):
                v=pd.to_numeric(d[n].map({True:1,False:0,'True':1,'False':0,'1':1,'0':0,1:1,0:0}),errors='coerce')
            else: v=pd.to_numeric(d[n],errors='coerce').astype(float)
            if v.isna().any(): bad[n,'null',str(d[n].dtype)]+=int(v.isna().sum())
            if np.isinf(v).any(): bad[n,'inf']+=int(np.isinf(v).sum())
            o=v.notna()&np.isfinite(v)&~v.isin([0,1])
            if o.any(): bad[n,'nonbinary']+=int(o.sum())
        if {'covered','ci_lower','ci_upper'}<=set(names) and 'covered' in c:
            h=pd.to_numeric(d.covered,errors='coerce').eq(1)|d.covered.isna()
            lo,hi=(pd.to_numeric(d[x],errors='coerce') for x in('ci_lower','ci_upper'))
            m=h&(lo.isna()|hi.isna()); miss+=int(m.sum())
            if 'truth' in names:
                t=pd.to_numeric(d.truth,errors='coerce'); ins=(lo<=t)&(t<=hi)
                dis+=int((ins!=pd.to_numeric(d.covered,errors='coerce').eq(1)).sum())
        if 'withheld' in names and 'covered' in c:
            with1+=int((pd.to_numeric(d.withheld,errors='coerce').eq(1)&(pd.to_numeric(d.covered,errors='coerce')!=0)).sum())
    ncol+=len(c)
    if bad or miss or dis or with1: print(p,dict(bad),'hit_no_limits',miss,'disagree',dis,'withheld_not_zero',with1,flush=True)
print('files',nfile,'hit cols',ncol,'rows',nrow)
