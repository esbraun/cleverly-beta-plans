exec(open("scratch/laws.py").read().split("def run")[0])
from types import ModuleType
d=Path('plans/rows/X413/evidence')
sys.path.extend([str(d/'groups'),str(d/'rev2')])
for k in ['reach','rule2']:
 sys.modules[k]=ModuleType(k)
 sys.modules[k].scan=scan
sys.modules['rule2'].limit_bias=limit_bias
sys.modules['rule2'].half_followers=half_followers
import sim2
for k in list(sim2.ALL)[:7]:
 c,_,u,b,_,S=np.array([sim2.one((k,i,2001))[1:] for i in range(500)]).T
 print(k,flush=True)
 for h in [np.isfinite(c),S==1,u<=1,(u<=1)&(b<=.65)]:
    z=c[h&np.isfinite(c)]
    print(len(z),round(z.mean(),4),round(z.std()/np.sqrt(len(z)),4),flush=True)
