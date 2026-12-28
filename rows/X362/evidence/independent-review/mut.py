import shutil,subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
S="/home/user/x362"; R="longitudinal/regimen.py"; Q="longitudinal/sequential.py"; D="longitudinal/sdr.py"; P="longitudinal/policy_variance.py"
MU={
"M0 none":[],
"M1 stitched policy = fold 1's":[(R,"        policy[t] = density\n","        policy[t] = first.policy[t]\n")],
"M2 stitched level maps = fold 1's":[(R,"assignments[t] = _stitched_maps(fold_plans, owner, t)","pass")],
"M3 maps: codes of fold 1, own probability":[(R,"codes[rows] = levels[rows]","codes[rows] = (maps[0][min(j,len(maps[0])-1)][1])[rows]")],
"M4 maps: probability of fold 1, own codes":[(R,"probability[rows] = mass","probability[rows] = maps[0][min(j,len(maps[0])-1)][0]")],
"M5 drop branches past fold 1's count":[(R,"for j in range(max(len(branches) for branches in maps if branches is not None)):","for j in range(len(maps[0])):")],
"M6 stitched values = fold 1's":[(R,"        values=values,\n        point_mass_nodes","        point_mass_nodes")],
"M7 point-mass nodes = fold 1's":[(R,"point_mass_nodes=tuple(collapsed)","point_mass_nodes=first.point_mass_nodes")],
"M8 targets: only fold 1's branches":[(R,"for index in range(weights.shape[1]):","for index in range(len(branches)):")],
"M9 targets: all of fold 1's doses":[(R,"own = plan.carry_targets(time)\n                assert own is not None\n                column","own = first.carry_targets(time)\n                assert own is not None\n                column")],
"M10 classifier: fold 1's probabilities":[(Q,"by_fold.append(pairs(source, own))","by_fold.append(tuple((p, t) for (p, _), t in zip(_node_branches(plan.fold_plans[0], time), own)))")],
"M11 mixed classifier: fold 1's probabilities":[(Q,"by_fold = [stacked(source) for source in plan.fold_plans]","by_fold = [tuple((p, d) for (p, _), (_, d) in zip(stacked(plan.fold_plans[0]), stacked(source))) for source in plan.fold_plans]")],
"M12 carry over the stitched branch count":[(Q,"carry_levels = range(carry.policy_at(time).shape[1])","carry_levels = levels")],
"M13 SDR merge at fold 1's width":[(D,"by_arm = blank(max(block.shape[1] for block in blocks if block is not None))","by_arm = blank(template.by_arm.shape[1])")],
"M14 SDR merge leaves absent branches blank":[(D,"if width < by_arm.shape[1]:","if False:")],
"M15 identification check without the reshape":[(Q,"induced = induced + np.asarray(probability).reshape(\n                            -1, 1\n                        ) * induced_probabilities(level_map, filled)","induced = induced + probability * induced_probabilities(level_map, filled)")],
"M16 variance law without the reshape":[(P,"np.asarray(probability).reshape(-1, 1) * induced","probability * induced")],
"M17 collapsed fold not expanded to its rule":[(R,"density[rows, plan.arm(time)[rows].astype(int)] = 1.0","density[rows, 0] = 0.0")],
"M18 all-collapsed values = fold 1's":[(R,"                    values[rows, t] = plan.arm(time)[rows]\n","                    pass\n")],
}
def go(i):
    nm=list(MU)[i]; d=f"/tmp/mut/{i}"; os.makedirs(d); subprocess.run(f"cp -r {S}/src {S}/pyproject.toml {d}/ && mkdir -p {d}/tests/unit && cp {S}/tests/*.py {d}/tests/ && cp {S}/tests/unit/*.py {d}/tests/unit/ && for x in {S}/tests/*; do b=$(basename $x); [ -e {d}/tests/$b ] || ln -s $x {d}/tests/$b; done",shell=True,check=True)
    for f,a,b in MU[nm]:
        p=f"{d}/src/cleverly/{f}"; s=open(p).read(); assert s.count(a)==1,(nm,s.count(a)); open(p,"w").write(s.replace(a,b))
    env=dict(os.environ,PYTHONPATH=d+"/src",OMP_NUM_THREADS="1",PYTHONDONTWRITEBYTECODE="1")
    o=subprocess.run([S+"/.venv/bin/python","-m","pytest","-q","-p","no:cacheprovider","-k","categorical_fold or dose_fold","tests/unit/test_fitted_policy.py"],cwd=d,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True).stdout
    F={}
    for l in o.splitlines():
        if l.startswith("FAILED"): k=l.split("::")[1].split("[")[0].split(" ")[0]; F[k]=F.get(k,0)+1
    shutil.rmtree(d); return nm,(o.strip().splitlines() or ["EMPTY"])[-1],F
shutil.rmtree("/tmp/mut",ignore_errors=True)
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(go,range(len(MU))): print(*r,sep=" | ",flush=True)
