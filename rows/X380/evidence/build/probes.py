"""Run the six small witnesses from either checkout. Use local X310 laws only."""
from pathlib import Path
import sys, os, subprocess, types, contextlib, io
import cleverly, tests.studies
import frozen as G
import numpy as np
here=Path(__file__).parent
root=here.parents[1]
tree=Path.cwd()
assert Path(cleverly.__file__).is_relative_to(tree/'src')
sys.modules['guard']=G
native=G.REAL
if tree.name=='tmle':
    G.REAL=G.L._linear_correct
    G.fraction=G.L._guard_fraction
    G.correct=native
    original=G.apply
    def apply(first,raw,k,alpha,anchor=np.sqrt(G.K)):
        expected=original(first,raw,k,alpha,anchor)
        if alpha==G.stats(first,raw,k)[-1]:
            actual=G.L._guard_curve(first,raw,k.get('cluster'),k.get('centring'),k.get('replicates'))
            np.testing.assert_array_equal(actual.curve,expected.curve)
            return actual
        return expected
    G.apply=apply

def load_laws():
    for name in ('two_fold_laws','two_fold'):
        code=subprocess.check_output(['git','show',f'feec0717:tests/studies/{name}.py'],env=dict(os.environ,GIT_NO_LAZY_FETCH='1'))
        module=types.ModuleType('tests.studies.'+name)
        sys.modules[module.__name__]=module
        setattr(tests.studies,name,module)
        exec(compile(code,name+'.py','exec'),vars(module))

if __name__=='__main__':
    load_laws()
    with (here/(tree.name+'.out')).open('w',newline='\n') as out, contextlib.redirect_stdout(out):
        for name in ['exact','bounds3','attack','blip','two','attack2']:
            print(name,flush=True)
            path=root/('probes' if name in ['exact','bounds3','attack'] else 'evidence-review')/(name+'.py')
            src=path.read_text().replace('N=4000','N=200').replace('N=1500','N=200').replace('N=400)','N=200)')
            src='\n'.join(line for line in src.splitlines() if not line.startswith(('sys.path','import cleverly; assert')))
            sys.argv=[name,'named']
            exec(compile(src,name+'.py','exec'),{'__name__':'__main__'})
