import subprocess,sys,os,shutil,concurrent.futures as cf
R='/home/user/cleverly-tmle'; I='src/cleverly/inference/influence.py'; L='src/cleverly/longitudinal/estimator.py'; Q='src/cleverly/inference/results.py'
M={
'transform_flag':(Q,'_inherited_flag=_DERIVED_REASON if estimate._flag else "",','_inherited_flag="",'),
'smooth_flag':(Q,'_inherited_flag=_DERIVED_REASON if any(item._flag for item in inputs) else "",','_inherited_flag="",'),
'median_any':(I,'np.median([part._hidden_factor for part in parts])','max(part._hidden_factor for part in parts)'),
'engine_band':(L,'                    targets=(targets.get(name) for name in estimates),\n                ),\n                estimates.values(),','                    targets=(targets.get(name) for name in estimates),\n                ),\n                (),'),
'boot_band':(L,'                banded.values(),\n','                (),\n'),
'restricted_reported':(L,'                reported_inputs=(self.estimates[key] for key in weights),\n',''),
'reported_level':(I,'math.sqrt(1.0 + self._hidden / self.variance)','math.sqrt(1.0 + self._hidden / max(self.variance, 1e-300) * 1.02)'),
'carry_flag':(I,'found[name] = replace(estimate, support=own.support._ordinary)','found[name] = replace(estimate, support=own.support._ordinary, _inherited_flag=own._flag)'),
}
def run(n):
    f,a,b=M[n]; t=f'/tmp/mut/{n}'; shutil.rmtree(t,ignore_errors=True); os.makedirs('/tmp/mut/tmp',exist_ok=True)
    os.makedirs(t,exist_ok=True);shutil.copytree(f'{R}/src',f'{t}/src');subprocess.run(f"tar -C {R} --exclude=tests/canonical -cf - tests pyproject.toml | tar -C {t} -xf - && ln -s {R}/tests/canonical {t}/tests/canonical",shell=True,check=True)
    s=open(f'{t}/{f}').read(); assert s.count(a)==1,(n,s.count(a)); open(f'{t}/{f}','w').write(s.replace(a,b))
    e=dict(os.environ,PYTHONPATH=f'{t}/src:{t}',OMP_NUM_THREADS='1')
    r=subprocess.run([sys.executable,'-c',f"import sys;sys.path[:0]=['{t}/src'];import cleverly;print(cleverly.__file__);import pytest;sys.exit(pytest.main(['-q','-p','no:cacheprovider','-p','no:randomly','--basetemp=/tmp/mut/tmp_{n}','tests/unit/test_hidden_flag.py','tests/unit/test_hidden_variance_refits.py','tests/unit/test_riesz_hidden_variance.py']))"],cwd=t,env=e,capture_output=True,text=True)
    o=(r.stdout+r.stderr+f'rc {r.returncode}').splitlines(); return n,o[0],[x[:140] for x in o if x.startswith('FAILED')],o[-2:]
with cf.ThreadPoolExecutor(4) as p:
    for x in p.map(run,list(M)[:int(sys.argv[1])]): print(*x,sep='\n   ',flush=True)
