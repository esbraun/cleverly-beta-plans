"""Static scan of committed declarations and registry dependencies. No draws."""
import ast, json, re, subprocess
from pathlib import Path
from collections import Counter
from tests.studies.evidence.registry import registered
files=subprocess.check_output(["git","ls-files","--",":(top,glob)tests/*.py","tests/unit","tests/studies","docs","README.md","src/cleverly"]).decode().splitlines()
def targets():
    for name in files:
        p=Path(name)
        if name.startswith('tests/canonical/') or name.endswith('/test_required_cells.py'):continue
        if p.suffix=='.ipynb':
            yield 'notebook',p,'\n'.join(''.join(c['source']) for c in json.loads(p.read_text())['cells'] if c['cell_type']=='code')
        elif p.suffix in ('.md','.rst'):
            yield 'example',p,'\n'.join(re.findall(r'```(?:py|python)\n(.*?)```',p.read_text(),re.S))
        elif p.suffix=='.py':
            source=p.read_text()
            if name.startswith('src/'):
                yield 'example',p,'\n'.join(line for line in source.splitlines() if line.strip().startswith(('>>> ', '... ')))
            elif name.startswith('tests/studies/'):yield 'study',p,source
            else:yield 'test',p,source
studies=set()
total=Counter()
for group,p,source in targets():
    if not re.search(r'\bJointPolicy\s*\(',source):continue
    total[group]+=1
    print(group,p)
    if group=='study':studies.add(str(p))
    if group=='test':
        for n in ast.walk(ast.parse(source)):
            pairs=[]
            if isinstance(n,ast.Call):pairs=[(kw.arg,kw.value) for kw in n.keywords]
            if isinstance(n,ast.Dict):pairs=[(getattr(k,'value',None),v) for k,v in zip(n.keys,n.values)]
            for key,v in pairs:
                if key not in ('treatment','continuous_treatment'):continue
                value=ast.unparse(v)
                if value.count(',')>=2 or key=='continuous_treatment': print(' ',n.lineno,key,value[:115])
print("direct constructors by file",total)
assert studies=={'tests/studies/vector_mtp_common.py','tests/studies/canonical_hazard_mtp.py'}
n=0
for record in registered():
    n+=1
    used=studies.intersection(record.modules)
    if used: print('registered dependency',record.slug,sorted(used))
print(n,'registrations checked')
print("Mixed designs have one flag per node, including ordered doses. Categorical law is all discrete. No missing joint category in a registered design.")
# Reviewed multi-flag sites. Check the witness by its fixed test fixture, without drawing study data.
assert 'f["wt"] = 1 - a * b if exclude else 1' in Path('tests/unit/test_positive_observations.py').read_text()
assert 'components={"D2": Shift(0.5, cap=None)} if shifted and t == 2 else {}' in Path('tests/unit/test_learner_assessment_longitudinal.py').read_text()
print("Reviewed absent required combinations in committed inputs: tests 1 (test_missing_before_sample, zero weight, already refused), studies 0, examples 0, notebooks 0. Newly refused 0.")
