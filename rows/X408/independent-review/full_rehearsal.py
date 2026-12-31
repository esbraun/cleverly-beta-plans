import sys,os,subprocess,uuid,threading
from pathlib import Path
R=Path("/tmp/h/ws"); H=R/"plans/rows/X408/evidence/harness"; sys.path.insert(0,str(H))
from schedule import write
F=R/sys.argv[1]; F.mkdir(); nonce=uuid.uuid4().hex; os.chdir(R)
def go(tag,script,args,tree="tmle"):
    env=dict(os.environ,BIG="1",PYTHONPATH=f"{R/tree/'src'}:{R/tree}")
    with open(F/f"{tag}.log","x") as l: rc=subprocess.run([sys.executable,str(H/script),"dev",*map(str,args)],env=env,stdout=l,stderr=subprocess.STDOUT).returncode
    write(F/f"{tag}.exit",[nonce,rc]); print(tag,rc,flush=True)
def shard(m,p):
    for r in ("main1","main2","build"): go(f"{m}-{p}-{r}","worker.py",(m,p,r,F,nonce),"tmle" if r=="build" else "base")
    go(f"{m}-{p}-comparison","comparator.py",(m,p,F,nonce))
def a():
    for n in (100,600,2000): go(f"A-{n}","closed.py",(n,F))
    shard("hazard",0); shard("hazard",1)
T=[threading.Thread(target=shard,args=("iterated_mean",p)) for p in(0,1)]+([threading.Thread(target=a)] if len(sys.argv)>2 else [])
[t.start() for t in T]; [t.join() for t in T]
