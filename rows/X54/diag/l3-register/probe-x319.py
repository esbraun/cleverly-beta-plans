"""Paired probe of the committed audit draws at the floor and the next count of every key.

Run from a cleverly-tmle checkout: python probe-x319.py OUT DRAWS [FIRST] [FITS.csv]. The committed rows are the
old side; this refits them with the checkout's code.
"""
import os,sys,tempfile,warnings
for v in ("OMP","OPENBLAS","MKL"): os.environ[v+"_NUM_THREADS"]="1"
sys.path.insert(0,'.'); warnings.simplefilter('ignore')
import pandas as pd
from concurrent.futures import ProcessPoolExecutor,as_completed
from pathlib import Path
from cleverly import _longitudinal_floors as LF
from tests.studies import few_cluster_longitudinal_designs as designs, few_cluster_longitudinal_looks as looks, few_cluster_longitudinal_msm as m
D=Path('tests/canonical/few_cluster_longitudinal_msm'); DRAWS=int(sys.argv[2]); FIRST=int(sys.argv[3]) if len(sys.argv)>3 else 0
gates=None
def one(a):
    global gates
    key,fits,first,n=a
    if gates is None: gates=looks.gates_of(pd.read_csv(D/'pilot-gates.csv.gz'),m.S_L3)
    with tempfile.TemporaryDirectory() as t:
        try: r=designs.key_rows(key,stream=looks.stream_of(key),first=first,replicates=first+n,fits=tuple(fits),requested=first+n,spec=m.S_L3,exclude=looks.excluded(key,m.S_L3,gates),checkpoint=Path(t)/'c')
        except ValueError as e: return key,repr((key,fits,first,str(e)))
    r.attrs={}
    return key,r
if __name__=='__main__':
    p=pd.read_csv(D/'properties.csv',usecols=['cell','passed'])
    x=p['cell'].str.extract(r'^(?P<fit>[^-]+)-(?P<design>[^-]+)-(?P<c>.*)__(?P<sizes>[^_]+(?:_step)?)__j(?P<j>\d+)__(?P<arm>.*)$'); p=p.join(x); p['j']=p.j.astype(int)
    p['key']=p.fit.str.replace('_estimated','').str.replace('_known','')+'-'+p.design
    # The highest red decides a key; every count above it, up to 39, is a passing one.
    p=p[p.arm=='t_reference']; red=p[~p.passed.astype(bool)].groupby('key').j.max()
    p['top']=p.key.map(red).fillna(0)
    up=p[p.j>p.top]; near=up[['key','j']].drop_duplicates().sort_values(['key','j']).groupby('key').head(2)
    s=up.merge(near,on=['key','j'])
    jobs={}
    for (d,z,j,f),_ in s.groupby(['design','sizes','j','fit']): jobs.setdefault((d,z,int(j)),[]).append(f)
    if len(sys.argv)>4:  # only the fits listed in this file
        x=pd.read_csv(sys.argv[4]); jobs={}
        for r in x.itertuples(): jobs.setdefault((r.design,r.sizes,int(r.j)),[]).append(r.fit)
    print(len(jobs),'configurations',sum(map(len,jobs.values())),'fits a draw',flush=True)
    out=[]
    T=[(k,f,i,min(5,FIRST+DRAWS-i)) for i in range(FIRST,FIRST+DRAWS,5) for k,f in sorted(jobs.items())]
    with ProcessPoolExecutor(4) as ex:
        for i,q in enumerate(as_completed([ex.submit(one,t) for t in T])):
            r=q.result()[1]; print('NONE',r,flush=True) if isinstance(r,str) else out.append(r)
            if i%50==0: print(i,'of',len(T),flush=True)
            if i%200==199: pd.concat(out).to_parquet(sys.argv[1])
    pd.concat(out).to_parquet(sys.argv[1])
