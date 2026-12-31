"""Fit table-parent and build rows separately. Use the three unchanged parent blobs.
Run with main1, main2, then build. Only the dev schedule is reachable.
"""
import sys, importlib.util, ast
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
for method,part,i in [('iterated_mean',0,39),('iterated_mean',1,50),('hazard',0,0),('iterated_mean',0,0),
                      ('iterated_mean',0,50),('iterated_mean',1,39),('iterated_mean',0,3),
                      ('hazard',0,3),('hazard',0,1)]:
    assert i in index_list(method,'dev')
    w.method=method
    w.np.random.seed(88002)
    control=method=='iterated_mean' and part==i==0
    if control:before=w.manifest()
    d,m=w.sample(b_seed('dev',part,i),method)
    row=dict(index=i,nonce='test',part=part,method=method,run=role,input=m,
             causes=w.fit(d.copy(),m,False),any=w.fit(d.copy(),m,True))
    data=dump(row)
    if control:
        case=out/'controls'
        case.mkdir(exist_ok=True)
        def emit(file,value):
            text=dump(value)+'\n'
            assert len(text.encode())<1000000
            (case/file).write_text(text,encoding='utf8',newline='\n')
        emit(f'iterated_mean-0-{role}.json',dict(before=before,after=w.manifest()))
        emit(f'iterated_mean-0-{role}.jsonl',row)
        if role=='build':emit('request.json',dict(mode='dev',nonce='test'))
    print(role,method,part,i,len(data),[(k,f['off']['se']) for k,f in row['causes']['functions'].items() if f['off']['se']<1e-15],flush=True)
    for j in range(0,len(data),800000):
        (out/f'{method}-{part}-{i}-{role}.{j//800000}.txt').write_text(data[j:j+800000],encoding='utf8',newline='\n')
