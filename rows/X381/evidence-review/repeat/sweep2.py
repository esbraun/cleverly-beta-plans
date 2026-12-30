from sweep import *
tag="old" if BASE else "new"
with open("scratch/"+tag+".jsonl","w",newline="\n") as out:
 for n,N in [(240,230),(1000,20)]:
  for i in range(N):
   d=frame(pattern(n,0.,1.),seed=i)
   run=hold(d.assign(S=.15+.25*d.W),"log_ratio",**(dict(cross_fit=True,n_folds=3) if n==240 else {}))
   for name,s,z in designs(d,np.random.default_rng(1000+i)):
    if i>=30 and not name.startswith(("shift","binary","three")): continue
    try:
     a=run(s,z)
     r=[a.status==a.compared.status=="supported",int(a.span["rank"]),float(a.span["out_of_span"]),int(a.span["reduced"]),[[e.psi,e.plugin_std_error] for _,_,e in a.rows()]]
    except (ec.DataError,np.linalg.LinAlgError) as exc:r=[False,0,str(exc)]
    print(json.dumps([n,i,name,*r]),file=out)
   out.flush()

