"""Read BASE registration and committed CSVs only. Flags are candidates."""
from tests.studies.evidence.registry import registered,property_record_files
from pathlib import Path
from functools import cache
import csv,re,ast
from collections import Counter
@cache
def scan(p):
    hits=set()
    for n in ast.walk(ast.parse(p.read_text())):
        if isinstance(n,ast.Call):
            keys={k.arg for k in n.keywords}
            keys.add(ast.unparse(n.func).split('.')[-1])
        elif isinstance(n,ast.Dict):
            keys={k.value for k in n.keys if isinstance(k,ast.Constant)}
        else: continue
        for key in keys:
            if key in ('weights','weights_type','two_phase','replicates','replicate_variance',
                       'ReplicateDesign','TwoPhase','sample_limit','ratio_trim','JointPolicy',
                       'with_weights','with_replicate_weights','phase_two','treatment_probabilities'):
                hits.add(key)
    return hits
def read(p):
    if not p.exists(): return []
    with p.open(newline='') as f: return list(csv.DictReader(f))
c=Counter()
for r in registered():
    base=Path('tmle/tests/canonical')/r.artifacts.name
    files=[Path('tmle')/m for m in r.modules if m.startswith('tests/') and m.endswith('.py') and '/evidence/' not in m]
    keys=set().union(*(scan(p) for p in files))
    a,b=[read(base/f) for f in ('summary.csv','properties.csv')]
    missing=[f for f in property_record_files(r) if not (base/f).exists()]
    c.update(studies=1,summary=len(a),properties=len(b),absent=len(missing))
    c.update(keys)
    if {'JointPolicy','ratio_trim'}<=keys:c['both']+=1
    print(r.slug,len(a),len(b),','.join(sorted(keys)),','.join(missing))
    for row in a+b:
        cell=row.get('scenario') or row.get('cell','')
        if (r.slug.startswith('two-phase') and row.get('implementation')!='txshift' and (cell+' '+row.get('estimand','')).find('augmented_')>=0) or re.search('refit_(brr|jkn|msm)',cell.lower()):
            c[r.slug+'_'+('properties' if 'cell' in row else 'summary')]+=1
            print('cell',r.slug,cell,row.get('estimand','-'),row['replicates'],row.get('se_ratio'),row.get('coverage'))
print(c)

# Inventory possible zero-weight expressions without running any design.
@cache
def candidates(p):
    result=set()
    for n in ast.walk(ast.parse(p.read_text())):
        if not isinstance(n,(ast.Assign,ast.AnnAssign,ast.keyword)): continue
        key=n.arg if isinstance(n,ast.keyword) else ast.unparse(n).split("=")[0]
        if not key or not re.search(r"\b(wt|weight|weights|obs_weights|sample_weight|wts)\b",key,re.I): continue
        if n.value is None: continue
        val=ast.unparse(n.value)
        if re.search(r"\b(zeros|zeros_like|where|clip|False|0(\.0)?)\b|==|!=|astype\(",val):
            result.add((p.name,n.lineno,key[:65],val[:125]))
    return result
matches=set()
for r in registered():
    for m in r.modules:
        if m.startswith('tests/') and m.endswith('.py') and '/evidence/' not in m:
            matches.update(candidates(Path('tmle')/m))
for line in sorted(matches): print("candidate",*line)
print("Candidate expressions",len(matches))
