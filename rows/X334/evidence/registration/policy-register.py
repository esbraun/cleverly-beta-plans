"""Verify the collection, then publish from base, run from tmle."""
import json,hashlib,subprocess,os
from pathlib import Path
import cleverly
import pandas as pd
import numpy as np
from tests.studies import x334_driver as driver,x334_gates as g
from tests.studies.evidence import manifest as mf
from tests.unit.test_x334_registration import compare
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
os.environ['GIT_NO_LAZY_FETCH']='1'
r=driver.RECORDS[g.POLICY]
dst=r.artifacts
src=Path('../base/tests/canonical')/dst.name
m=json.loads((src/'manifest.json').read_text())
log=[]
def note(*args):
    line=' '.join(map(str,args))
    print(line,flush=True)
    log.append(line)
def save():
    Path(__file__).with_suffix('.txt').write_text('\n'.join(log)+'\n',newline='\n')
cfg=m['configuration']
specs=list(driver.cells(r.slug))
assert cfg['fit_sets']==list(map(vars,specs))
assert (cfg['seed'],cfg['resampling_seed'])==(r.seed,r.resampling_seed)
note(len(specs),sum(s.count for s in specs),r.seed,r.resampling_seed)
mod=m['study_module_sha256']
assert set(mod)<=set(r.modules)
commit=m['generated_with']['subject']['cleverly_commit']
for key in sorted(set(r.modules)-mod.keys()):
    def blob(rev):
        return subprocess.check_output(['git','cat-file','blob',rev+':'+key])
    b=blob(commit)
    assert b==blob('HEAD')==Path(key).read_bytes()
    mod[key]=hashlib.sha256(b).hexdigest()
    note('verified unchanged',key,mod[key])
def read(path):
    if path.suffix=='.parquet':return mf.read_rows(path)
    return pd.read_csv(path,float_precision='round_trip')
raw={}
for key,sha in m['sha256'].items():
    path=src/key
    if not path.exists() and key.startswith('old-'):
        note('unavailable',key)
        continue
    assert hashlib.sha256(path.read_bytes()).hexdigest()==sha,key
    raw[key]=read(path)
assert raw['losses.csv'].empty
new=g.publication(r,raw)
x=raw['details.parquet']
expected=raw['gates.csv']
extra=pd.DataFrame([row for s in specs for k,b in x[x.group==s.key].groupby('cell') for row in g.extra(k,b,s.count)])
def verify(t):
    a=g.replay(r,specs,driver.scenarios,*[t[k+'.parquet'] for k in ['replicates','property-replicates','details']])
    compare(a.copy(),expected.copy())
    slim=a.set_index('cell').loc[extra.cell].reset_index()
    pd.testing.assert_frame_equal(extra,slim[extra.columns],check_exact=True,check_dtype=False)
    for k in extra.select_dtypes(include='number'):
        assert extra[k].to_numpy(float).tobytes()==slim[k].to_numpy(float).tobytes(),k
    note('replay',len(a),'readings',a.passed.count(),'gates',a.passed.sum(),'passed',len(extra),'exact supplementary rows')
    for col in expected.select_dtypes(include='number'):
        z=(a[col]-expected[col]).abs()
        if z.max()>0:note('local vs collection',col,z.gt(0).sum(),'differences max',z.max())
    return a
save()
before=verify(new)
save()
for key,frame in new.items():
    p=dst/key
    if frame is not raw.get(key):
        (mf.write_rows if key.endswith('.parquet') else mf.write_csv)(frame,p)
    else:
        assert p.read_bytes()==(src/key).read_bytes()
    note(key,(src/key).stat().st_size,p.stat().st_size)
    if key in raw and key.endswith('.parquet'):
        note('dropped columns',sorted(set(raw[key])-set(frame)))
for k in ('losses.csv','old-performance-tests.csv','old-properties.csv','run.log'):
    assert k not in new
    note('removed',k,(src/k).stat().st_size)
    if (dst/k).exists():
        assert (src/k).read_bytes()==(dst/k).read_bytes()
        (dst/k).unlink()
m['sha256']=mf.hashes([dst/k for k in new])
mf.write_lines(dst/'manifest.json',json.dumps(m,indent=2)+'\n')
save()
final={k:read(dst/k) for k in new}
for k,f in final.items():
    left=new[k]
    pd.testing.assert_frame_equal(left,f,check_exact=True,check_dtype=False)
    for col in f.select_dtypes(include='number'):
        assert left[col].to_numpy(float).tobytes()==f[col].to_numpy(float).tobytes(),(k,col)
after=verify(final)
pd.testing.assert_frame_equal(before,after,check_exact=True)
for k in before.select_dtypes(include='number'):
    assert before[k].to_numpy(float).tobytes()==after[k].to_numpy(float).tobytes()
note('All projected values, replayed verdicts and numbers identical. Gates CSV unchanged.')
save()
