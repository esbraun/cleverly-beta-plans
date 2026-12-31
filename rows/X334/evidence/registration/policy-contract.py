"""Check publication and support citations from tmle, with base next to it."""
from pathlib import Path
import hashlib,json
import cleverly
import pandas as pd
from tests.studies.canonical_mtp_policy_variance import STUDY as r
from tests.studies.evidence import performance,schema,document,manifest
from tests.studies.evidence.property_verdicts import read_property_table
from tests.unit.test_support_rows import ALL_ROWS,EXEMPT_STUDIES
from cleverly._support_rows import POLICY_NOTES
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
dest=r.artifacts
base=Path('../base/tests/canonical')/dest.name
lines=[]
def note(*args):
    lines.append(' '.join(map(str,args)))
    print(lines[-1],flush=True)
    Path(__file__).with_suffix('.txt').write_text('\n'.join(lines)+'\n',newline='\n')
slug='correlated-contrast-interval'
refs=[row.id for row in ALL_ROWS if slug in row.evidence]
note('citing support rows',refs,'exempt',slug in EXEMPT_STUDIES)
assert not refs
for study in ['canonical-tmle','incremental-interventions','canonical-ltmle']:
    note(study,[row.id for row in ALL_ROWS if study in row.evidence][:4])
new,old=[json.loads((d/'manifest.json').read_text()) for d in [dest,base]]
for k in old:
    if k not in ('sha256','study_module_sha256'):assert old[k]==new[k]
assert old['study_module_sha256'].items()<=new['study_module_sha256'].items()
assert set(new['study_module_sha256'])==set(r.modules)
assert all(Path(k).exists() for k in r.modules)
files=[p for p in dest.iterdir() if p.suffix in ['.csv','.parquet']]
assert new['sha256']==manifest.hashes(files)
assert len(files)==9 and pd.read_csv(dest/'equivalence.csv').empty
note('verified',len(files),'results and',len(r.modules),'module names. Original provenance preserved.')
q=read_property_table(r)
for name,prefix in [('G39.sdr.tau5',('pricing_sdr_tau5__',)),('G39.sdr.tau2',('pricing_sdr_tau2__',)),('G10.continuous',('p4_ltmle__','boundaries_ltmle_p4__')),('G24.mtp.in_sample',('p4_sdr__','boundaries_sdr_p4__'))]:
    b=q[q.cell.str.startswith(prefix)&q.cell.str.endswith('__option')&q.property.isin(['policy_variance','policy_calibration'])]
    for col,label in [('se_ratio','SE ratio'),('coverage','coverage')]:
        v=b[col]
        val=' to '.join(dict.fromkeys(f'{val:.3f}' for val in [v.min(),v.max()]))
        note(name,label,val,'quoted?',label+' '+val in POLICY_NOTES[name][0])
a,b=[manifest.read_rows(dest/(k+'.parquet')) for k in ('replicates','property-replicates')]
schema.validate_replicates(a,record=r)
def check(k,values):
    f=pd.read_csv(dest/k)
    pd.testing.assert_frame_equal(f,values,check_dtype=False,check_exact=False,rtol=1e-10,atol=1e-12)
    note(k,len(f),'reproduced')
check('summary.csv',performance.summarize(a))
check('coverage-controls.csv',r.runner().coverage_controls(a))
check('performance-tests.csv',performance.independent_performance_tests(a,record=r,n_jobs=1))
check('properties.csv',r.properties().summarize_properties(b))
data=document.load(r)
txt=r.document_path.read_text()
for k in ['accuracy','properties']:
    assert '\n'.join(document.GENERATED[k](r,data)) in txt
assert '\n'.join(document.interval_tables(r)) in txt
note('accuracy, properties and intervals tables match')

