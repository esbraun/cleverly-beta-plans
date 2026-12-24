"""Acceptance of X329: the support labels of every property draw of a cell of learned-rule-ovb-limits, and how many
estimates carry the condition on a one-sided rule, on the checked-out code. Usage: label_acceptance.py S5 4000 4"""
import os,sys,warnings
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[k]="1"
warnings.filterwarnings("ignore"); sys.path[:0]=[os.getcwd()]
from collections import Counter
from multiprocessing import Pool
from cleverly._support import RULE_SELECTION
from tests.studies import _learned_rule_ovb_limits_law as law, learned_rule_ovb_limits as lr, learned_rule_ovb_limits_properties as lrp
C=sys.argv[1]; K=[k for k in lrp._payloads(lr.STUDY,None) if k[0][1]==C]
def one(i):
    k=K[i]; f=law.fit(C,lrp._draw(k),k[0][6]); s={p.label:law.result_of(f,C,p)[p.name].support for p in law.PARAMETERS[C]}
    return i,[(n,str(x.label),RULE_SELECTION in x.reason) for n,x in s.items()]
if __name__=="__main__":
    with Pool(int(sys.argv[3])) as q: o=list(q.imap_unordered(one,range(int(sys.argv[2])),chunksize=20))
    print(C,sorted(Counter(x for _,r in o for x in r).items()))
    print("marked",sorted((i,n) for i,r in o for n,_,m in r if m))
