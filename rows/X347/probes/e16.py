# IndexError without the prototype's env, static control for the same refusal, and tv bound with a static arm
from e import *
g=np.random.default_rng(5); n=800; w=g.integers(0,2,n); a=g.integers(0,2,n); f=a==w
os.environ["X347"]="off"
for lab,regs,full in (("rule",{"rule":rule,"ctl":0},f),("static",{"trt":1,"ctl":0},a==1)):
    c=panel(g,n,[np.where(full,1.,.2),np.full(n,.2)]); d=pd.DataFrame(dict(W=w,A=a,Y1=(c[:,0]>0)*1,Y2=(c[:,1]>0)*1))
    for hz in (True,False):
        try: mk(regs,"ctl",[2],hz).fit(d,outcome=["Y1","Y2"],treatment="A",baseline=["W"]); print(lab,hz,"fits")
        except Exception as e: print(lab,hz,type(e).__name__,str(e)[:260])
# neighbour shift beside an excluded target, more seeds
sh=[]
for s in range(30):
    g=np.random.default_rng(100+s); n=600; w=g.integers(0,2,n); a=g.integers(0,2,n); f=a==w
    c=panel(g,n,[np.where(f,0,.05),np.where(f,0,.05)]); d=pd.DataFrame(dict(W=w,A=a,Y1=(c[:,0]>0)*1,Y2=(c[:,1]>0)*1)); b={1:(.002,.5),2:(.002,.5)}
    os.environ["X347"]="drop"
    r=[mk(R,"ctl",[2],node_bounds=b).fit(d,outcome=["Y1","Y2"],treatment="A",baseline=["W"]) for R in ({"rule":rule,"ctl":0},{"ctl":0})]
    e=[x.estimates["risk_regimen[ctl @ t=2]"] for x in r]; sh.append(((e[0].psi-e[1].psi)/e[1].std_error,e[0].inference,all(x.hazard.converged for x in r[0].fits.values())))
v=np.array([x[0] for x in sh]); print("shift/se mean %.3f max %.3f min %.3f"%(v.mean(),v.max(),v.min()),{x[1:] for x in sh})
