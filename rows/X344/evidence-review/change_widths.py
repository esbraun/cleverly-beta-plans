# actual widths of every single-member cell at the declared rows
import dataclasses,sys
from multiprocessing import Pool
from tests.studies import calibration_columns as s
def f(g):
    c=s.CELLS[g]; r=s.key_record(c,0,s.SMOKE_STREAM)
    return g,c.n,c.columns,[(r[k+"_columns_min"],r[k+"_columns_max"],r[k+"_models"]) for k in c.clocks]
if __name__=="__main__":
    with Pool(4) as p:
        for x in p.imap(f,[g for g,c in s.CELLS.items() if c.library!="default"]): print(*x,flush=True)
