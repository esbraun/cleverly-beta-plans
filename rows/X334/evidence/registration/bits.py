"""Compare the final publication with the collected files in base, without writing either."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import cleverly
from tests.studies import x334_driver as d,x334_gates as g
from tests.studies.evidence.manifest import read_rows
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
lines=[]
for slug in (g.CORRELATED,g.HAZARD):
 r=d.RECORDS[slug]
 a=Path('../base/tests/canonical')/r.artifacts.name
 b=r.artifacts
 for f in ['manifest.json']:
    m,n=[json.loads((z/f).read_text()) for z in (a,b)]
    assert {k:v for k,v in m.items() if k!='sha256'}=={k:v for k,v in n.items() if k!='sha256'}
 def read(path):
    if path.suffix=='.parquet':return read_rows(path)
    return pd.read_csv(path,float_precision='round_trip')
 raw={k:read(a/k) for k in m['sha256'] if (a/k).exists()}
 final={k:read(b/k) for k in n['sha256']}
 projected=g.publication(r,raw)
 lines.append(slug)
 for k,f in final.items():
    if k in raw and (a/k).read_bytes()==(b/k).read_bytes():
        lines.append(k+' unchanged bytes')
        continue
    if k.endswith('.parquet'):
        left=projected[k]
        for name in left.select_dtypes(include='boolean'):
            assert left[name].isna().equals(f[name].isna())
            f[name]=f[name].astype(left[name].dtype)
        pd.testing.assert_frame_equal(left,f,check_exact=True,check_dtype=False)
        for col in f.select_dtypes(include='number'):
            assert left[col].to_numpy(float).tobytes()==f[col].to_numpy(float).tobytes(),col
        lines.append(f'{k} {len(f)} x {len(f.columns)} exact')
        if k in raw:lines.append('absent columns '+str(sorted(set(raw[k])-set(f))))
    elif k in raw:
        x=raw[k]
        pd.testing.assert_frame_equal(x,f,check_exact=False,atol=1e-13,rtol=1e-13)
        for col in f.select_dtypes(include='number'):
            z=(x[col]-f[col]).abs()
            if z.max()>0:lines.append(f'{k} {col} {z.gt(0).sum()} differences max {z.max()}')
 for k in raw.keys()-final.keys():lines.append('removed '+k)
 x=raw['details.parquet']
 actual=g.replay(r,d.cells(slug),d.scenarios,*[final[k+'.parquet'] for k in ['replicates','property-replicates','details']])
 expected=raw['gates.csv']
 for field in ['passed','old_reported_passed']:
    if field in actual:assert actual[field].astype('boolean').equals(expected[field].astype('boolean'))
 extra=pd.DataFrame([row for spec in d.cells(slug) for cell,q in x[x.group==spec.key].groupby('cell') for row in g.extra(cell,q,spec.count,contrast_cell=slug==g.CORRELATED)])
 slim=actual.set_index('cell').loc[extra.cell].reset_index()
 pd.testing.assert_frame_equal(extra,slim[extra.columns],check_exact=True,check_dtype=False)
 for k in extra.select_dtypes(include='number'):
    assert extra[k].to_numpy(float).tobytes()==slim[k].to_numpy(float).tobytes(),k
 lines.append(f'{len(extra)} supplementary rows bit-identical before/after, {actual.passed.count()} verdicts exact')
 for col in expected.select_dtypes(include='number'):
    z=(actual[col]-expected[col]).abs()
    if z.max()>0:lines.append(f'local recomputation vs collected {col} {z.gt(0).sum()} differences max {z.max()}')
print(*lines,sep='\n')
Path(__file__).with_suffix('.txt').write_text('\n'.join(lines)+'\n',newline='\n')
