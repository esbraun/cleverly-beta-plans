import dataclasses,sys,hashlib
from multiprocessing import Pool
from tests.studies import calibration_columns as s
def f(g):
    if g=="primary":
        fr,t=s.draw_from_seed("C",600,7); return g,str(s.primary_rows(fr,t,"C",0,11)[0])
    r=s.key_record(dataclasses.replace(s.CELLS[g],n=800),1,s.SMOKE_STREAM); r.pop("seconds"); return g,str(sorted(r.items()))
if __name__=="__main__":
    with Pool(2) as p:
        for g,x in p.imap(f,[*s.CELLS,"primary"]): print(g,hashlib.sha256(x.encode()).hexdigest()[:16])
