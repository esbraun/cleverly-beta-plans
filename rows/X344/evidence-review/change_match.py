# finding 5: T1 at 600 units, 20 keys; bitwise equality and missing p-values
import dataclasses
from multiprocessing import Pool
from tests.studies import calibration_columns as s
c=dataclasses.replace(s.CELLS["T1"],n=600)
def f(i):
    fr=s.draw(c,s.sample_seed(s.SMOKE_STREAM,"match",i)); sd=s.fit_seed(s.SMOKE_STREAM,"match",i)
    r,_=s.nuisances(c,fr,sd); return i,s.matches_the_full_fit(c,fr,sd),[k for k,v in r.items() if v.p_value is None]
if __name__=="__main__":
    with Pool(4) as p: o=p.map(f,range(20))
    print(all(x[1] for x in o),[x for x in o if x[2] or not x[1]])
