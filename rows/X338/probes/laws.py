"""Replay revision 8 laws with the actual library and the diagnostic outside it."""
import sys
argv=sys.argv[:]
from run import ev, save, msm, np

def setup(file,args):
    sys.argv=["x","-",*args.split(),"1","3389","1"]
    src=(ev/file).read_text().split("\ndef one(s)")[0]
    start=src.index("EV=")
    src=src[:start]+"EV=str(ev)+'/'; SRC=sys.path[1]\n"+src[src.index('sys.argv=["x",SRC'): ]
    env=dict(ev=ev,__name__="laws")
    exec(src,env)
    return env

F={"N1":"strat l 1 auto -.15 .8 16000","C1":"strat l 1 .08 -.15 .8 16000",
"C2":"strat l 5 .08 -.15 .8 16000","C3":"strat sdr 5 .08 -.15 .8 16000",
"C4":"dummy l 1 .12 .4 0 6000","C5":"dose l 1 .12 .4 0 6000",
"E1":"dose l 1 .055 .4 0 6000","E0":"dose l 1 .05 .4 0 6000",
"F12":"strat l 1 .08 -.15 .8 12000"}
def fdraw(a,s):
    d=a["law"](a["n"],np.random.default_rng([3389,s]))
    b=a["bound"]
    return msm(a["fit"](d,b),b,a["TR"],a["fit"](d,"1e-6"))

if __name__=="__main__":
    conf={k:setup("msmr.py",v) for k,v in F.items()}
    for s in range(100):
        for k,a in conf.items():
            if s<30 or k not in ("C2","C3","F12","N1"):
                save(k,s,lambda s:fdraw(a,s))
