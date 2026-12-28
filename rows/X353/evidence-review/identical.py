"""proto4 (x353 probes) against proto5: estimates and standard errors to the last bit on the pilot laws. identical.py old|new"""
import sys,os; which=sys.argv[1]; sys.argv=['x']; import importlib
sys.path[:0]=['/tmp/x353']; m=importlib.import_module(dict(old="proto4",new="proto5")[which]); sys.modules["proto5"]=m
for k,v in dict(KEEP=[],TRIM=False).items():
    if not hasattr(m,k): setattr(m,k,v)
from laws5 import *; import hashlib
h=hashlib.sha256(); c=0
for a in ((61,2000,.5,.6,.15,.3,.004,0,.4),(37,2000,.5,.3,.003,.004,.06,.3,.002),(33,2000,.5,.15,.15,.003,.003,.5,.5)):
    for i in range(20):
        r=fit(a[0]*10000+i,*a[1:]); h.update(np.array([(e.psi,e.std_error) for e in r.estimates.values()]).tobytes()); c+=len(r.estimates)
print(which,c,"estimates",h.hexdigest()[:16])
