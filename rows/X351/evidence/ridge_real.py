"""evidence-review/ridge.py with the design's own Gram matrix: the hazard walk under scaled_var, ridge 1e-12 t G, t = tr(G+C)/p,
G = P_n w sum over nodes at risk and causes of h h' at the initial hazards. python ridge_real.py own|diag. diag: the ridge scaled to each column.
Design [k, kA, W+k, A(W+k)] for k = 0, 1000, 10000 (own coding, then two shifts), and the whole design times 1e-4."""
import sys;sys.path[:0]=["../evidence-review"]
import hazard_rule as r,numpy as np
import cleverly.longitudinal.hazard as h
from multiprocessing import Pool
D=r.D;MODE=sys.argv[1] if len(sys.argv)>1 else "own";WALK=h.walk_curve;CHECK=[]
def gram(state,inputs,hor,c,J,p):
    """G and P_n w sum h residual, which must be the walk's score."""
    H=[]
    for m in range(J*p):
        g=np.zeros(J*p);g[m]=1.;H.append(np.where(inputs.at_risk[...,None],inputs.at_observed(h.direction(state,inputs,hor,c.coefficients(g.reshape(J,p)))),0.))
    H=np.array(H);res=np.where(inputs.at_risk[...,None],inputs.events-inputs.at_observed(state.hazards),0.)
    w=inputs.weights[:,None,None]/len(inputs.weights)
    G=np.einsum("antl,bntl->ab",H*w,H);s=np.einsum("antl,ntl->a",H*w,res);t=h._walk_scores(state,inputs,hor,c)[0].ravel()
    CHECK.append(float(np.max(np.abs(s-t))/np.max(np.abs(t))));return G
def walk(state,inputs,hor,targets,**k):
    c=k.get("combination")
    if c is not None and MODE=="own":
        shape=h._walk_scores(state,inputs,hor,c)[0].shape;G=gram(state,inputs,hor,c,*shape)
        def metric(curves,sigma):
            F=curves.reshape(-1,curves.shape[-1]);C=F@F.T/F.shape[1]
            d=np.sqrt(np.diag(G));v,U=np.linalg.eigh(G/np.outer(d,d));keep=v>1e-20*v[-1];T=(U[:,keep]/np.sqrt(v[keep]))/d[:,None]
            return C+1e-12*np.trace(T.T@C@T)/len(C)*G
        r.scaled=metric;h._full_metric=metric
    return WALK(state,inputs,hor,targets,**k)
def go(t):
    k,b,seed=t;CHECK.clear();B=b*np.kron([[k or 1,k],[0,1]],np.eye(2));r.D=lambda *a:D(*a)@B;h.walk_curve=walk
    o=r.go((1,"curve","W",1,seed,1.5))[1]
    return t,o,b,list(CHECK)
if __name__=="__main__":
    J=[(k,b,s) for s in(0,1) for k,b in((0,1),(1000,1),(10000,1),(0,1e-4))];base={}
    with Pool(4) as p:
        for (k,b,s),o,_,ch in p.imap(go,J):
            if len(o)<3: print(MODE,s,k,b,o,flush=True);continue
            x=(o[0]*b,o[1]*b);base.setdefault(s,x)
            print(MODE,"seed",s,"k",k,"design x",b,f"{x[0]:.10f} se {x[1]:.6f} rule calls {o[2]} moves {abs(x[0]-base[s][0])/base[s][1]:.1e} SE; h check {ch}",flush=True)
