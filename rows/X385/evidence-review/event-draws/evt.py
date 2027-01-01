src=open("evred.py").read().split("for c in g[")[0]; exec(src)
for c in g["events"]:
    S=[s for (n,i) in g["parts"] if n==c for s in g["read"](c,i)]
    new=pd.DataFrame([r for s in S for r in s]); ref=history[history.cell==c]
    k=["replicate","horizon","arm"]; o=ref.set_index(k).sort_index(); n=new.set_index(k).sort_index()
    m=n.join(o[["covered","withheld"]].rename(columns={"covered":"was","withheld":"washeld"})).xs("rule",level="arm")
    for h,x in m.groupby("horizon"):
        cn=x[x.status=="constant_node_plugin"]; ot=x[(x.withheld==1)&(x.status!="constant_node_plugin")]
        nw=cn[cn.washeld==0]
        print(c,h,"draws",len(x),"const",len(cn),"newly hidden",len(nw),"covered",int(nw.was.sum()),"| others hidden",len(ot),"already",int(ot.washeld.sum()),"| all shown now",f"{int(x[x.withheld==0].covered.sum())}/{int((x.withheld==0).sum())}","| recorded shown",f"{int(x[x.washeld==0].was.sum())}/{int((x.washeld==0).sum())}")
    for f,nm in ((new,"misses"),(new[new.withheld==0],"left out")):
        t=E.gate_table(f,{c:0}); print("  ",nm,[(r.gate,r.horizon,round(r.observed,3),r.draws,r.verdict) for r in t.itertuples() if r.gate in("coverage","control")])
