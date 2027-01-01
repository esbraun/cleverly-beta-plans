import subprocess,sys,os,statistics as s
R=sys.argv[1]; ps=[subprocess.Popen([sys.executable,R],env=dict(os.environ,PYTHONPATH=f"{r}/src:{r}"),stdin=-1,stdout=-1,text=True,bufsize=1) for r in sys.argv[2:]]
for p in ps: assert p.stdout.readline().strip()=="ready"
rows=[[],[]]
for _ in range(3):
    for i in (0,1,1,0):
        ps[i].stdin.write("x\n"); ps[i].stdin.flush(); rows[i].append(list(map(float,ps[i].stdout.readline().split())))
for p in ps: p.stdin.close(); p.wait()
m=[[s.median(c) for c in zip(*r)] for r in rows]; print("rows 300 3000 20000\nmain ",m[0],"\nbuild",m[1],"\nadded",[round(b-a,1) for a,b in zip(*m)])
