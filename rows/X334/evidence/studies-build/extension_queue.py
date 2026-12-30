"""Windows queue. Start identical workers after timing. Resume with the same command."""
import msvcrt
from datetime import datetime
from extension import seed,jobs,out,cache,pd,streams,time,json,recordable,peak,fit,correlated,save
from contextlib import contextmanager

folder=cache/'ext-queue'
folder.mkdir(exist_ok=True)
keys=pd.read_parquet(streams)
clock=pd.read_csv(out/'extension-time.csv').set_index('cell')
assert set(clock.index)==set(jobs)
old=pd.concat([pd.read_csv(next(out.glob('chance-'+s+'*.csv'))) for s in ['hazard','correlated']])
def priority(k):
    return (not k.endswith('n_2000'),old[old.gate.str.startswith(('contrast_interval-' if k.endswith('tilt') else '')+k+'/')].probability.min(),k)
order=sorted(jobs,key=priority)
limit=43200 if clock.hours.sum()>12 else float('inf')

@contextmanager
def lock(path):
    with path.open('a+b') as f:
        f.seek(0)
        try:
            msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:
            yield False
            return
        try:
            yield True
        finally:
            f.seek(0)
            msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)

def blocks(path):
    if path.exists():
        with path.open('rb') as f:
            for line in f:
                if line.endswith(b'\n'):
                    yield json.loads(line)

def chunks():
    for k in order:
        for j in range(10,jobs[k][1],100 if k.endswith('tilt') else 20):
            yield k,j,min(jobs[k][1]-j,100 if k.endswith('tilt') else 20)

def pilot(k):
    return list(blocks(cache/('ext-'+k+'.jsonl')))

def worker():
    # Replay only the retained prefix. No additional jobs after the budget stop.
    frames={k:keys[keys.cell==k] for k in order}
    spent=sum(sum(b[0]['seconds'] for b in pilot(k)) for k in order)
    for k,j,n in chunks():
        if k.endswith('both_wrong'):
            n=min(n,1267-j)
            if n<=0:
                return
        path=folder/f'{k}.{j}.jsonl'
        done=path.with_suffix('.done')
        if not done.exists():
            with lock(path.with_suffix('.lock')) as held:
                if held and not done.exists():
                    data=list(blocks(path))
                    with path.open('ab+') as f:
                        f.seek(0)
                        while line:=f.readline():
                            if not line.endswith(b'\n'):
                                f.truncate(f.tell()-len(line))
                                break
                        f.seek(0,2)
                        for r in frames[k].iloc[j+len(data):j+n].itertuples():
                            if datetime.now()>=datetime(2026,12,30,16,55) or (cache/'pause-extension').exists():
                                return
                            if limit<1e8 and k.endswith('both_wrong'):
                                total=sum(float(p.read_text()) for p in folder.glob('*.done'))
                                if total+clock.seconds.sum()*10+max(30,clock.loc[k,'seconds']*65)>=limit:
                                    return
                            t=time.process_time()
                            try:
                                rows=(correlated if k.endswith('tilt') else fit)(k,r.seed,r.rep)
                            except Exception as exc:
                                if not recordable(exc):
                                    raise
                                rows=[dict(lost=1,error=type(exc).__name__)]
                            sec=time.process_time()-t
                            b=[dict(cell=k,rep=r.rep,seed=r.seed,seconds=sec,peak=peak(),**x) for x in rows]
                            f.write((json.dumps(b,default=lambda x:x.item())+'\n').encode())
                            f.flush()
                            data.append(b)
                    tmp=done.with_suffix('.tmp')
                    tmp.write_text(str(sum(b[0]['seconds'] for b in data)))
                    tmp.replace(done)
                    if j==10 or j+n==jobs[k][1]:
                        print(k,j+n,datetime.now(),flush=True)
        spent+=float(done.read_text()) if done.exists() else n*clock.loc[k,'seconds']

def collect():
    for k in order:
        a=pilot(k)
        for label,j,n in chunks():
            if k==label:
                a.extend(blocks(folder/f'{k}.{j}.jsonl'))
        if k.endswith('both_wrong'):
            # Freeze the actual cut by key, independent of outcomes.
            extra=a[1267:]
            if extra:
                assert all(seed(k,b[0]['rep'])==b[0]['seed'] for b in extra)
                save(pd.DataFrame([x for b in extra for x in b]),'overrun')
            a=a[:1267]
        expected=keys[keys.cell==k].iloc[:len(a)]
        assert [(b[0]['rep'],b[0]['seed']) for b in a]==list(zip(expected.rep,expected.seed))
        save(pd.DataFrame([x for b in a for x in b]),k)
        print(k,len(a),sum(b[0]['seconds'] for b in a)/3600)

if __name__=='__main__':
    import sys
    if sys.argv[1]=='worker':
        worker()
    else:
        collect()
