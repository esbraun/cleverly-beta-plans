import sys
from read import samples,cuts,np,pd
from math import fsum,ulp,sqrt
from scipy.stats import norm


def check(d,info,x,k,t,ref):
    a,n,B,O = info["parts"]
    w = a.population.weights
    np.testing.assert_allclose([np.average(info[j],weights=w) for j in ("B","O")],[B,O],atol=1e-12,rtol=0)
    z = norm.isf(x.alpha/2)
    best = np.zeros((2,4))
    credit = np.zeros(2)
    mmin = 9999
    guard = False
    for j,m,r,y,h,H,G,U,M,w,cr in cuts(d,info,k):
        credit[j] = cr
        mmin = min(mmin,m)
        q = 1-(x.alpha/2)**(1/m) if m else 1
        qr = 1-(x.alpha/2)**(1/r) if r else 1
        u = w[h]/w.sum()
        W = d.W.to_numpy()[a.population.rows[h]]
        truth = np.where((j==int(not ref))&(W==1),.22,.10 if ref and j else .05)
        mass = M[h].sum()/w.sum()
        guard |= m<10 and mass*q>x.std_error
        opp = abs(truth-y[0]) if len(y) else np.ones_like(truth)
        best[j,3] = max(best[j,3],M[h]@opp/w.sum())
        best[j,:3] = np.maximum(best[j,:3],mass*np.array([qr,q,q]))
        for col,T in [(2,q),(2,1-q),(3,truth)]:
            if col==2 and len(y) and T!=(q if y[0]==0 else 1-q):
                continue
            bh,og = u*H[h],u*(a.population.nodes[0].taken[h]==j)
            ob,nb = og@info["O"][h],np.sum(og*T)
            den = fsum([O,-ob,nb])
            num = np.clip(fsum([B,-bh@info["B"][h],np.sum(bh*T)]),0,1)
            if k=="par":
                if col==2:
                    continue
                reach = den-O-(num-B)
            elif den>8*ulp(max(O,ob,nb)):
                reach = B/O-num/den
            else:
                continue
            best[j,col] = max(best[j,col],abs(reach))
    node = x.node.node_variance if x.node else 0.
    add = np.maximum(0,np.maximum(0,(best/z)**2-credit[:,None]).sum(axis=0)-node)
    lo,hi = x.ci
    scale = np.sqrt(1+add/x.variance)
    hit = (x.psi+(lo-x.psi)*scale<=t)&(t<=x.psi+(hi-x.psi)*scale)
    return [lo<=t<=hi,mmin<10,*hit,add[2]>0,guard]


if __name__=="__main__":
    for path in sys.argv[1:]:
        for k in ["par","paf"]:
            rows = []
            for i,d,t,xs,info,ws in samples(path):
                x = xs[k]
                if x.supplies_inference and x.variance>0:
                    rows.append(check(d,info,x,k,t[k],"ref_p2" in path))
            v = np.array(rows,dtype=int).reshape(-1,8)
            print(path,k,len(v),v.sum(axis=0),"kept hits",v[v[:,1]==0,0].sum(),flush=True)
