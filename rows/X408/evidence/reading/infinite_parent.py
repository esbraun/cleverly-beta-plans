"""Fit table-parent and build rows separately. Use the three unchanged parent blobs.
Run with main1, main2, then build. Only the dev schedule is reachable.
"""
import sys, importlib.util, ast, hashlib
from pathlib import Path
role=sys.argv[1]
assert role in ('main1','main2','build')
root=Path.cwd()
out=root/'scratch'
h=root/'plans/rows/X408/evidence/harness'
sys.path[0]=str(h)
if role!='build':
    class Parent:
        def find_spec(self,fullname,path,target=None):
            if fullname in ['cleverly.inference.influence','cleverly.inference.results','cleverly.longitudinal.estimator']:
                return importlib.util.spec_from_file_location(fullname,out/(fullname.split('.')[-1]+'.py'))
            if fullname=='cleverly.inference._incidence':
                raise ModuleNotFoundError(fullname)
    sys.meta_path.insert(0,Parent())
import cleverly
assert Path(cleverly.__file__).resolve().is_relative_to(root/'tmle/src')
from schedule import b_seed,index_list,check_env,dump
check_env()
if role=='build':
    sys.argv=['worker.py','dev','iterated_mean','0',role,'scratch','test']
    import worker as w
else:
    # No base checkout. Use the unmodified definitions with a table-parent import.
    import types
    w=types.ModuleType('base_defs')
    sys.path.append(str(h.parent))
    src=h/'worker.py'
    tree=ast.parse(src.read_text())
    defs=[x for x in tree.body if isinstance(x,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(ast.Module(defs,[]),str(src),'exec'),vars(w))
    w.build=False
    assert all(Path(x.__file__).parent==out for x in [w.R,w.E,sys.modules['cleverly.inference.influence']])
assert hasattr(w.E,'_with_incidence')==w.build
w.method='iterated_mean'
np=w.np

import pandas as pd,traceback
from expected import name
np.random.seed(88002)
W,A,i=np.indices((2,2,25)).reshape(3,-1)
P=(W==0)&(i<10)
Q=(~P)&((A==W)|(i==13))
d=pd.DataFrame(dict(W=W,A=A,P1=P.astype(int),Q1=Q.astype(int),E1=(P|Q).astype(int),wt=1.))
m=dict(n=100,K=1,cs='PQ',static=False,weighted=False,label='rule',
       paths=dict(rule=dict(seen=[['P',1],['Q',1]],full=True,survivor=False,paid=False),
                  ctl=dict(seen=[['P',1],['Q',1]],full=False,survivor=True,paid=False)))
def probe():
    try:w.fit(d.copy(),m,False)
    except AssertionError as err:
        trace=traceback.extract_tb(err.__traceback__)
        print([(x.name,x.lineno) for x in trace])
        assert trace[-1].name=='display' and err.args==(('effective_df',np.inf),)
        tb=err.__traceback__
        while tb.tb_frame.f_code.co_name!='snapshot':tb=tb.tb_next
        e=tb.tb_frame.f_locals['e']
        assert w.df(e.effective_df)=='infinite' and e.small_sample_df==np.inf
        print(e.to_dict())
        assert np.isfinite([e.psi,e.variance,e.plugin_std_error,*e.ci,e.pvalue,*e.influence_curve]).all()
        return
    raise AssertionError('did not reproduce')
probe()
