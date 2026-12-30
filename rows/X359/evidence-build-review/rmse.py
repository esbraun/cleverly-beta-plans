import sys,numpy as np; sys.path.insert(0,"/home/user/runs/rev"); from own import *
import cleverly
if sys.argv[6:]==["v"]:
    import variant; variant.on()
law,n,a,z=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); tag=sys.argv[5]; R=[]
for s in range(a,z):
    f=draw(law,n,s); row=[]
    for g in [("Q","g"),("Q",),()]:
        r=lib(f,"estimated",guard=g); fl=r.fluctuations["effect_modification"]; conv=fl.reduction.converged if fl.reduction is not None else True
        m=fl.mechanism; g0=np.asarray(r.nuisance.propensity.arm(1.)); mv=0. if m is None else abs(np.clip(m.propensity,.02,.98)-np.clip(g0,.02,.98)).max()
        row+=[e.psi for e in r.estimates.values()]+[e.plugin_std_error for e in r.estimates.values()]+[conv,mv]
    R.append(row)
np.save(f"/home/user/runs/rev/rmse-{tag}-{law}-{n}-{a}.npy",np.array(R,float)); print(cleverly.__file__,law,n,len(R))
