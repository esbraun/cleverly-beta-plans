import subprocess,sys,shutil,os,pathlib
from concurrent.futures import ThreadPoolExecutor
R="/home/user/cleverly-tmle"; L="src/cleverly/longitudinal/"; I="src/cleverly/inference/"
M={
"later_after_mass":(L+"_prefix.py","        error += mass * later\n    omitted","        error += mass * (later - _size(residual, w / bounded, observed, product, bounded))\n    omitted"),
"dead_successor":(L+"_prefix.py","np.where(_dead_at(data, s)[:, None], 0.0, successor)","successor"),
"r_on_o":(L+"blip.py","ratio[keep] * extra[keep])","extra[keep])"),
"slot0":(L+"blip.py","values = slots[block // len(node.contrasts)]","values = slots[0]"),
"level0":(L+"blip.py","node.contrasts[block % len(node.contrasts)]","node.contrasts[0]"),
"denominator":(L+"blip.py","                    denominator=data.n,\n","                    denominator=None,\n"),
"centring":(L+"estimator.py","    mass = data.weights if data.is_weighted and data.cluster is not None else None\n    if data.n < 2","    mass = None\n    if data.n < 2"),
"derived_corrected":(I+"results.py","        fields.update(first_order_curve=curve, omission_centring=centring)","        fields.update(first_order_curve=curve, omission_centring=centring)\n        curve = sum(s * i.reported_slope * np.asarray(i.influence_curve) for s, i in zip(slopes, inputs, strict=True))"),
"support_shared":(L+"estimator.py","term_status if term_status == TRUNCATED_CUMULATIVE_STATUS else inference,\n","inference,\n"),
"blip_support":(L+"blip.py","support = support_for(classification, own, df)","support = support_for(classification, status, df)"),
"replay_off":(L+"estimator.py","            else (result.scaler, recipe.plans, draw.mechanism, bounds, recipe.prefix_pair),","            else (result.scaler, recipe.plans, draw.mechanism, result.config.g_bounds, recipe.prefix_pair),"),
"inner_Z":(L+"_omission.py","error += np.mean(moved * abs(baseline[:, i])) + ","error += "),
"decided":(I+"results.py","    if status == TRUNCATED_CUMULATIVE_STATUS and any(","    if False and any("),
"H_strict":(L+"estimator.py","        return _Omission(omitted, ratio, error, reach)\n\n\ndef _coefficient_status","        return _Omission(omitted, ratio, error, reach * 1.0001)\n\n\ndef _coefficient_status"),
}
T=["tests/unit/test_coefficient_bound.py","-k","changed_bound or hazard_replay or cluster_reference or every_horizon"]
def run(k):
    f,a,b=M[k]; d=f"/tmp/mut/{k}"; shutil.rmtree(d,ignore_errors=True); subprocess.run(f"mkdir -p {d} && cd {R} && tar c --exclude=__pycache__ --exclude=tests/canonical src tests pyproject.toml | tar x -C {d} && ln -s {R}/tests/canonical {d}/tests/canonical",shell=True,check=True)
    p=pathlib.Path(d)/f; s=p.read_text(); assert s.count(a)==1,(k,s.count(a)); p.write_text(s.replace(a,b))
    e=dict(os.environ,PYTHONPATH=d+"/src",PYTHONDONTWRITEBYTECODE="1",OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
    o=subprocess.run([R+"/.venv/bin/python","-c",f"import cleverly;assert cleverly.__file__.startswith('{d}')"],env=e,cwd=R); assert not o.returncode
    r=subprocess.run([R+"/.venv/bin/pytest","-q","-x","-p","no:cacheprovider","--disable-warnings","--tb=line",*T],env=e,cwd=d,capture_output=True,text=True)
    shutil.rmtree(d); return k,[l for l in r.stdout.splitlines() if "FAILED" in l or "passed" in l or "failed" in l or "rror" in l][-3:] + [r.stdout[-300:] + r.stderr[-300:]]*(r.returncode not in (0,1))
ks=sys.argv[1:] or list(M)
with ThreadPoolExecutor(4) as x:
    for r in x.map(run,ks): print(*r,flush=True)
