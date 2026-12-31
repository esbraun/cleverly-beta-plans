"""Replay point fits with a later direct contrast. A flat unused third arm is irrelevant."""
from pathlib import Path
root=Path(__file__).parent
code=(root/'screen.py').read_text()
instrument="""
    names=[]
    for arm in e.components:
        names.append(next(v.name for v in result.estimates.values() if v.scale=='level' and np.allclose(v.influence_curve,arm.influence_curve,rtol=0,atol=1e-12)))
    late=result.contrast(lambda x:x[0]-x[1],names,scale='difference',gradient=lambda x:np.array([1.,-1.]))
    same=(late.inference==e.inference and (not e.supplies_inference or np.allclose([*e.ci,e.std_error,e._added],[*late.ci,late.std_error,late._added],rtol=0,atol=1e-12)))
"""
code=code.replace('    # A proper',instrument+'    # A proper').replace('for v in np.unique(a)','for v in [0,l-1]').replace('int(len([x for x in result.estimates.values() if x.scale==\'level\' and x.inference in constant]))','int(same)').replace('scale,held','scale,agree').replace("f'{route}-{thin}.csv'","f'late{route}-{thin}.csv'")
env={'__file__':str(root/'screen.py'),'__name__':'later'}
exec(code,env)
import sys
for r in ['rule','shared','three']:
    for thin in [0,1]:
        env['run'](r,thin,min(int(sys.argv[1]),1000 if thin else 2000))
