import subprocess,io,sys,pandas as pd,numpy as np
def rd(ref,p): return pd.read_parquet(io.BytesIO(subprocess.check_output(['git','show',f'{ref}:{p}'])))
for d,f in [('multi_arm_tmle3','replicates'),('ctmle_oat_per_arm_parametric','property-replicates'),('omitted_variable_bound_plugin','property-replicates')]:
    p=f'tests/canonical/{d}/{f}.parquet'
    a=rd('4940e26bc9',p); b=rd(f'origin/claude/x151-rerun-{d}',p)
    print('==',d,a.shape,b.shape,list(a.columns))
    a.to_pickle(f'{sys.argv[1]}/{d}_old.pkl'); b.to_pickle(f'{sys.argv[1]}/{d}_new.pkl'); print(a.head(2).to_string())
