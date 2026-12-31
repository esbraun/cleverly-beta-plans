from schema import *
import numpy as np, warnings,collections
from tests.studies import few_cluster_point_estimands as study, few_cluster_point_estimands_properties as prop, few_cluster_floor as floor
from cleverly import _inference_status as status
from tests.unit import test_recorded_before as ledger
warnings.filterwarnings('ignore',category=pd.errors.Pandas4Warning)
old,new=[json.loads((z/'manifest.json').read_bytes()) for z in (b,d)]
a=new['composite']['analysis']
print('missing',old['configuration'].keys()-new['configuration'].keys(),'mode',new.get('generation_mode'))
for key,name in [('timing','property-timing.csv'),('floors','point-floors.csv')]:
    assert a[key]==hashlib.sha256((d/name).read_bytes()).hexdigest()
base=new['composite']['baseline']
assert hashlib.sha256("".join(k+v for k,v in sorted(base['history'].items())).encode()).hexdigest()==study._HISTORY
for i,shard in enumerate(study.ratio_shards()):
    for j,key in enumerate(shard):
        args=new['composite']['selection'][study.key_label(key)]
        assert args[args.index('--rank')+1]==str(j) and args[args.index('--shard')+1]==str(i)
        assert args[args.index('--stream')+1]=='property'
print('worker map OK')
rows=read(d,'properties','cell property role requested_draws replicates failed_replicates shown_draws withheld_draws passed property_passed shown_ci_lower shown_ci_upper se_ratio_ci_lower se_ratio_ci_upper paired_se_ratio_ci_upper paired_positive_se_ratio_ci_upper'.split())
assert set(zip(rows.cell,rows.role))==set(pair for r in study.declared_cells().itertuples() for pair in study.arm_cells(r))
print('declared',len(rows))
routes=prop.routes(rows,floor.accounting_failures(d))
owners={name:list(value) for route in routes.values() for name,value in route.owners.items()}
assert a['owners']==owners
assert set(owners)=={'few_cluster_reference/'+s for s in rows[~rows.passed].cell}
entries={f'{k[0]}/{k[1]}':v for k,v in status.POINT_ESTIMAND_FLOORS.items()}
for f in study.PACKAGE_FAMILIES.values():entries[f+'/ate']=status.CLUSTER_INTERVAL_FLOORS[f]
assert all(entries[k]==v for k,v in a['entries'].items())
print(len(owners),len(a['entries']),collections.Counter(v[1] for k,v in owners.items() if 'projection_log_ratio' in k))
print(collections.Counter(study.CLAUSE_ONE_DISPOSITIONS.values()))
entry=next(row for row in ledger.ROWS if row.manifest==d.name)
ledger.test_a_row_pins_the_committed_manifest(entry)
ledger.test_a_row_names_its_own_section_and_says_why_it_stands(entry)
ledger.test_a_listed_section_holds_its_note(entry)
print('ledger checks passed')
r=rows[rows.cell.str.contains('projection_log_ratio')].set_index('cell')
fail=read(d,'property-failures')
fail=fail[fail.scenarios.str.contains('projection_log_ratio')]
counts=collections.Counter()
for t in fail.itertuples():
    parts=t.scenarios.split(';')
    assert len(parts)==10
    for part in parts:
        name=part.split('/')[1]
        _,law,j,_=name.split('__')
        assert study.draw_seed(law,'projection_log_ratio',int(j[1:]),int(t.replicates),'property')==t.seed
        counts[name]+=1
assert all(counts[key]==8000-v for key,v in r.replicates.items())
assert (r.requested_draws==8000).all()
print('failure seeds + counts OK',len(fail))

