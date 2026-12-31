"""Call the repository test directly on scratch copies. Cache invariant Parquet
calculations stream by stream to bound memory. No estimation or pytest collection."""
from msm_cumulative_bound import *
from types import SimpleNamespace
import cleverly
assert Path(cleverly.__file__).resolve().is_relative_to(Path('tmle/src').resolve())
from tests.unit import test_method_evidence as unit
from tests.studies.canonical_msm_cumulative_bound import STUDY
from tests.studies.evidence.claims import thresholds
import gc
T=unit.TestPublishedVerdicts()
prop=STUDY.properties()
runner=STUDY.runner()
design=runner.design
tables=[]
expected={}
for k,f in batches():
    if k=='Mix':
        # Split the small subset of columns that vary at full precision
        # from integer flags and repeated strings.
        for col in f.select_dtypes(include='integer'):
            f[col]=pd.to_numeric(f[col],downcast='integer')
    r=prop.fit_records(f)
    if streams[k]['gates']:
        tables.append(design.gate_table(r))
    if k=='O': print('ordinary',design.ordinary(r))
    del r
    expected.update(prop.cell_verdicts(f))
    del f
    gc.collect()
table=pd.concat(tables,ignore_index=True)
assert len(table)==58 and len(expected)==32 and all(expected.values())
pd.testing.assert_frame_equal(table,csv('gates'),check_dtype=False,atol=1e-8,rtol=1e-9)
page=(E/'msm-cumulative-bound.md').read_text(encoding='utf8')
for name,value in re.findall(r'\| `(margin:[^\x60]+)` \| ([\d.-]+) ',page):
    assert float(value)==thresholds(STUDY)[name],name
print('verified margins',page.count('| `margin:'))
# Reuse only outputs from the unchanged Parquet input, never the CSVs or comparisons.
class Copy:
    def __init__(self,folder): self.folder=folder
    def __getattr__(self,name): return getattr(STUDY,name)
    def artifact(self,name):
        if name.endswith('.csv'): return self.folder/name
        return STUDY.artifact(name)
    def properties(self):
        return SimpleNamespace(fit_records=lambda rows:rows,cell_verdicts=lambda rows:expected)
    def runner(self):
        return SimpleNamespace(GATES_ARTIFACT=runner.GATES_ARTIFACT,
                               design=SimpleNamespace(gate_table=lambda rows: table))
unit.read_rows=lambda path: path
assert not hasattr(runner,'GATE_READS')
for label,filename,col,value in [
 ('baseline',None,None,None),('count','gates','first','0'),
 ('limit','gates','required','16000'),('gate_verdict','gates','verdict','red'),
 ('row_verdict','properties','passed','False'),('duplicate','properties','cell','C2__bounded'),
 ('unknown','properties','cell','X__bounded'),('diagnostic','properties','cell','Unknown__open'),
 ('hits','gates','hits','0')]:
    folder=Path('scratch/test_method_evidence')/label
    folder.mkdir(exist_ok=True,parents=True)
    for name in ['gates','properties']:
        raw=(D/(name+'.csv')).read_text(encoding='utf8').splitlines()
        if filename==name:
            i=next(j for j,s in enumerate(raw) if ',diagnostic,' in s) if label=='diagnostic' else 1
            row=raw[i].split(',')
            row[raw[0].split(',').index(col)]=value
            raw[i]=','.join(row)
        (folder/(name+'.csv')).write_text('\n'.join(raw)+'\n',encoding='utf8',newline='\n')
    for method in (T.test_no_property_row_publishes_another_row_s_verdict,
                   T.test_the_summary_publishes_every_declared_cell_once):
        try: method(Copy(folder))
        except unit.pytest.skip.Exception as skip:
            assert str(skip)=='study declares no cross-fit overfitting cells'
            print(label,'no assertion, late skip')
        except AssertionError as ex:
            if label=='baseline': raise
            print(label,method.__name__[:13],'RED',str(ex)[:80])
        else: print(label,method.__name__[:13],'green')
