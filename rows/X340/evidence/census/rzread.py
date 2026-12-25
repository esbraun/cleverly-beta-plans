import pandas as pd,glob
D=pd.concat([pd.read_parquet(f) for f in glob.glob('/tmp/census/rz/*.parquet')]); D=D[D.k!="never"]
def s(q,c="c"): return f"{q[c].mean():.3f}({len(q)})" if len(q) else "-"
for (cfg,k),q in D.groupby(["cfg","k"]):
    z=q[q.nz>0]; f=q[q.nz==0]
    print(f"{cfg:34s}{k:7s} all {s(q)} raw0 {s(z)} no0 {s(f)} unc-insample {q.u.mean():.3f} se/sd {(q.se**2).mean()**.5/q.psi.std():.2f} | raw0 draws: R0 shows none; skip shows {s(z[z.Rs>=.95])}; cal shows {s(z[z.Rc>=.95])} withholds {s(z[z.Rc<.95])} | all-draw rule: R0 {s(q[q.R>=.95])} skip {s(q[q.Rs>=.95])} cal {s(q[q.Rc>=.95])}")
