import sys,os,shutil,subprocess
M={
"strict_later":("inference/_incidence.py","v.horizon >= time]","v.horizon > time or v.horizon == v.path.horizon]"),
"width_full_only":("inference/_incidence.py","            width += high - low\n","            width += (high - low) if path.full else 0.0\n"),
"no_survivor_score":("inference/_incidence.py","[0.0] if path.survivor else []","[]"),
"no_tie":("inference/_incidence.py","abs(score) <= _TIE * fsum(map(abs, values))","score == 0"),
"no_zero":("inference/_incidence.py","            zero\n            and","            False\n            and"),
"one_sided":("inference/_incidence.py","max(gap, low, -high)","max(gap, low)"),
"keep_exempt":("inference/_incidence.py","    if not missing:","    if True:"),
"weights":("longitudinal/estimator.py","(node.clever != 0) & (data.weights > 0) &","(node.clever != 0) &"),
"exempt_dynamic":("longitudinal/estimator.py","fit.hazard_clever is None or not isinstance(fit.regimen, Regimen)","fit.hazard_clever is None"),
"exempt_any_cell":("longitudinal/estimator.py","bool(covered[terminal].all())","bool(covered[terminal].any())"),
"link_slope":("longitudinal/estimator.py",'    if model.link == "identity":\n        scale','    if True:\n        scale'),
"net_leaf":("longitudinal/estimator.py","(u[u > 0].sum(dtype=float), u[u < 0].sum(dtype=float))","(float(u.sum()),)"),
"no_refit_hook":("longitudinal/estimator.py","    reported = _with_incidence(result.data, reported, msm_fits)\n",""),
"no_transform":("inference/results.py","        _incidence=estimate._incidence,\n        _inherited","        _inherited"),
"ate_sign":("longitudinal/estimator.py","1.0 if k == 0 else -1.0","1.0"),
"first_time":("longitudinal/estimator.py","horizon = max(f.horizon","horizon = min(f.horizon"),
}
name=sys.argv[1]; d=f"/tmp/h/mut/{name}"; shutil.rmtree(d,ignore_errors=True); shutil.copytree("/home/user/cleverly-tmle/src",d+"/src",ignore=shutil.ignore_patterns("__pycache__"))
T="/home/user/cleverly-tmle/"
os.makedirs(d+"/tests/unit"); shutil.copy(T+"pyproject.toml",d)
for x in os.listdir(T+"tests"):
    if x.endswith(".py"): shutil.copy(T+"tests/"+x,d+"/tests/"+x)
    elif x not in("unit","__pycache__"): os.symlink(T+"tests/"+x,d+"/tests/"+x)
for x in ("__init__.py","conftest.py","test_longitudinal_incidence_total.py"):
    if os.path.exists(T+"tests/unit/"+x): shutil.copy(T+"tests/unit/"+x,d+"/tests/unit/"+x)
f,a,b=M[name] if name!="none" else ("inference/_incidence.py","_TIE","_TIE"); p=f"{d}/src/cleverly/{f}"; s=open(p).read(); assert s.count(a)>=1,(name,s.count(a)); open(p,"w").write(s.replace(a,b))
r=subprocess.run(["/tmp/v/bin/python","-m","pytest","-q","-x","-p","no:cacheprovider","-W","ignore","tests/unit/test_longitudinal_incidence_total.py"],cwd=d,env=dict(os.environ,PYTHONPATH=d+"/src",OMP_NUM_THREADS="1",PYTHONDONTWRITEBYTECODE="1"),capture_output=True,text=True)
t=[l for l in r.stdout.splitlines() if l.startswith(("FAILED","ERROR"))][:1]
print(name,"n",s.count(a),"CAUGHT" if r.returncode==1 else "SURVIVED rc%d"%r.returncode,t,(r.stdout+r.stderr).splitlines()[-1][:300],flush=True); shutil.rmtree(d)
