import sys, time, resource
from cleverly import load
t=time.time(); r=load(sys.argv[1]); print("load s", round(time.time()-t,1), "peak MB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e3)
