from compare import *
from cleverly.data.replicates import ReplicateDesign
from cleverly.estimators.serialize import dumps,loads
from cleverly.validation.refute import refute
warnings.simplefilter("ignore")

def run(name,fn):
    try: print(name,fn(),flush=True)
    except Exception as e: print(name,type(e).__name__,str(e)[:155],flush=True)
x=frame(2)
x.loc[x.index[x.A==1][:1],"wt"]=1
d=CausalData.from_frame(x,**args())
m=engine(estimands=["ate"])
def boot():
    z=engine(estimands=["ate"],n_bootstrap=20).fit(d).single()
    return z.bootstrap.n_failed
run("failed of 20 bootstrap draws",boot)
run("subset",lambda:len(refute(m.fit(d).single(),tests=["subset"],n_replicates=5,random_state=764321).tests[0].values))
x=frame(2)
x["wt"]=1.0
x["A"]=(np.arange(len(x))%50==0).astype(int)
for j in range(50): x[f"jk{j}"]=np.where(np.arange(len(x))%50==j,0.,50/49)
rw=ReplicateDesign(columns=tuple(f"jk{j}" for j in range(50)),type="JK1")
run("JK1",lambda:engine(estimands=["ate"],replicate_variance="refit").fit(CausalData.from_frame(x,**args(replicates=rw))).single()["ate"].inference)
