import sys,pickle; from routes import *; import numpy as np
out=[]
for i in range(12):
    g=np.random.default_rng([408997,i]); d=law([408997,i],p=(.5,1.)); d["wt"]=g.uniform(.5,2,len(d))
    r=seeded(d,"hazard",weights="wt"); out+= [(e.psi,e.plugin_std_error,e.influence_curve.tobytes()) for e in r.estimates.values()]
pickle.dump(out,open(sys.argv[1],"wb"))
