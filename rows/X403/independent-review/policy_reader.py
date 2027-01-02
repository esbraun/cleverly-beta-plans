import sys;sys.path.insert(0,sys.argv[1])  # the cleverly-tmle checkout
import warnings;warnings.simplefilter("ignore")
import hashlib
from tests.studies import policy_difference_interval as p
for j in range(4):
    for law in range(2):
        try: r=repr(p.attempt(0,j,law,True)); print(j,law,hashlib.sha1(r.encode()).hexdigest()[:10],r[:110])
        except Exception as e: print(j,law,type(e).__name__,str(e)[:140])
