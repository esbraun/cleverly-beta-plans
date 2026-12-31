"""From tmle with base alongside. No drawing or stamping of run provenance."""
from pathlib import Path
import json,sys,hashlib
import pandas as pd
import cleverly
from tests.studies import x334_driver as driver,x334_gates as g
from tests.studies.evidence import manifest as mf
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
out=[]
for name in sys.argv[1:] or [g.CORRELATED,g.HAZARD]:
 r=driver.RECORDS[name]
 dest=r.artifacts
 if name==g.POLICY:
    import runpy
    runpy.run_path(str(Path(__file__).with_name('policy-register.py')))
    if len(sys.argv)==2: sys.exit(0)
    continue
 src=Path('../base/tests/canonical')/dest.name
 run=json.loads((src/'manifest.json').read_text())
 assert run['configuration']['seed']==r.seed
 assert run['configuration']['resampling_seed']==r.resampling_seed
 assert run['configuration']['fit_sets']==list(map(vars,driver.cells(name)))
 assert not (src/'losses.csv').exists() or pd.read_csv(src/'losses.csv').empty
 tables={}
 for key,sha in run['sha256'].items():
    path=src/key
    if not path.exists() and key.startswith('old-'):continue
    assert hashlib.sha256(path.read_bytes()).hexdigest()==sha,key
    tables[key]=mf.read_rows(path) if key.endswith('.parquet') else pd.read_csv(path,float_precision='round_trip')
 old=tables['gates.csv']
 new=g.publication(r,tables)
 def verify(t):
    actual=g.replay(r,driver.cells(name),driver.scenarios,*[t[k+'.parquet'] for k in ['replicates','property-replicates','details']])
    direct=[]
    for spec in driver.cells(name):
        x=tables['details.parquet']
        for cell,b in x[x.group==spec.key].groupby("cell"):
            direct.extend(g.extra(cell,b,spec.count,contrast_cell=name==g.CORRELATED))
    raw=pd.DataFrame(direct)
    slim=actual.set_index('cell').loc[raw.cell].reset_index()
    pd.testing.assert_frame_equal(raw,slim[raw.columns],check_exact=True,check_dtype=False)
    if 'old_reported_passed' in actual:
        actual['old_reported_passed']=actual.old_reported_passed.astype('boolean')
        old['old_reported_passed']=old.old_reported_passed.astype('boolean')
    for k in actual:
        if k in ('cell','label','gate','passed','old_reported_passed'):continue
        a,b=old[k].to_numpy(float),actual[k].to_numpy(float)
        if a.tobytes()!=b.tobytes():
            print(k,old.cell[(a!=b)&(old[k].notna()|actual[k].notna())].tolist()[:10],flush=True)
    actual["passed"]=actual.passed.astype("boolean")
    old["passed"]=old.passed.astype("boolean")
    pd.testing.assert_frame_equal(actual,old[actual.columns],check_dtype=False,check_exact=False,atol=1e-13,rtol=1e-13)
    assert old.passed.dropna().all()
    print(name,'replayed',len(old),old.passed.count(),flush=True)
 verify(new)
 for key,t in new.items():
    p=dest/key
    if key not in tables or t is not tables[key]:
        (mf.write_rows if key.endswith('.parquet') else mf.write_csv)(t,p)
    out.append(f'{name} {key} {(src/key).stat().st_size if (src/key).exists() else 0} {p.stat().st_size}')
 for key in tables.keys()-new.keys():
    out.append(f'{name} {key} {(src/key).stat().st_size} 0')
    if (dest/key).exists():(dest/key).unlink()
 run['sha256']=mf.hashes([dest/k for k in new])
 mf.write_lines(dest/'manifest.json',json.dumps(run,indent=2)+'\n')
 verify({k:mf.read_rows(dest/k) for k in new if k.endswith('.parquet')})
 print(out,flush=True)
 Path(__file__).with_suffix('.txt').write_text('\n'.join(out)+'\n',newline='\n')
