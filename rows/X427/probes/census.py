import ast,csv,subprocess,re,json
from collections import Counter
from tests.studies.evidence.registry import registered,ROOT
from tests.studies.ctmle_derivative_properties import PAIRED_FAMILIES
from tests.unit._capability_sweep_support import fit_ctmle_derivative
from replay import replay,replace,warnings,time
files=subprocess.check_output(['git','ls-files','*.py','*.md','*.ipynb','*.rst'],cwd=ROOT,text=True)
calls=Counter()
sites=set()
for f in files.splitlines():
    p=ROOT/f
    t=p.read_text(encoding='utf8')
    if 'retarget' not in t: continue
    if f.endswith('.ipynb'):
        t='\n'.join(''.join(c['source']) for c in json.loads(t)['cells'] if c['cell_type']=='code')
    if not f.endswith('.py'):
        if re.search(r'\.retarget\s*\(',t): print('mention',f)
        continue
    for n in ast.walk(ast.parse(t)):
        if isinstance(n,ast.Attribute) and n.attr=='retarget':
            calls['/'.join(p.relative_to(ROOT).parts[:2])]+=1
            if f.startswith('tests/studies/'):
                print(f,n.lineno,ast.unparse(n))
                if ast.unparse(n)!='law.retarget': sites.add(f)
print(calls)
studies=registered()
print(len(studies),[r.slug for r in studies if sites.intersection(r.modules)])
r=next(r for r in studies if r.slug=='ctmle-derivative')
for f in ['summary','properties','paired-tmle','dr-pilot']:
    with r.artifact(f+'.csv').open() as h: rows=list(csv.DictReader(h))
    if f=='summary': rows=[v for v in rows if v['implementation']==r.implementation]
    if f=='properties': rows=[v for v in rows if v['property'] in PAIRED_FAMILIES and v['cell']!='iid_control']
    print(f,len(rows),sum(int(v.get('replicates',0)) for v in rows))
warnings.simplefilter('ignore')
start=time.process_time()
q=fit_ctmle_derivative()
n=replace(q.nuisance,treatment_partner=None,targeting_outcome=None)
q=replace(q,repeats=(replace(q.repeats[0],nuisance=n),))
a,_,b=replay(q,g_bounds=q.config.g_bounds)
print('paired SE',a['ate'].std_error,b['ate'].std_error,'CPU',time.process_time()-start)
