"""One visit. One unit carries half the mass and has event probability .5.
The other 99 all fail. Causes balanced in those 99 to within one."""
import numpy as np
w=np.r_[99,np.ones(99)]
p=np.r_[.5,np.ones(99)]
truth=w@p/w.sum()
print("truth",truth,"full probability",p.prod(),"lower pooled",.025**(1/len(p)),
      "oracle normal lower",1-1.959964*np.sqrt((w**2)@(p*(1-p)))/w.sum())
assert truth<.025**(1/len(p))
