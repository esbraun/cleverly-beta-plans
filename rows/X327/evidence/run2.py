import os; os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
import sys,json,warnings,time,zlib,numpy as np, multiprocessing as mp
import proto2,laws
from cleverly.exceptions import CleverlyError
cells=json.load(open(sys.argv[1])); R=int(sys.argv[2])
def one(a):
    name,kw,r=a; warnings.simplefilter('ignore'); rng=np.random.default_rng([3272,zlib.crc32(name.encode()),r])
    f,tr=laws.draw(rng,**kw)
    try: res=laws.fit(f,kw['kind'],r)
    except CleverlyError as e: return name,None,str(e)[:60]
    nm=list(laws.NAMES.values()); out=proto2.readings(res,nm); sh=proto2.shares(res,nm)
    rr=proto2.rowroot(proto2.CAP['stage'],proto2.CAP['sol']); cc=proto2.corrected(proto2.CAP['stage'],proto2.CAP['sol'])[0]
    return name,{k:{**out[v],'sh':sh[v]} for k,v in laws.NAMES.items()},dict(tr=tr,gap=float(np.max(np.abs((rr**2).sum(0)/(cc**2).sum(0)-1))))
if __name__=='__main__':
    jobs=[(n,kw,r) for n,kw in cells.items() for r in range(R)]; t=time.time(); got={}
    with mp.Pool(4) as p:
        for name,o,x in p.imap_unordered(one,jobs,chunksize=25): got.setdefault(name,[]).append((o,x))
    print('sec',round(time.time()-t))
    for name in cells:
        ok=[(o,x) for o,x in got[name] if o]; print(f"\n{name} kept {len(ok)} refused {len(got[name])-len(ok)} root gap {max(x['gap'] for _,x in ok):.1e}")
        for k in ('first','second','modifier','contrast'):
            tr=ok[0][1]['tr'][k]; A=[o[k] for o,_ in ok]; sh=np.array([a['sh'] for a in A]); psi=np.array([a['psi'] for a in A]); sd=psi.std(ddof=1); keep=sh<=.01
            cov=lambda rd,s: np.mean([(a[rd][1]<=tr<=a[rd][2]) for a,b in zip(A,s) if b]) if s.any() else np.nan
            rat=lambda rd: np.sqrt(np.mean([a[rd][0]**2 for a,b in zip(A,keep) if b]))/psi[keep].std(ddof=1) if keep.sum()>1 else np.nan
            print(f"  {k:9} withheld {1-keep.mean():.3f} (share 0<s<=.01: {np.mean((sh>0)&keep):.3f}) d {np.median([a['d'] for a in A]):6.1f} | today all {cov('today',keep|True):.3f} on withheld {cov('today',~keep):.3f} | kept: today {cov('today',keep):.3f} new {cov('new',keep):.3f} SEr {rat('today'):.3f}->{rat('new'):.3f} | oracle sd all {np.mean(abs(psi-tr)<1.96*sd):.3f}")
