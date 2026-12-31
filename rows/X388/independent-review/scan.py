"""Full-data row screen of the 68 inventory directories: failed or non-finite cleverly rows and rank text."""
import sys,re,gzip,math; import numpy as np, pyarrow.parquet as pq, pyarrow.compute as pc
from pathlib import Path
from multiprocessing import Pool
pat=re.compile(rb'collinear across|reciprocal condition number|UnidentifiedProjection|too far apart in|did not identify the working|do not identify the terms',re.I)
def one(n):
    d=Path('tmle/tests/canonical')/n; rows=bad=failed=0; txt=[]
    for f in sorted(d.rglob('*')):
        if not f.is_file(): continue
        if f.suffix=='.parquet':
            p=pq.ParquetFile(f); c=p.schema_arrow.names
            for b in p.iter_batches(65536,columns=[k for k in ('implementation','estimate','failed_replicates') if k in c]):
                ok=np.ones(len(b),bool)
                if 'implementation' in b.schema.names: ok=np.array([str(x).startswith('cleverly') for x in b['implementation'].to_pylist()])
                rows+=ok.sum()
                if 'estimate' in b.schema.names:
                    e=np.array(b['estimate'].to_pylist(),dtype=object); e=np.array([np.nan if v is None else float(v) for v in e]); bad+=(~np.isfinite(e)&ok).sum()
                if 'failed_replicates' in b.schema.names: failed+=sum(bool(v) for v in b['failed_replicates'].to_pylist())
            strs=[k for k in c if str(p.schema_arrow.field(k).type) in('string','large_string') and re.search('error|message|reason|detail|status|warning',k)]
            if strs:
                for k in strs:
                    for v in pc.unique(p.read([k])[k]).to_pylist():
                        if v and pat.search(str(v).encode()): txt.append(f.name)
        elif f.suffix in('.csv','.log','.json','.txt','.gz'):
            o=gzip.open if f.suffix=='.gz' else open
            with o(f,'rb') as s:
                if any(pat.search(l) for l in s): txt.append(f.name)
    return n,int(rows),int(bad),int(failed),sorted(set(txt))
# studies_full.txt is the output of ../probes/studies.py on a full checkout
names=[l.split()[0] for l in open('studies_full.txt') if 'parquet' not in l and not l.startswith(('registry','CPU'))]
if __name__=='__main__':
    T=[0,0,0]
    with Pool(4) as P:
        for r in P.imap_unordered(one,names):
            T=[a+b for a,b in zip(T,r[1:4])]
            if r[2] or r[3] or r[4]: print(*r,flush=True)
    print('directories',len(names),'rows, nonfinite, with a failed replicate',T)
