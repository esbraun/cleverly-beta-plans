from dataclasses import replace
import numpy as np
import cleverly.estimators.iptw as ip
raw=ip.solve_bounded_mechanism

def norm(a,g,h,w,*,bounds):
    s=ip.score_scale(h,w,np.ones(len(a),bool))/np.mean(w)
    d=np.where(s>0,s,1.)
    z=raw(a,g,h/d,w,bounds=bounds)
    return replace(z,epsilon=z.epsilon/d)

if __name__=="__main__":
    import runpy
    ip.solve_bounded_mechanism=norm
    runpy.run_module("check",run_name="__main__")
