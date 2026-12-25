import pandas as pd,glob,sys
from pathlib import Path
slug,art,lab,sc=sys.argv[1:5]
D=pd.concat([pd.read_pickle(f) for f in glob.glob(f'/tmp/census/ev/{slug}_*/{slug}.x.pkl')]); D=D[(D.label==lab)&D.cell.str.startswith(sc)]
D=D.groupby(["rep","name"]).agg(R=("R","min"),Rs=("Rs","min"),Rc=("Rc","min"),nz=("nz","max")).reset_index()
C=pd.read_parquet(f'/home/user/cleverly-tmle/tests/canonical/{art}/replicates.parquet'); C=C[(C.scenario==sc)]; C=C[C.implementation.str.startswith("cleverly")]
M=D.merge(C,left_on=["rep","name"],right_on=["replicate","estimand"])
f=lambda q:f"{q.covered.mean():.3f} ({len(q)})" if len(q) else "-"
for k,q in M.groupby("name"):
    if (q.R<1).any(): print(k,"all",f(q),"R=0",f(q[q.R==0]),"0<R<.95",f(q[(q.R>0)&(q.R<.95)]),"skip hides",f(q[q.Rs<.95]),"cal hides",f(q[q.Rc<.95]),"cal shows raw0",f(q[(q.R==0)&(q.Rc>=.95)]))
z=M[M.R==0]; print("pooled raw0",f(z),"others same names",f(M[(M.R>0)&M.name.isin(z.name.unique())]))
