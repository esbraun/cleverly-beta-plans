import sys,shutil,subprocess,os,pathlib,concurrent.futures as cf
import os
R=os.getcwd(); S="src/cleverly/"
M={
"score_any":(S+"estimators/tmle.py","if members and all(key in withheld for key in members):","if members and any(key in withheld for key in members):"),
"score_never":(S+"estimators/tmle.py","if members and all(key in withheld for key in members):","if False:"),
"score_corr":(S+"estimators/tmle.py",'if row.kind == "correction" and any(name.endswith(f"[{label}]") for label in labels):','if False:'),
"score_cells_level":(S+"estimators/tmle.py","        targeted_rows(data, result.intermediate_value),\n        weights=data.weights,\n    )\n    labels","        data.observed,\n        weights=data.weights,\n    )\n    labels"),
"toc_below":(S+"targeting_curves.py","or constant(share < 1):","or False:"),
"group":(S+"targeting_curves.py",'if constant(weights[("group_effect", edge)][layout.block_of_row] > 0):','if False:'),
"trial_refit":(S+"estimators/atmle_result.py","        original,\n        inference=_trial_status(data),","        original,"),
"iptw_regime":(S+"estimators/iptw.py","constant = any(cells & reads[code] for code in owners)","constant = bool(cells)"),
"msm_reads":(S+"longitudinal/estimator.py","if any(constant) and np.any(reads[:, column] & constant):","if any(constant):"),
"warn":(S+"longitudinal/estimator.py","if constant_nodes(fit) or constant_last_outcome(data, fit)","if constant_nodes(fit)"),
"ctmle_level":(S+"estimators/ctmle.py","                fold_transfer=fold_transfer,\n                intermediate_value=intermediate_value,","                fold_transfer=fold_transfer,"),
"inherit":(S+"estimators/tmle.py",'data.family == "binomial"\n                                and not coefficient','not coefficient'),
}
def run(k):
    f,a,b=M[k]; d=f"/tmp/mut_{k}"; shutil.rmtree(d,ignore_errors=True); os.makedirs(d); subprocess.run(f"cd {R} && tar cf - --exclude=__pycache__ --exclude=tests/canonical src tests pyproject.toml | tar xf - -C {d}",shell=True,check=True)
    p=pathlib.Path(d,f); t=p.read_text(); assert t.count(a)==1,(k,t.count(a)); p.write_text(t.replace(a,b))
    e=dict(os.environ,PYTHONPATH=d+"/src",OMP_NUM_THREADS="1")
    w=subprocess.run([R+"/.venv/bin/python","-c","import cleverly;print(cleverly.__file__)"],env=e,cwd=d,capture_output=True,text=True).stdout
    assert d in w,w
    r=subprocess.run([R+"/.venv/bin/python","-m","pytest","-q","-x","-p","no:randomly","tests/unit/test_constant_arm_any_outcome.py"],env=e,cwd=d,capture_output=True,text=True); o=r.stdout or r.stderr
    shutil.rmtree(d); return k,[l for l in o.splitlines() if l.startswith("FAILED")][:1] or o.splitlines()[-1:]
with cf.ThreadPoolExecutor(4) as ex:
    for k,o in ex.map(run,[k for k in M if k in sys.argv[1:]]): print(k,"->",o,flush=True)
