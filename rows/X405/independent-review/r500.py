"""Withheld share in R's gated cells and control draws, at its declared seeds. argv: setting K part"""
import sys,warnings,time
from tests.studies import learned_rule_optimal_regret_properties as r
s,K,p=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); h=n=0; o=r.law.reading; hit=[]
def rd(e,*a):
    if e.inference=="separated_score_plugin": hit.append(1); return None
    return o(e,*a)
r.law.reading=rd; warnings.simplefilter("ignore"); T=time.time(); c=r.law.CELLS[s]
for k in r.payloads(settings=(s,),budget=None)[p:K:2]:
    if time.time()-T>60: break
    hit.clear(); r.law.measured(c,r.law.draw(c,k[3]),k[4]); n+=1; h+=bool(hit)
print(s,"draws",n,"withheld",h)
