"""Search both checkouts, including removed definitions. Run in tmle."""
from pathlib import Path
import re,ast
E=Path(__file__).parent
trees=[Path('.'),Path('../base')]
changes=set()
files=set()
for tree in trees:
 for p in (tree/'tests').rglob('*.py'):
    f=p.relative_to(tree)
    if 'unit' in f.parts or 'tests/studies/' not in f.as_posix() and f.name not in ('property_differential.py','regenerate.py'): continue
    if not all((t/f).is_file() for t in trees):continue
    a,b=[(t/f).read_text(encoding='utf8') for t in trees]
    if a==b:continue
    files.add(f.stem)
    def definitions(s):
        return {n.name:ast.dump(n) for n in ast.walk(ast.parse(s)) if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    x,y=definitions(a),definitions(b)
    changes.update(k for k in x.keys()|y.keys() if x.get(k)!=y.get(k))
names=changes|files|set('module_sha256 named_sample_streams scenario_seed_owners property_artifacts replicate_seed SHARDS SIZES STUDY SEED PROPERTY_RULES PROPERTY_CELLS REPLICATES RECORDS LAWS CONDITIONAL MULTI X334_MODULES POST_FLIP CURRENT diagnostic_seed named_seed'.split())
pattern=re.compile(r'(?i)\b('+'|'.join(sorted(names))+r')\b|reviewed function|test_.*memory|correlated.contrast.interval|hazard.time.varying.multinode|mtp.policy.variance|x334')
candidates={}
for tree in trees:
 for p in (tree/'tests').rglob('test_*.py'):
    s=p.read_text(encoding='utf8')
    hits=set(m[0] for m in pattern.finditer(s+'\n'+p.name))
    if hits:candidates[p.relative_to(tree).as_posix()]=hits
def near(f):
    return bool(re.search('x334|correlated_contrast_interval|hazard_time_varying_multinode|mtp_policy_variance|test_(longitudinal.*memory|point_memory|memory_budget|survival_memory|hidden_flag|fold_average_record|riesz_hidden_variance|longitudinal_mixed_node_sites|study_provenance|test_tiers|property_loops|method_evidence|study_seeds|study_registry|evidence_registry|evidence_seeds|declared_run|study_manifest|property_differential|interval_audit|asymmetric_audit|red_cells|recorded_before|evidence_navigation|method_evidence_grid|study_modules|study_registration|study_declarations|study_record|hazard_walk_blocks)',f)) or bool(candidates[f]&{'named_sample_streams','scenario_seed_owners','x334_gates','x334_fits','x334_driver','correlated_contrast_interval','replicate_seed','reviewed function'})
for flat,rows in [('candidates',[k+' '+','.join(sorted(v)) for k,v in candidates.items()]),('nearest',[k for k in candidates if near(k)])]:
    print(flat,len(rows))
    (E/(flat+'.txt')).write_text('\n'.join(sorted(rows))+'\n',newline='\n')
print(sorted(changes))

selected={f for f in candidates if near(f) and ('replicate_seed' not in candidates[f] or re.search('x334|test_evidence_framework|test_study_seed_roots|test_method_evidence|test_scenario_sizes|mtp_policy_variance|hazard_time_varying_multinode|correlated_contrast_interval|test_declared_run|test_property_loops',f))}
selected.update(f for f in candidates if re.search(r'(?i)x334|mtp.policy.variance|hazard.time.varying.multinode|correlated.contrast.interval',','.join(candidates[f])))
selected.update(p.as_posix() for p in Path('tests/unit').glob('test_*memory*.py'))
selected.update('tests/unit/test_'+n+'.py' for n in ('asymmetric_default','band_rerun','red_cell_ledger','documentation_links'))
(E/'selected.txt').write_text('\n'.join(sorted(selected))+'\n',newline='\n')
print('selected',len(selected))
