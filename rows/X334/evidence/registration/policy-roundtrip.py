"""Check raw and stored policy inputs, including the projection guard."""
from pathlib import Path
import pandas as pd
import numpy as np
import cleverly
from tests.studies import x334_gates as g, x334_driver as driver
from tests.studies.evidence import manifest as mf
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
r=driver.RECORDS[g.POLICY]
d=r.artifacts
base=Path('../base/tests/canonical')/d.name
orig={k.name:mf.read_rows(k) for k in base.glob('*.parquet')}
raw=orig['details.parquet']
stored=mf.read_rows(d/'details.parquet')
def project():
    t=g.publication(r,orig)
    pd.testing.assert_frame_equal(t['details.parquet'],stored,check_exact=True,check_dtype=False)
project()
i=raw.index[~raw.flag][0]
saved=raw.at[i,'reported']
raw.at[i,'reported']=2*saved
try:project()
except ValueError as exc:assert 'Unflagged policy SE' in str(exc)
else:raise AssertionError
raw.at[i,'reported']=saved
project()
log=['Unflagged SE check pass, red, restored']
fits=mf.read_rows(d/'property-replicates.parquet')
for k,x in stored.groupby('cell'):
    b=raw[raw.cell==k].set_index('rep').loc[x.rep]
    a=fits[fits.cell==k].set_index('replicate').loc[x.rep]
    for v,w in [(b.truth,a.truth),(b.estimate,a.estimate),(b.se,a.std_error),(b.reported,np.where(x.flag,x.reported,a.std_error))]:
        assert np.asarray(v).tobytes()==np.asarray(w).tobytes()
    assert np.array_equal(b.truth.between(b.lo,b.hi),x.shown)
    assert np.array_equal(b.truth.between(b.lower,b.upper),x.base)
    assert np.array_equal(b.truth<b.lo,x.below)
    assert np.array_equal(b.truth>b.hi,~(x.below|x.shown|x.lost.astype(bool)))
    log.append(f'{k} {len(x)} identical')
    before=g.extra(k,raw[raw.cell==k],len(b))
    after=g.supplement(r,x,fits,len(b))
    pd.testing.assert_frame_equal(pd.DataFrame(before),pd.DataFrame(after),check_exact=True)
log.append('All detail inputs and supplementary readings reproduced')
print(*log,sep='\n')
Path(__file__).with_suffix('.txt').write_text('\n'.join(log)+'\n',newline='\n')
