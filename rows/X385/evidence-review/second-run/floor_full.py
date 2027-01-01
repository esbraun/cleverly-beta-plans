import sys,warnings; warnings.filterwarnings('ignore')
from multiprocessing import Pool
import importlib, pandas as pd
m=importlib.import_module('tests.studies.few_cluster_floor_ltmle')
def one(r):
    f,t=m.draw_scenario(m.SCENARIO,m.PRIMARY_N,r)
    return m.cleverly_rows(f,t,m.SCENARIO,r)
if __name__=='__main__':
    n=int(sys.argv[2])
    with Pool(4) as p: rows=[x for l in p.imap(one,range(n),chunksize=5) for x in l]
    pd.DataFrame(rows).to_parquet(sys.argv[1])
