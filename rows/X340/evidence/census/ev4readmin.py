"""ev4read.py SLUG ARTDIR LABEL SCENARIO: coverage (committed replicates) by the ratio, for raw-zero draws and others."""
import pandas as pd,glob,sys
slug,art,lab,sc=sys.argv[1:5]
D=pd.concat([pd.read_parquet(f) for f in glob.glob(f'/tmp/census/e4min/{slug}_*/{slug}.parquet')]); D=D[(D.label==lab)&D.cell.str.startswith(sc)]
D=D.groupby(["rep","name"]).agg(R=("R","min"),z=("z","max"),old=("old","max"),w=("status",lambda s:(s=="truncated_cumulative_plugin").any()),psi=("psi","last"),share=("share","max")).reset_index()
C=pd.read_parquet(f'/home/user/cleverly-tmle/tests/canonical/{art}/replicates.parquet'); C=C[(C.scenario==sc)&C.implementation.str.startswith("cleverly")]
M=D.merge(C,left_on=["rep","name"],right_on=["replicate","estimand"]); print(len(D),len(M),"max |psi diff|",(M.psi-M.estimate).abs().max() if "estimate" in M else None)
f=lambda q:f"{q.covered.mean():.3f} ({len(q)})" if len(q) else "-"
for k,q in M.groupby("name"):
    if (q.share>0).any(): print(k,"all",f(q),"| raw0",f(q[q.z]),"| new withheld",f(q[q.w]),"| old withheld",f(q[q.old]),"| shown",f(q[~q.w]),"| raw0 shown",f(q[q.z&~q.w]))
z=M[M.z]; o=M[~M.z&M.name.isin(z.name.unique())]; print("pooled raw0",f(z),"others",f(o),"raw0 shown",f(z[~z.w]),"raw0 withheld",f(z[z.w]))
