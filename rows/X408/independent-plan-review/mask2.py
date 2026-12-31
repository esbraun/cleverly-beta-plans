"""Development, run with method and index range. Results persist one index at a time."""
import ast
from amend import *
folder=Path(__file__).parent
source=(folder.parent/"evidence"/"final_library.py").read_text()
exec(ast.unparse(next(x for x in ast.parse(source).body if isinstance(x,ast.FunctionDef) and x.name=="draw")))
method=sys.argv[1]
np.random.seed(88002)
for i in range(int(sys.argv[2]),int(sys.argv[3])):
    file=folder/f"m2-{method}-{i}.tmp"
    if file.exists(): continue
    df,K,cs,static,wt,_=draw(np.random.default_rng([408999,i]))
    lab="one" if static else "rule"
    members=(df.A==(1 if static else df.W))&(df.wt>0)
    last=members&(df[f"E{K-1}"]==0 if K>1 else True)
    full=bool(last.any() and df.loc[last,f"E{K}"].all())
    seen=[c for c in cs if df.loc[members,f"{c}{K}"].any()]
    exempt=full and static and method=="hazard" and len(seen)>1
    args=dict(reference="ctl",horizons=list(range(1,K+1)),n_folds=1,treatment_learner=LogisticRegression(random_state=88004),outcome_learner=T2().set_params(random_state=88003),random_state=88005)
    args.update(dict(survival_model=method) if method=="hazard" else dict(pseudo_learner=LinearRegression()))
    def estimate(out):
        return LTMLE({"one":1,"ctl":0} if static else REG,**args).fit(df,outcome=out,treatment="A",baseline=["W"],weights="wt")
    r=estimate({c:[f"{c}{k+1}" for k in range(K)] for c in cs})
    keys=[f"cif_regimen[{lab}, {c} @ t={K}]" for c in cs]
    def calls():
        total=lambda x:float(x.sum())
        fs=[r.contrast(f,keys,scale="level") for f in (total,lambda x:1-total(x),lambda x:np.log(total(x)))]
        if len(seen)>1: fs.append(r.contrast(total,[k for k,c in zip(keys,cs) if c in seen],scale="level"))
        return fs
    with proto.setting("off"): before=calls()
    after=calls()
    assert all(np.isfinite(e.plugin_std_error) and (e.inference==a.inference if exempt or not full else not e.supplies_inference) for a,e in zip(before,after))
    table=r.incidence_total()
    row=table[(table.regimen==lab)&(table.time==K)].iloc[0]
    with proto.setting("off"): t0=r.incidence_total(); q=t0[(t0.regimen==lab)&(t0.time==K)].iloc[0]
    if bool(np.isfinite(row.get("std_err",np.nan)))!=after[0].supplies_inference:
        print("DIFF",i,"full",full,"static",static,"K",K,"main T",before[0].inference,"new T",after[0].inference,"main row",q.to_dict(),"new row",row.to_dict(),{k:e.inference for k,e in r.estimates.items() if "cif" in k},flush=True)
    anyfit=estimate([f"E{k+1}" for k in range(K)])
    if full:
        assert not any(e.supplies_inference for e in [anyfit.estimates[f"risk_regimen[{lab} @ t={K}]"],anyfit.estimates[f"ate_regimen[{lab} vs ctl @ t={K}]"],anyfit.rmst(lab,K+1),anyfit.rmst(lab,K+1,versus="ctl")])
    line0=" ".join(map(str,[i,int(full),int(static),int(exempt),int(before[0].supplies_inference),int(after[0].supplies_inference),len(cs),len(seen)]))
    file.write_text(line0+"\n",newline="\n")
    print(line0,flush=True)
