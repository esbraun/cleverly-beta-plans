import subprocess
I="src/cleverly/inference/influence.py"; L="src/cleverly/estimators/_arm_leverage.py"; H="src/cleverly/inference/_hidden.py"
M=[("none",I,"",""),
("skip arm correction",L,"if not per_draw or not supplies_inference(estimate.inference):","if not per_draw or estimate._level_source is not None or not supplies_inference(estimate.inference):"),
("drop cross term",I,"added = extra * (2 * math.sqrt(self.variance) + extra)","added = extra * extra"),
("refuse sparse label",I,"self.inference not in (a.inference, SPARSE_ARM_STATUS)","self.inference != a.inference"),
("keep corrected variance as input",I,"            variance=self._level_source.variance,\n            leverage=None,\n",""),
("first visit weight dropped",H,"w[live] * carried[live] * policy[live, level]","w[live] * policy[live, level]")]
for n,p,a,b in M:
    s=open(p).read(); assert a=="" or s.count(a)==1,(n,s.count(a))
    try:
        if a: open(p,"w").write(s.replace(a,b))
        r=subprocess.run("OMP_NUM_THREADS=1 .venv/bin/python -m pytest -q -n 4 -p no:cacheprovider tests/unit/test_level_mean.py tests/unit/test_level_means_design.py 2>&1 | grep -E '^FAILED|passed'",shell=True,capture_output=True,text=True).stdout
    finally: open(p,"w").write(s)
    print("==",n); print(r)
