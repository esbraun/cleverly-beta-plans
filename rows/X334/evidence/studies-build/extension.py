"""Run from tmle. Append-only local checkpoints, separate extension tables."""
import ctypes, json, time, sys
from pilot import out, cache, pd, np, recordable
from auxiliary import specs, fit
from correlated import correlated
from mtp_smoke import smoke
from tests.studies.x334_fits import cells, RECORDS
from threadpoolctl import threadpool_limits

threadpool_limits(1)
jobs = {k:(1000,9000) for k in ('thin_tilt','rare_tilt')}
jobs.update({s.key:(200,1800) for s in specs})
mtp = ['-'.join([r.phase,r.group]) for r in pd.read_csv(out/'mtp-smoke.csv').itertuples()
       if 'boundar' not in r.group]
streams = out/'extension-keys.parquet'

def seed(k,i):
    return int(np.random.SeedSequence([33419291,*k.encode(),i]).generate_state(1)[0])

def check():
    used=set()
    def add(x):
        assert x not in used
        used.add(x)
    for slug in RECORDS:
        for s in cells(slug):
            for i in range(s.count):
                add(s.seed(i))
    for k in sorted(set(pd.read_csv(out/'pilots.csv').cell)|{'boundaries_ltmle_p4'}|set(jobs)|set(mtp)):
        n=jobs[k][0] if k in jobs else 2 if k in mtp else 1000
        for i in range(n):
            add(seed(k,i))
        if k in jobs or k in mtp:
            d=pd.read_parquet(out/(k+'.parquet'),columns=['rep','seed']).drop_duplicates()
            assert dict(zip(d.rep,d.seed))=={i:seed(k,i) for i in range(n)}
    keys=[]
    for k,(start,n) in {**jobs,**dict.fromkeys(mtp,(2,20))}.items():
        i=start
        for j in range(start,start+n):
            while seed(k,i) in used:
                print('skip',k,i)
                i+=1
            add(seed(k,i))
            keys.append((k,j,i,seed(k,i)))
            i+=1
    pd.DataFrame(keys,columns=['cell','rep','key','seed']).to_parquet(streams,index=False)
    print('verified',len(keys),flush=True)

def peak():
    a=(ctypes.c_size_t*12)()
    if not ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1),ctypes.byref(a),ctypes.sizeof(a)):
        raise ctypes.WinError()
    return int(a[8//ctypes.sizeof(ctypes.c_size_t)])

def run(k,n):
    keys=pd.read_parquet(streams).query('cell == @k').iloc[:n]
    fn=smoke if k in mtp else correlated if jobs[k][0]==1000 else fit
    path=cache/('ext-'+k+'.jsonl')
    data=[]
    with path.open('ab+') as f:
        f.seek(0)
        while line:=f.readline():
            if not line.endswith(b'\n'):
                f.truncate(f.tell()-len(line))
                break
            data.append(json.loads(line))
        f.seek(0,2)
        for j,r in enumerate(keys.itertuples()):
            if j<len(data):
                assert data[j][0]['seed']==r.seed and data[j][0]['rep']==r.rep
                continue
            t=time.process_time()
            try:
                rows=fn(k,r.seed,r.rep)
            except Exception as exc:
                if not recordable(exc) or k in mtp:
                    raise
                rows=[dict(lost=1,error=type(exc).__name__)]
            sec=time.process_time()-t
            block=[dict(cell=k,rep=r.rep,seed=r.seed,seconds=sec,peak=peak(),**x) for x in rows]
            f.write((json.dumps(block,default=lambda x:x.item())+'\n').encode())
            f.flush()
            data.append(block)
    d=pd.DataFrame([x for b in data[:n] for x in b])
    print(k,n,d.groupby('rep').seconds.first().mean(),flush=True)
    return d

def save(d,name):
    file=out/('extension-'+name+'.parquet')
    d.to_parquet(file,index=False)
    assert file.stat().st_size<5000000

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='check':
        check()
    elif mode=='time':
        a=[]
        for k,(start,n) in jobs.items():
            sec=run(k,10).groupby('rep').seconds.first().mean()
            a.append(dict(cell=k,seconds=sec,hours=sec*n/3600))
            pd.DataFrame(a).to_csv(out/'extension-time.csv',index=False,lineterminator='\n')
        print(sum(r['hours'] for r in a))
    elif mode=='mtp':
        for k in mtp[int(sys.argv[2])::int(sys.argv[3])]:
            save(run(k,20),k)
    elif mode=='fit':
        for k in sys.argv[2:]:
            save(run(k,jobs[k][1]),k)
