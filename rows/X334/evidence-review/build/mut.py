import subprocess,sys,shutil,os,pathlib
R="/path/to/cleverly-tmle"; H="src/cleverly/inference/_hidden.py"; I="src/cleverly/inference/influence.py"; T="src/cleverly/estimators/tmle.py"; L="src/cleverly/longitudinal/estimator.py"
M={
1:(H,"        1.0, np.divide(combined**2, squares, out=np.ones_like(share), where=squares > 0)\n","        1.0, np.ones_like(share)\n"),
2:(H,"reach = max(reach, _reach(mass[use] / raw, mass[use], y[use], alpha))","pass"),
3:(H,"    return max(\n        _reach(weight, mass, y, alpha),\n","    return max(\n        _reach(weight, mass, y, alpha),0.0) if True else max(\n"),
4:(H,"float(np.sqrt(parts).sum() ** 2)","float(parts.sum())"),
5:(I,"MOVER_MAX_CORRELATION: Final = 0.3","MOVER_MAX_CORRELATION: Final = 0.9"),
6:(I,"            if one.shared(zero):\n                return None\n",""),
7:(I,"        elif one.identical(zero):\n            reason = (","        elif False:\n            reason = ("),
8:(T,"nuisance.outcome.arms.get(a, nuisance.outcome.observed) for a in levels","nuisance.outcome.observed for a in levels"),
9:(H,"denom = trials.bounded[level][:, :t] * before","denom = trials.bounded[level][:, :t]"),
10:(H,"return chance / self.fold_scale[:, None]","return chance"),
11:(H,"                        np.abs(weight[use]),","                        weight[use],"),
12:(T,"        bounded = variance.mean if index is None else variance.mean[index]\n","        bounded = nuisance.propensity.bounded(bounds) if index is None else nuisance.propensity.bounded(bounds)[index]\n"),
13:(H,"if omitted or node.continuous or k + 1 < len(p.nodes)","if node.continuous or k + 1 < len(p.nodes)"),
14:(I,"max(0.0, bound - existing)","bound"),
15:(L,"np.broadcast_to(step.initial[:, None], shape) if initial is None else initial","np.broadcast_to(step.initial[:, None], shape)"),
16:(H,"                        weight, residual, out","                        weight, residual, out"),
}
n=int(sys.argv[1]); f,a,b=M[n]; d=f"/tmp/x334-m/c{n}"
if not os.path.exists(d):
    os.makedirs(d+"/tests"); shutil.copytree(R+"/src",d+"/src",ignore=shutil.ignore_patterns("__pycache__"))
    for x in os.listdir(R+"/tests"):
        s=f"{R}/tests/{x}"
        if x in("unit",): shutil.copytree(s,d+"/tests/unit",ignore=shutil.ignore_patterns("__pycache__"))
        elif os.path.isfile(s): shutil.copy(s,f"{d}/tests/{x}")
        elif x!="__pycache__": os.symlink(s,f"{d}/tests/{x}")
    for x in os.listdir(R):
        if os.path.isfile(f"{R}/{x}"): shutil.copy(f"{R}/{x}",f"{d}/{x}")
        elif x not in("src","tests",".git"): os.symlink(f"{R}/{x}",f"{d}/{x}")
p=pathlib.Path(d)/f; s=p.read_text(); assert s.count(a)>=1,(n,s.count(a)); p.write_text(s.replace(a,b))
F="riesz_hidden_variance fold_average_record separable_contrast_variance correlated_contrast_interval".split()
r=subprocess.run(["python","-m","pytest","-q","--maxfail=2","-p","no:cacheprovider","--disable-warnings",*[f"tests/unit/test_{x}.py" for x in F]],cwd=d,env={**os.environ,"PYTHONPATH":d+"/src","OMP_NUM_THREADS":"1"},capture_output=True,text=True)
print(n,[x[:130] for x in r.stdout.splitlines() if x.startswith(("FAILED","ERROR"))],(r.stdout.splitlines() or [r.stderr[-400:]])[-1][:200],flush=True)
shutil.rmtree(d)
