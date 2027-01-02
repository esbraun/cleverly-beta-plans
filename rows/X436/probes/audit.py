"""Run from the parent of tmle. Site ledger to stdout, paired effects to stderr."""
import ast,sys,time,re
from pathlib import Path
from collections import defaultdict
from tests.unit import test_estimator_invariances as t
import numpy as np
root=Path('tmle/src/cleverly').resolve()
hits=defaultdict(set)
mon=sys.monitoring
trace='trace' in sys.argv
def line(code,i):
    if '/src/cleverly/' in code.co_filename:
        hits[code.co_filename,i].add(route)
    return mon.DISABLE
if trace:
    route='setup'
    mon.use_tool_id(4,'sites')
    mon.register_callback(4,mon.events.LINE,line)
    mon.set_events(4,mon.events.LINE)
moves={}
start=time.process_time()
for route in [r.name for r in t.ROUTES]+['clustered','multi_arm']:
    if trace: mon.restart_events()
    try:
        if route.startswith('continuous_'):
            print(route,'no weights argument',file=sys.stderr)
            continue
        a,b,idx=t.pair(route,'Z')
        if hasattr(a,'in_sample'):
            print(route,'prediction',np.max(abs(a.in_sample-b.in_sample[idx])),file=sys.stderr)
            a,b=a.fit,b.fit
            if route=='curve_ep': continue
        p=[];s=[];raw=[]
        for key,x in t.estimates(a).items():
            y=t.estimates(b)[key]
            raw.append(abs(x.psi-y.psi))
            left,right=x.to_dict(),y.to_dict()
            assert left.keys()==right.keys()
            if x.supplies_inference and x.std_error:
                p.append(raw[-1]/x.std_error)
                s.append(abs(y.std_error/x.std_error-1))
        moves[route]=max(p,default=None)
        print(route,max(p,default=None),max(s,default=None),max(raw),file=sys.stderr)
    except Exception as e:
        print(route,type(e).__name__,str(e)[:130],file=sys.stderr)
print('cpu',time.process_time()-start,file=sys.stderr)
if not trace: sys.exit()
mon.set_events(4,0)
rx=re.compile(r'count|mean|mass|share|median|percentile|quantile|rank|svd|qr|unique|sum|var|std|cov|norm|equal|all|any|^len$|min|max|ptp|close|refus|raise|error|bound|weight|support|overlap|fold|cluster|sample|sort|clip|bincount',re.I)
for path in sorted(root.rglob('*.py')):
    lines=path.read_text().splitlines()
    tree=ast.parse(path.read_text())
    sites={}
    for node in ast.walk(tree):
        if isinstance(node,ast.Call) and rx.search(ast.unparse(node.func).split('.')[-1]):
            sites[node.lineno]=ast.unparse(node.func)[:54]
        elif isinstance(node,(ast.Raise,ast.Compare)) or isinstance(node,ast.Attribute) and node.attr in ('n','shape','size'):
            sites.setdefault(node.lineno,type(node).__name__)
    for i,op in sorted(sites.items()):
        seen=sorted(hits.get((str(path),i),()))
        key=str(path.relative_to(root))
        group=('input' if key.startswith(('data/','longitudinal/data')) else
               'spread' if key.startswith('inference/') else
               'assessment' if key.startswith(('validation/','plotting/','sensitivity/')) else
               'training' if key.startswith('learners/') else 'other')
        print(f'{key}:{i}',op,lines[i-1].strip()[:110],group,
              ','.join(f'{r}={moves.get(r)}' for r in seen) or 'unseen',sep='\t')
