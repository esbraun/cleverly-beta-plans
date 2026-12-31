"""Rev 2. Run from probes. Stream registered summaries, count actual routes and inspect available draws."""
import csv, statistics
from collections import Counter
from pathlib import Path
import pyarrow.parquet as pq
from exposure import registered, profile, paper, wide, declare
import exposure, rule
from cleverly import _support as support
from cleverly._design_width import design_columns

def simple(z,p):
    if not support.donsker(z): return False
    width=design_columns(z,p,0,indicators=False)
    return not width.lower_bound and width.total<=3

def route(d,k,r):
    cell=r.get('cell','')
    if d in ('known_mechanism_drtmle','drtmle_one_wrong'):
        return 'foldwise' if cell.startswith('q_wrong_g_glm_cf__') else 'sample'
    if d in ('drtmle','drtmle_stratified','multi_arm_drtmle','default_bands','refuter_calibration_point'):
        return 'pooled'
    if d=='small_sample_wald':
        if cell.startswith('nonh1_slow'): return 'sample'
        if cell.startswith('drtmle_v2') and not cell.endswith('foldwise'): return 'pooled'
    if d=='drtmle_foldwise' and cell in paper: return paper[cell].reduced_crossfit
    return 'foldwise'

def scan():
    records=registered()
    declare()
    exposure.simple=simple
    total=Counter()
    studies=Counter()
    checked={}
    files=Counter()
    for item in records:
        d=Path(item.artifacts)
        for k,name in [('primary','summary.csv'),('property','properties.csv')]:
            with (d/name).open(encoding='utf-8-sig',newline='') as f:
                for r in csv.DictReader(f):
                    spec=profile(d.name,k,r)
                    cell=r.get('cell','')
                    # The plain and stratified fits request ey_obs together with arm means.
                    if d.name=='few_cluster_point_estimands' and cell.startswith('drtmle_known') and '-ey_obs' in cell:
                        assert spec is None
                        spec=('known','column')
                        files['joint_ey_obs']+=1
                    if not spec:
                        if d.name=='projection_methods' and cell.startswith('dr_known'): files['dr_known']+=1
                        continue
                    m,z=spec
                    a=route(d.name,k,r)
                    if a!='foldwise':
                        if z not in checked: checked[z]=wide(z)
                        assert not checked[z],(d.name,z)
                    studies[item.slug,m,k,a]+=1
                    total[m,k,a]+=1
    with open('routes2.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('study source table route rows'.split())
        for key,n in sorted(studies.items()): w.writerow([*key,n])
    print('registry',len(records),'mapped',len({k[0] for k in studies}),total,files,flush=True)
    for item in records:
        d=Path(item.artifacts)
        if d.name not in ('drtmle_foldwise','projection_methods'): continue
        for prefix in ('','property-'):
            p=pq.ParquetFile(d/(prefix+'replicates.parquet'))
            print(d.name,prefix,p.metadata.num_rows)
            if not prefix: continue
            counts=Counter()
            rows=[]
            for batch in p.iter_batches(batch_size=1024,use_threads=False):
                for r in batch.to_pylist():
                    if r['cell']=='ate__spline_qr': rows.append(r)
                    if r['cell'].startswith('dr_known'): counts[r['cell']]+=1
            if rows:
                assert len({r['replicate'] for r in rows})==len(rows)==1200
                print('spline covered',sum(r['covered'] for r in rows),'SE/SD',
                      statistics.mean(r['std_error'] for r in rows)/statistics.stdev(r['estimate'] for r in rows))
            if counts: print('declared projections',len(counts),sum(counts.values()))
if __name__=='__main__': scan()
