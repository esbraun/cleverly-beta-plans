import json, numpy as np
from scipy.optimize import nnls
rows=[json.loads(l) for l in open("/home/user/x177-f4-meas/grid.jsonl")]
A=np.array([[1,r["K"],r["W"],r["W"]/r["batch"]] for r in rows],float); y=np.array([r["ps"] for r in rows])
c,_=nnls(A/y[:,None], np.ones(len(y)))  # relative least squares
pred=A@c; ratio=y/pred
print("nnls", c, "ratio range", ratio.min(), ratio.max())
s=ratio.max(); C=np.ceil(c*s).astype(int)
pred2=A@C; print("envelope consts (draw, arm, col, build)", C.tolist(), "min priced/measured", (pred2/y).min(), "max", (pred2/y).max())
for r,p in zip(rows,pred2):
    if p/r["ps"]>2.0 or r["n"]>=3e6: print(r["K"],r["est"],r["n"],r["m"],r["W"],r["batch"],round(r["ps"]),round(p), round(p/r["ps"],2))
