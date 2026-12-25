"""regtable.py: the table of plan section 5a from the shards of ev4.sh: committed coverage by the shipped rule."""
import pandas as pd,glob,sys
f=lambda q:f"{q.covered.mean():.3f} ({len(q):,})".replace("0.",".",1) if len(q) else "none"
for slug,art,sc in (("eliminated-competing-events","eliminated_competing_events","ltmle_time_varying_crossfit"),("point-treatment-survival-crossfit","point_survival_crossfit","three_arm"),("longitudinal-repeated-crossfit","longitudinal_repeated_crossfit","law_s")):
    F=glob.glob(f'/tmp/census/e4min/{slug}_*/{slug}.parquet')
    if len(F)<4: continue
    D=pd.concat(map(pd.read_parquet,F)); D=D[(D.label=="primary")&D.cell.str.startswith(sc)]
    D=D.groupby(["rep","name"]).agg(R=("R","min"),z=("z","max"),old=("old","max"),w=("status",lambda s:(s=="truncated_cumulative_plugin").any()),share=("share","max")).reset_index()
    import os
    p=[a for a in glob.glob('/home/user/cleverly-tmle/tests/canonical/*/replicates.parquet') if os.path.basename(os.path.dirname(a))==art or art in a][0]
    C=pd.read_parquet(p); C=C[(C.scenario==sc)&C.implementation.str.startswith("cleverly")]
    M=D.merge(C,left_on=["rep","name"],right_on=["replicate","estimand"])
    for k,q in M.groupby("name"):
        if q.w.any(): print("|",slug,sc,"|",k,"|",f(q),"|",f(q[q.z]),"|",f(q[q.w]),"/",int((q.R<.95).sum()),"|",f(q[~q.w]),"|",f(q[q.z&~q.w]),"| 5%:",int(q.old.sum()))
