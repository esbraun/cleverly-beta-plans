"""Verify the cross-study note, pilot quotas and reported denominators."""
from msm_cumulative_bound import *
from scipy.stats import beta
w=D.parent/'working_model_few_events'
audit=json.loads((P/'evidence/audit/delta-C.json').read_text())
mw=json.loads((w/'manifest.json').read_text())
for artifact,sha in mw['sha256'].items():
    with (w/artifact).open('rb') as fp: assert hashlib.file_digest(fp,'sha256').hexdigest()==sha
ledger=(D.parent/'recorded-before.md').read_text(encoding='utf8')
assert hashlib.sha256((w/'manifest.json').read_bytes()).hexdigest() in ledger
rows=[]
for chunk in pq.ParquetFile(w/'property-replicates.parquet').iter_batches(
        20000,columns=['cell','replicate','fit_attempts','covered','withheld','lost_withheld_before'],use_threads=False):
    f=chunk.to_pandas(use_threads=False)
    rows.append(f.loc[f.cell.str.startswith('loss_confounded__')].copy())
x=pd.concat(rows,ignore_index=True)
print(x.groupby('cell').agg({'replicate':'nunique','fit_attempts':'sum','covered':'sum','withheld':'sum'}))
g=csv('gates',w).set_index('cell')
for term in ['d','V']:
    z=x[x.cell==f'loss_confounded__{term}__today']
    a=g.loc[f'loss_confounded__{term}__kept']
    assert len(z)==2000 and z.withheld.sum()==0 and a.value==0 and a.passed
    assert abs(a.ci_upper-beta.ppf(.995,1,2000))<1e-12
    for side in ('base','change'):
        group=audit['few_event_gates'][side+'/'+z.cell.iloc[0]]
        assert not group['unresolved'] and group['n']==2000
        for col in ('value','ci_upper','limit_high','passed'):
            assert group['gate'][col]==a[col]
tot=np.zeros(3,int)
for term in ('1','d','V'):
    row=audit['terms'][w.name+'/all/interval/msm_regimen['+term+']']
    assert row['eligible']==2000 and row['shared']+row['chargeable']==row['gross']
    tot+=[row['gross'],row['shared'],row['chargeable']]
    print(term,row,row['gross']/2000)
print('totals',tot,tot/6000)
print('three',audit['terms']['three/all/interval/msm_regimen[W]'])
print('early screens',219/700,220/700,86/410,78/86,79/86)
pilot=P/'evidence/pilot'
pg=csv('gates',pilot)
dg=csv('gates')
cols=['stream','gate','arm','group','event','quota','required']
pd.testing.assert_frame_equal(pg[cols],dg[cols])
print('pilot decisions')
print(csv('decisions',pilot).query("decision!='declare'")[['stream','draws','failures','decision']])
rr=csv('readings',pilot)
print(rr[(rr.group=='shown') & (rr.part=='all') & rr.stream.isin(['C1','C2','I8'])][['stream','draws','bounded_hits','open_hits']])
pin=csv('pinned-losses',P/'evidence/build')
print('pinned',pin.groupby('side').size())
assert (pin.R<.95).all() and (pin.H>=.65).all()
for name in ['base','change']:
    lines=(P/f'evidence/build/pinned-{name}.txt').read_text().splitlines()
    assert all(line.split()[3]=='0' for line in lines)
    print(name,sum(int(line.split()[2]) for line in lines))
x=pq.read_table(D/'property-failure-witnesses.parquet',use_threads=False).to_pandas(use_threads=False)
assert set(x.cell)=={'Rare__bounded','Rare__open'}
for _,witness in x.groupby('cell'):
    assert len(witness)==4000 and set(witness.replicate)==set(range(4000))
assert not len(csv('property-failure-accounting'))
print('witnesses',len(x))
for name,sha in manifest['study_module_sha256'].items():
    content=Path('tmle',name).read_bytes().replace(b'\r\n',b'\n')
    if hashlib.sha256(content).hexdigest()!=sha: print('module drift',name)
