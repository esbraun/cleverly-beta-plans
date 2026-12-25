import pickle,sys,numpy as np
b,h=(pickle.load(open(p,"rb")) for p in sys.argv[1:3])
print("cell estimate | n | SE control/base: median, mean, max |gap| | cover base, control, shipped | constant withheld")
for k in dict.fromkeys(x[:2] for x in b):
    K=[x for x in b if x[:2]==k and x in h]; B=[b[x] for x in K]; H=[h[x] for x in K]
    assert all(abs(p["psi"]-q["psi"])<1e-9 for p,q in zip(B,H))
    r=np.array([q["fse"]/p["se"] for p,q in zip(B,H)]); s=np.array([q["se"]/p["se"] for p,q in zip(B,H)])
    c=lambda R,f: np.mean([x[f][0]<=x["truth"]<=x[f][1] for x in R])
    dis=sum((p["ci"][0]<=p["truth"]<=p["ci"][1])!=(q["fci"][0]<=q["truth"]<=q["fci"][1]) for p,q in zip(B,H))
    sh=[q for q in H if q["shown"]]
    print(*k,"|",len(K),f"| {np.median(r):.5f} {r.mean():.5f} {abs(r-1).max():.1e} | shipped/base se {np.median(s):.4f} | {c(B,'ci'):.4f} {c(H,'fci'):.4f} {c(sh,'ci'):.4f} | disagree {dis} withheld {len(H)-len(sh)}")
