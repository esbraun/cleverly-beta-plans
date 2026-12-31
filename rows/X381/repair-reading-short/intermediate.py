from common import *
import ast
path=Path('scratch/f00-source.txt')
code=path.read_text(encoding='utf-8-sig')
module=ast.parse(code)
module.body=[node for node in module.body if isinstance(node,ast.FunctionDef) and node.name in ('_score_directions','_pair_lost')]
assert len(module.body)==2
with pytest.MonkeyPatch.context() as m:
 ns=vars(ec).copy()
 exec(compile(module,str(path),'exec'),ns)
 for f in module.body: m.setattr(ec,f.name,ns[f.name])
 for name in ('newtests','above'):
    print(name)
    sys.modules.pop('signalprobe',None)
    runpy.run_path('scratch/'+name+'.py',run_name='__main__')
