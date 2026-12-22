import warnings; warnings.simplefilter("ignore")
import sys; sys.path.insert(0,"."); sys.path.insert(0,"/home/user/plans-fresh/rows/X237/pilot")
import collections
from tests.studies import clustered_in_sample_tmle as s
import cleverly._support as S
for J in (40,60,100):
    c=collections.Counter(); 
    for i in range(60):
        e=s.fit_result(s.draw("unequal_crt",J,60000+i)).estimates["ate"]
        c[(e.support.row,e.support.label,e.support.reason[:330])]+=1
    print(J); [print("   ",v,k) for k,v in c.most_common(4)]
fr=s.draw("unequal_crt",100,60001); r=s.fit_result(fr); e=r.estimates["ate"]
print(e.reference_df, getattr(e,"inference",None))
