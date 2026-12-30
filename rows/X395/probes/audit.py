"""Inventory of declared rr targets and committed rows. Run with the library on PYTHONPATH."""
import csv,re,subprocess
from pathlib import Path
from tests.studies.evidence.registry import registered
import pyarrow.parquet as pq
root=Path(__file__).resolve().parents[4]/'tmle'
out=Path(__file__).parent
def git(*args):
    return subprocess.check_output(['git','-C',str(root),'ls-files','-t',*args],text=True).splitlines()
files={l[2:]:l[0] for l in git('tests/canonical')}
token=re.compile(r'(?<![a-z])rr(?![a-z])|risk[_ -]ratio',re.I)
def tab(file):
    with file.open(encoding='utf-8-sig',newline='') as f:
        yield from csv.DictReader(f)
allstudies=registered()
with (out/'audit.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['slug','folder','primary_declarations','committed_summary_rows','property_matches','replicates','property_replicates','cells','properties'])
    for s in allstudies:
        d=s.artifacts.resolve()
        name=d.relative_to(root.resolve()).as_posix()
        decl=[(a,b) for a,v in s.scenarios.items() for b in v if token.search(b)]
        def state(stem):
            tags=[v for k,v in files.items() if k.startswith(name+'/'+stem+'.')]
            return 'absent' if 'S' in tags else 'here' if tags else '-'
        rows=[]
        for stem in ['summary','properties']:
            path=d/(stem+'.csv')
            items=[]
            if path.exists():
                for row in tab(path):
                    if stem=='summary':
                        if row.get('implementation',s.implementation)!=s.implementation: continue
                        keys=['scenario','estimand']
                    else: keys=['property','cell','role']
                    cell='/'.join(str(row.get(k,'')) for k in keys)
                    if token.search(cell if stem=='properties' else str(row.get('estimand',''))):
                        items.append(cell)
            rows.append(items)
        w.writerow([s.slug,d.name,len(decl),len(rows[0]),len(rows[1]),state('replicates'),
                    state('property-replicates'),'|'.join(rows[0]),'|'.join(rows[1][:60])])
        if decl or any(rows):
            print(s.slug,d.name,len(decl),len(rows[0]),len(rows[1]),state('replicates'),state('property-replicates'),flush=True)
print('registered',len(allstudies))
for folder in ['tmle3','tmle3_cvtmle','small_sample_wald','sparse_arm_support']:
    d=root/'tests/canonical'/folder
    for path in d.glob('*replicates.parquet'):
        q=pq.ParquetFile(path)
        cols=[c for c in ['implementation','scenario','estimand','cell','property'] if c in q.schema.names]
        hits={}
        for batch in q.iter_batches(columns=cols,batch_size=4096):
            for r in batch.to_pylist():
                if token.search(r.get('estimand',r.get('cell',''))):
                    key=tuple(r.values())
                    hits[key]=hits.get(key,0)+1
        print(folder,path.name,q.metadata.num_rows,hits)
    if folder=='sparse_arm_support':
        print(folder,'summary.json',len(token.findall((d/'summary.json').read_text())))
