import pickle, sys
import numpy as np
import pandas as pd


def samples(path):
    with open(path,"rb") as stream:
        while True:
            try:
                yield pickle.load(stream)
            except EOFError:
                break


def cuts(d,info,k):
    a,n,B,O = info["parts"]
    p = a.population
    node = p.nodes[0]
    w = p.weights
    b,c = (-1/O,B/O**2) if k=="paf" else (-1,1)
    for j,G in enumerate(n.chances[0].T):
        H = a.chances[0][:,j]
        L,V = w*b*H/node.bounded[:,j],w*c/n.response[:,j]
        M = w*abs(b*H+c*G)
        U = a.predictions[0][:,j]
        f = (node.taken==j)&np.isfinite(p.outcome)&(w>0)
        groups = d.Z.to_numpy()[p.rows]
        amt = (L*a.residuals[0]+V*n.residuals[0])[f]/w.sum()
        credit = np.sum(np.bincount(groups[f],weights=amt)**2)
        with np.errstate(divide="ignore"):
            raw = M/np.where(G>0,node.raw[:,j],1.)
        for x,val in [(abs(L+V),None),(raw,None),(-U,0),(U,1)]:
            ix = np.flatnonzero(M>0)
            ix = ix[np.argsort(-x[ix])]
            z = x[ix]
            with np.errstate(invalid="ignore"):
                ends = (abs(np.diff(z))>1e-9*np.maximum(abs(z[1:]),abs(z[:-1]))) | (np.isfinite(z[1:])!=np.isfinite(z[:-1]))
            for end in np.r_[np.flatnonzero(ends)+1,len(ix)]:
                h = ix[:end]
                r = h[f[h]]
                y = p.outcome[r]
                if len(y) and (y.min()!=y.max() or (val is not None and y[0]!=val)):
                    break
                if end:
                    yield j,len(np.unique(groups[r])),len(r),y[:1],h,H,G,U,M,w,credit


if __name__=="__main__":
    for path in sys.argv[1:]:
        rows = []
        for i,d,t,xs,info,ws in samples(path):
            if i==0:
                print(path,ws,info["pi"].shape,xs["par"].effective_df)
            for k,x in xs.items():
                if x.supplies_inference:
                    lo,hi = x.ci
                    m = min((c[1] for c in cuts(d,info,k)),default=999) if k in ("par","paf") else 999
                    rows.append((k,x.support.label,lo<=t[k]<=hi,m<10,m<999))
        print(pd.DataFrame(rows,columns="k label hit few anycut".split()).groupby(
            ["k","label"]).agg({"hit":["size","sum"],"few":"sum","anycut":"sum"}))
