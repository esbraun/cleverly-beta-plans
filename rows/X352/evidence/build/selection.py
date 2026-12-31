"""Select nearby tests from definitions, fields and public routes."""
import ast,re,subprocess
from pathlib import Path
out=Path(__file__).parent
def diff(*args):
    return subprocess.check_output(['git','diff',*args,'--','src'],text=True,encoding="utf8")
symbols=set()
for f in diff('--name-only').splitlines():
    lines=set()
    for a,n in re.findall(r'^@@ .*?\+(\d+)(?:,(\d+))? @@',subprocess.check_output(['git','diff','-U0','--',f],text=True,encoding='utf8'),re.M):
        lines.update(range(int(a),int(a)+int(n or 1)))
    for node in ast.walk(ast.parse(Path(f).read_text(encoding='utf8'))):
        if not isinstance(node,(ast.FunctionDef,ast.ClassDef,ast.AnnAssign)): continue
        if lines.isdisjoint(range(node.lineno,node.end_lineno+1)):continue
        if isinstance(node,ast.AnnAssign):
            if isinstance(node.target,ast.Name):symbols.add(node.target.id)
        else:symbols.add(node.name)
routes='TMLE CVTMLE LTMLE AdaptiveIPTW MediationTMLE survival missingness_tilt ratio contrast paf par retarget median_covariance interval_reference skew_interval'.split()
def pattern(names):return re.compile(r'\b(?:'+'|'.join(sorted(names))+r')\b')
all_names=pattern(symbols.union(routes))
specific=pattern({s for s in symbols if len(s)>6 and s.startswith('_')}|set('paf par missingness_tilt skew_interval median_covariance ratio_contrast transform_estimate smooth_contrast interval_reference hidden_variance PolicyRecord'.split()))
ranked=[]
for path in Path('tests').rglob('test_*.py'):
    if path.name=='test_method_evidence.py':continue
    x=path.read_text(encoding='utf8')
    hits=set(all_names.findall(x))
    guard='memory' in path.name or ('reviewed' in x.lower() and ('function' in x or 'src/' in x))
    if not (hits or guard):continue
    near=bool(re.search('policy_ratio|inference_status|hidden_variance|skew|contrast|missingness_tilt|attributable|mediation|recorded_before|ratio_|_ratios|median|replicate_weight|bound_replay',path.name))
    score=1000*guard+300*near+20*len(set(specific.findall(x)))+min(15,len(hits))+min(12,len(re.findall(r'\.ratio\(',x)))
    ranked.append((score,path.as_posix()))
ranked.sort(key=lambda x:(-x[0],x[1]))
for file,rows in [('symbols',sorted(symbols)),('universe',[f'{s} {f}' for s,f in ranked]),('nearest',[f for s,f in ranked[:124]])]:
    (out/(file+'.txt')).write_text('\n'.join(rows)+'\n',newline='\n')
print(len(ranked),sum(s>=1000 for s,f in ranked),ranked[123])

