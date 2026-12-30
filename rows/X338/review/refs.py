"""Small-bound reference of C1 (S1) and C4 (never), fresh seeds."""
import sys,os; sys.path[:0]=["/tmp/rv"]
from lib import *
import time
W=sys.argv[1]; A={"C1":["strat","l","1",".08","-.15",".8","16000"],"C4":["dummy","l","1",".12",".4","0","6000"]}[W]; key={"C1":"S1","C4":"never"}[W]; NN=int(A[-1])
sys.argv=["x","-",*A,"1","3389","1"]; exec(open("/home/user/cleverly-beta-plans/rows/X338/evidence/msmr.py").read().split("\ndef one(s)")[0])
def one(s):
    warnings.simplefilter("ignore"); e=fit(law(NN,np.random.default_rng([90212,s])),"1e-6").estimates[f"msm_regimen[{key}]"]; lo,hi=e.plugin_interval; return lo<=TR[key]<=hi,e.psi,e.plugin_std_error
if __name__=="__main__":
    t0=time.time(); Z=[]; s=0
    with ProcessPoolExecutor(2) as ex:
        while time.time()-t0<230: Z+=list(ex.map(one,range(s,s+20))); s+=20
    R=np.array(Z,float); print(W,key,"n",len(R),"hits",int(R[:,0].sum()),"cov",R[:,0].mean().round(3),"SE/SD",(R[:,2].mean()/R[:,1].std()).round(3),"bias/SD",((R[:,1].mean()-TR[key])/R[:,1].std()).round(3))
