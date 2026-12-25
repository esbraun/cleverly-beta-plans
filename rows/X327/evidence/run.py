import os; os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
import zlib,sys,json,warnings,time,numpy as np, multiprocessing as mp
import proto,laws
from cleverly.exceptions import CleverlyError
cells=json.load(open(sys.argv[1])); R=int(sys.argv[2])
def one(a):
    name,kw,r=a; warnings.simplefilter('ignore'); rng=np.random.default_rng([327,zlib.crc32(name.encode()),r])
    f,tr=laws.draw(rng,**kw)
    try: res=laws.fit(f,kw['kind'],r)
    except CleverlyError as e: return name,None,str(e)[:60]
    out=proto.readings(res,list(laws.NAMES.values()))
    rare=(f.A1==1)&(f.A2==kw['rare']); sil=bool(f.Y[rare].nunique()==1)
    return name,{k:out[v] for k,v in laws.NAMES.items()},dict(sil=sil,tr=tr)
if __name__=='__main__':
    jobs=[(n,kw,r) for n,kw in cells.items() for r in range(R)]; t=time.time(); got={}
    with mp.Pool(4) as p:
        for name,o,x in p.imap_unordered(one,jobs,chunksize=25): got.setdefault(name,[]).append((o,x))
    print('sec',round(time.time()-t))
    for name in cells:
        ok=[(o,x) for o,x in got[name] if o]; bad=len(got[name])-len(ok)
        print(f"\n{name} kept {len(ok)} refused {bad} silent {np.mean([x['sil'] for _,x in ok]):.3f}", next((x for o,x in got[name] if not o),''))
        for k in ('first','second','modifier','contrast'):
            for lab,sel in (('all',lambda x:True),('notsilent',lambda x:not x['sil'])):
                z=[(o[k],x['tr'][k]) for o,x in ok if sel(x)]
                if lab!='all' and (not cells[name]['kind']=='bin' or k!='modifier'): continue
                psi=np.array([a['psi'] for a,_ in z]); sd=psi.std(ddof=1); c=psi.mean()
                line=f"  {k:9}{lab:10} bias/sd {(c-z[0][1])/sd:+.2f} d {np.median([a['d'] for a,_ in z]):6.1f} m {np.median([a['m'] for a,_ in z]):6.1f}"
                for rd in ('today','dfonly','new','newplain'):
                    q=np.array([a[rd] for a,_ in z]); line+=f" | {rd} {np.mean((q[:,1]<=z[0][1])&(z[0][1]<=q[:,2])):.3f} {np.sqrt((q[:,0]**2).mean())/sd:.3f}"
                print(line)
