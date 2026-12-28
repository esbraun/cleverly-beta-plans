"""M4: the report's rounding case, exact numbers. M2: the same law in the rule of proto4 and proto5. M1/M2 fits are in laws5.py."""
import os,sys; sys.path.insert(0,'/tmp/x353'); import numpy as np
import proto5 as A
u=np.arange(300); w=np.r_[np.full(1,1e12),np.full(3,100.),np.full(296,10.)]; has=np.r_[False,np.ones(299,bool)]; mass=np.r_[1e-4,np.full(3,.05),np.full(296,.0005)]
r5=A.reach(w,mass,u,has,.05); src=open('/tmp/x353/proto4.py').read(); i=src.index("def reach"); j=src.index("def boundary_loadings"); g={"np":np,"CUTS":True,"BAND":0.}; exec(src[i:j],g)
print("reach, own rounding",round(r5,4),"relative rounding",round(g["reach"](w,mass,u,has,.05),4)); print("nine digits",A.digits(np.array([123456789.4,123456789.6,1e-7*1.000000001,1e-7])))
