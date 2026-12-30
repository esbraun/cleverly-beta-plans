"""Run after studies.py. Count failures and refit exposure, no estimator fits."""
import csv,gzip,math,re,time
from pathlib import Path
import pyarrow.parquet as pq
root=Path("tmle/tests/canonical")
start=time.process_time()
registry=Path(__file__).with_name('studies.txt').read_text().splitlines()
extra=['known_node_mechanisms','two_fold','missingness_tilt_inference','ovb_limit_plain']
names=[s.split()[0] for s in registry if s.split()[0] not in ['CPU','registry'] and 'parquet' not in s]
for name in sorted(set(names+extra)):
    d=root/name
    if not d.exists(): continue
    f=d/'properties.csv'
    if f.exists():
        rows=list(csv.DictReader(f.open(encoding='utf8')))
        failures=sum(int(float(r.get('failed_replicates') or 0))>0 for r in rows)
        boot=[float(r['bootstrap_failed_fraction']) for r in rows if r.get('bootstrap_failed_fraction')]
        print(name,len(rows),failures,len(boot),max(boot,default='-'))
    if name not in ['tmle3_msm','projection_methods','hazard_msm']: continue
    for f in sorted(d.glob('*.parquet')):
        n=flag=0
        tab=pq.ParquetFile(f)
        for batch in tab.iter_batches(2048,use_threads=False):
            for row in batch.to_pylist():
                if not row.get('implementation','cleverly').startswith('cleverly'):continue
                n+=1
                flag+=bool(row.get('failed_replicates',0) or not math.isfinite(row['estimate']) or
                           re.search(r'collinear|unidentified|refit_plugin|fold_evaluated',str(row)))
        print(name,f.name,n,flag)
    for f in d.glob('*.csv.gz'):
        with gzip.open(f,'rt',encoding='utf8') as stream:
            head=next(stream)
            n=bad=0
            for line in stream:
                n+=1
                bad+=bool(re.search('collinear|unidentified|refit_plugin',line))
        print(name,f.name,n,bad,head.strip()[:140])
    for module in {'tmle3_msm':['canonical_point_msm','point_msm_properties'],
                   'projection_methods':['projection_methods','projection_methods_properties','projection_methods_limit'],
                   'hazard_msm':['canonical_hazard_msm','hazard_msm_properties','hazard_msm_law']}[name]:
        code=(root.parent/'studies'/(module+'.py')).read_text(encoding='utf8')
        print(module,'nested options',re.findall(r'\b(?:n_bootstrap|replicate_variance|cluster_variance|targeting_scheme|cv_evaluation|fold_evaluated)\b',code))
print('CPU',time.process_time()-start)
