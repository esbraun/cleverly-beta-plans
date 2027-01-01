import screen as s
import numpy as np

d,truth,p=s.sample("cn",7422937180000+10000*(1+s.designs.index("cn"))+25)
w,keys=s.inputs("cn",d,p)
original=s.solve_bounded_mechanism
for tol in [1e-12,1e-14]:
    trace=[]
    def record(i,g,h,w,bounds):
        out=original(i,g,h,w,bounds=bounds,tol=tol)
        trace.append((abs((i-g)@h[:,0])/len(i),abs(h).mean(),
                      abs(out.propensity-g).max()))
        return out
    s.solve_bounded_mechanism=record
    print(tol,s.fit(d,w,keys,True)[:4],trace[-1],np.max(np.array(trace[-20:])[:,2]))
