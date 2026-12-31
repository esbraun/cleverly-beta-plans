from schema import *
import csv, collections, re, itertools, pyarrow as pa, pyarrow.compute as pc
pa.set_cpu_count(1)
pa.set_io_thread_count(1)
def sha(f):
    with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
m,n=[json.loads((z/'manifest.json').read_bytes()) for z in (b,d)]
c=n['composite']; old=c['baseline']
assert old['manifest']==m and old['manifest_sha256']==sha(b/'manifest.json')
for z,u in [(b,m),(d,n)]:
    print(sha(z/'manifest.json'),u['configuration']['property_run_commit'],u['generated_with']['subject']['cleverly_commit'])
    for f,h in u['sha256'].items():assert sha(z/f)==h,f
for f,h in dict(re.findall(r'sha256 (\S+): (\w+)',(d/'run.log').read_text())).items():assert sha(d/f)==h,f
print('config changes',[k for k,v in n['configuration'].items() if v!=m['configuration'].get(k)])
print('module mismatches',[k for k,v in n['study_module_sha256'].items() if sha(Path('tmle')/k)!=v])
print('history',str(old['history'])[:300],c['replacement'].keys())
o='projection_log_ratio'
keys={f'{l}__{o}__j{j}' for l in 'equal10 equal10_arms equal10_crd equal10_share unequal_arms unequal_informative unequal_share'.split() for j in [6,7,8,9,10,15,20,30,39]}
assert set(c['selection'])==keys
assert len(set(tuple(v) for v in c['selection'].values()))==63
for v in c['selection'].values():assert v[v.index('--revision')+1]==n['configuration']['replacement_commit'] and v[v.index('--replicates')+1]=='8000'
for f in d.iterdir():
    if not (b/f.name).exists() or sha(f)==sha(b/f.name):continue
    print(f.name,end=' ')
    if f.suffix=='.csv':
        def split(z):
            out=collections.Counter(); selected=[]
            for line in (z/f.name).open('rb'):
                if o.encode() in line or (f.name=='point-floors.csv' and b'log_crr_projection' in line):selected.append(line)
                else:out[hashlib.sha256(line).digest()]+=1
            return out,selected
        x,a=split(b);y,r=split(d)
        print(x.total()-1,len(a),len(r),'outside differences',(x-y).total(),(y-x).total(),'same inside',(collections.Counter(a)&collections.Counter(r)).total())
        if f.name=='property-failures.csv':
            for line in r:
                if b'ValueError' in line: print(line[-400:])
    elif f.suffix=='.parquet':
        def blocks(z):
            q=pq.ParquetFile(z/f.name)
            for t in q.iter_batches(batch_size=32768,use_threads=False):
                mask=pc.match_substring(t.column(0),o)
                yield t.filter(pc.invert(mask)),pc.sum(mask).as_py()
        # compare every field, including nulls, in stored order after selection
        def inherited(z):
            k=0
            for t,count in blocks(z):
                k+=count
                if t.num_rows:yield t
            print('selected',k,end=' ')
        def windows(z):
            buf=[];size=0
            for t in inherited(z):
                buf.append(t);size+=len(t)
                if size>=32768:
                    a=pa.Table.from_batches(buf)
                    yield a.slice(0,32768)
                    buf=a.slice(32768).to_batches();size-=32768
            if size:yield pa.Table.from_batches(buf)
        count=0
        for u,v in itertools.zip_longest(windows(b),windows(d)):
            assert u.equals(v),[k for k in u.column_names if not u[k].equals(v[k])]
            count+=len(u)
        print('identical',count)
    else:print()
