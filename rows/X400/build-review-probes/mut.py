import subprocess,os
root="mut/"; e="src/cleverly/estimators/"
T="tests/unit/"
M=[("rmtl difference unchecked","src/cleverly/survival/result.py","""                for cause in labels:
                    yield (
                        restricted_name(head, pair""","""                for cause in ():
                    yield (
                        restricted_name(head, pair""",T+"test_parameter_owners.py -k exact"),
("mediation: static check skipped","src/cleverly/estimators/mediation.py",'("AC", a, c), ("CC", c, c)','("AC", a, c)',T+"test_parameter_owners.py -k 'static or incremental'")]
env={**os.environ,"PYTHONPATH":root+"src:"+root,"PYTHONDONTWRITEBYTECODE":"1","OMP_NUM_THREADS":"1"}
import sys
for i,(n,f,a,b,t) in enumerate(M):
    s=open(root+f).read(); assert s.count(a)==1,(n,s.count(a)); open(root+f,"w").write(s.replace(a,b))
    try: o=subprocess.run(f"python -m pytest -q -p no:cacheprovider {t}",shell=True,cwd=root,env=env,capture_output=True,text=True,timeout=100).stdout
    finally: open(root+f,"w").write(s)
    print(n,"|",o.strip().splitlines()[-1],flush=True)
