"""Does any of the replay's 400 random fits have a bound or tilt that a study row covers? One fit per law, first 86."""
import os,sys,warnings,collections as C
os.environ["OMP_NUM_THREADS"]="1"; sys.path[:0]=["src","."]; warnings.simplefilter("ignore")
from multiprocessing import Pool
from tests.studies import cautions_replay as R
from cleverly.sensitivity import missingness as M, omitted_variable as O
from cleverly.validation import _interpretation as I
def one(i):
    r=R.random_fit(i); out=[]
    for n,e in r.estimates.items():
        for s in(.01,.05,.2):
            try: out.append((type(r).__name__,O._limit_reading(r,n,(),"riesz",s,.95).licensed))
            except Exception as x: out.append((type(r).__name__,type(x).__name__))
    return out
with Pool(4) as p: print(C.Counter(x for y in p.map(one,range(86)) for x in y))
