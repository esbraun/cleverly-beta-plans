import json,glob,sys,numpy as np
from multiprocessing import Pool
from scipy.stats import norm,t as T
def load(f):
    import gzip
    op=gzip.open if f.endswith('.gz') else open
    out=[]
    for l in op(f,'rt'):
        r=json.loads(l)
        if 'rows' not in r: continue
        for x in r['rows']:
            out.append((r['cell'],r['seed'],x['h'],x['a0'],x['stratum'] or '',x['T'],x['psi'],x['se'],x['kish'],x['os'],x['os_se'],x['below_floor']))
    return out
if __name__=='__main__':
    fs=[f for s in range(1,5) for f in glob.glob(f'/tmp/acc/w{s}/**/*.jsonl*',recursive=True)]
    with Pool(3) as p: rows=[r for c in p.imap_unordered(load,fs,20) for r in c]
    a=np.array(rows,dtype=[('cell','U16'),('seed','i8'),('h','f8'),('a0','f8'),('st','U8'),('T','f8'),('psi','f8'),('se','f8'),('k','f8'),('os','f8'),('osse','f8'),('b','?')])
    np.save('/tmp/acc/all.npy',a); print(len(a),np.unique(a['cell'],return_counts=True))
