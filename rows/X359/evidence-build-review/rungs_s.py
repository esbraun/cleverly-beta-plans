"""Review probe: standardized bias of a group's terms on fresh draws of a stream no declared run reads."""
import sys
import pandas as pd
from tests.studies import projection_methods as study, projection_methods_properties as P
label,a,b,k,m,out=sys.argv[1],*map(int,sys.argv[2:6]),sys.argv[6]
g=study.GROUP_BY_LABEL[label]; rows=[]
for i in range(a+k,b,m):
    f,t=study.draw_from_seed(label,g.n,P.sample_seed(label,i,sys.argv[7]))
    r=study.fit_group(g,f,random_state=P.fold_seed(label,i,sys.argv[7]))["estimates"]
    for term in g.terms: rows.append((label,i,term,r[term].psi-t[g.name(term)],r[term].plugin_std_error))
    if (i//m)%25==0: pd.DataFrame(rows,columns=["label","i","term","err","se"]).to_csv(f"{out}/{label}-{k}.csv",index=False)
pd.DataFrame(rows,columns=["label","i","term","err","se"]).to_csv(f"{out}/{label}-{k}.csv",index=False); print("DONE",label,k)
