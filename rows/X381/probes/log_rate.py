"""Log calibration under a known assignment law. Run with one BLAS thread.

Exact population calculation uses the shared library solve on rows. Independent
multinomial simulation groups identical rows into the 24 (W,A,Y) cells.
"""
import time
import numpy as np
from scipy.special import expit, logit
from centred import t, trial

s = t.S6
q0 = t.SIX_Q
wrong = t.SIX_QI
g = np.column_stack([1-t.SIX_G, t.SIX_G])
p = g[:,:,None] * np.stack([1-q0,q0],-1) / 6
x = np.column_stack([np.ones(6),s])
truth = t.six_calibration(q0,s)
e0 = expit(x @ truth)
units = (1e-12,1.,10.,1e12)


def slope_curve(q, derivative):
    # q and derivative in arm order (r,t). True derivative for the actual
    # sampling expansion, plug-in derivative for the reported curve.
    j = x.T @ ((derivative.sum(1)*e0*(1-e0))[:,None]*x) / 6
    h = -np.linalg.solve(j,x.T)[1]
    a = np.column_stack([e0,e0-1])
    return h[:,None,None]*((q*a).sum(1)[:,None,None] +
            a[:,:,None]*(np.arange(2)-q[:,:,None])/g[:,:,None])


def rms(d):
    return np.sqrt(np.sum(p*d*d))


def exact():
    f,data,d = t.six()
    # On this exact table the fitted mechanism is exactly g. Hold g fixed
    # under perturbations. The empirical assignment proportions may then vary.
    env = trial.__globals__
    solve = env['_target_scores']
    def save(*args,**kw):
        global pooled
        result = solve(*args,**kw)
        pooled = result.pooled
        return result
    env['_target_scores'] = save
    out = []
    try:
        for u in units:
            result = trial(f,data,{'S':u*d.S.to_numpy()},scale='log_ratio')
            entry = result['calibration[S]']
            k = d.W.to_numpy()
            q = np.column_stack([pooled.q_r,pooled.q_t])[::80]
            np.testing.assert_allclose(q[k],np.column_stack([pooled.q_r,pooled.q_t]),atol=1e-11)
            np.testing.assert_allclose((pooled.weight_t+pooled.weight_r)*g[k,d.A],1,atol=1e-12)
            np.testing.assert_allclose(entry.psi*u,truth[1],atol=1e-9,rtol=0)
            assert result.span['reduced']==0
            ic = slope_curve(q,q0)
            assert abs((ic*p).sum())<1e-9
            out.append((q,ic))
            check = grouped(480*p,wrong,u)
            np.testing.assert_allclose(check[0],entry.psi*u,atol=2e-9,rtol=0)
            np.testing.assert_allclose(check[2],q,atol=2e-8,rtol=0)
            np.testing.assert_allclose(check[1],entry.plugin_std_error*u,atol=2e-8,rtol=0)
            if u in (1.,10.):
                # Contamination derivatives in all 24 directions, keeping g fixed.
                estimates = []
                eps = 1e-6
                for atom in np.eye(24).reshape(-1,6,2,2):
                    plus,minus = (grouped(480*(p+h*(atom-p)),wrong,u)[0] for h in (eps,-eps))
                    estimates.append((plus-minus)/(2*eps))
                print("max derivative error",u,abs(np.asarray(estimates)-ic.ravel()).max())
                np.testing.assert_allclose(estimates,ic.ravel(),rtol=0,atol=2e-5)
            print('exact',u,result.span,'slope',entry.psi*u,'SE',entry.plugin_std_error*u,
                  'grouped',check[:2], 'SD actual/reported',rms(ic),rms(slope_curve(q,q)))
            print(q.round(8))
        for u,(q,ic) in zip(units,out):
            print('vs 1',u,'max Q gap',abs(q-out[1][0]).max(),
                  'paired SD',rms(ic-out[1][1]),'relative',rms(ic-out[1][1])/rms(out[1][1]))
    finally:
        env['_target_scores'] = solve
    return out


def logistic(X, mass, y, offset):
    b = np.zeros(X.shape[1])
    for _ in range(80):
        mu = expit(offset+X@b)
        h = X.T @ ((mass*mu*(1-mu))[:,None]*X)
        step = np.linalg.solve(h,X.T@(mass*(y-mu)))
        if max(abs(step)) < 1e-12:
            return b,mu,h
        b += step/max(1.,abs(X@step).max()/2.)
    raise ArithmeticError("inner")


def grouped(counts, initial, u):
    n = counts.sum()
    na = counts.sum(2)
    nw = na.sum(1)
    y = counts[:,:,1]/na
    mean = nw@s/n
    sd = np.sqrt(nw@(s-mean)**2/n)
    phi = np.column_stack([np.ones(6),(s-mean)/sd])
    risk = np.logaddexp(0.,u*s[:,None]*[1.,-1.])/max(1.,u*max(s))
    arms = np.tile(np.eye(2),(6,1))
    q = initial
    last = None
    for _ in range(50):
        total = q.sum(1)
        beta,e,j = logistic(phi,nw*total,q[:,1]/total,0.)
        if last is not None and abs(phi@(beta-last)).max() < 1e-11:
            break
        last = beta
        a = e[:,None]-np.arange(2)
        cols = np.column_stack([arms,risk.ravel(),(a[:,:,None]*phi[:,None,:]).reshape(12,2)])
        B,d,_ = np.linalg.svd(np.sqrt(nw.repeat(2))[:,None]*cols,full_matrices=False)
        keep = d>1e-10*d[0]
        H = B[:,keep]/np.sqrt(nw.repeat(2))[:,None]/g.reshape(-1,1)
        _,mu,h = logistic(H,na.ravel(),y.ravel(),logit(initial.ravel()))
        q = mu.reshape(6,2)
    else:
        raise ArithmeticError("outer")
    # Explicit iid correction from test_score_silent_cells.py:90-136.
    leverage = (H*np.linalg.solve(h,H.T).T).sum(1)*mu*(1-mu)
    residual = (np.arange(2)-q[:,:,None])/g[:,:,None]/np.sqrt(1-leverage.reshape(6,2,1))
    along = np.linalg.solve(j,phi.T).T
    v = total*e*(1-e)
    adj = 1-2*v*(phi*along).sum(1)+v*v*((along@(phi.T@(nw[:,None]*phi)))*along).sum(1)
    left = (total*e-q[:,1])/np.sqrt(adj)
    ic = -along[:,1,None,None]*n/sd*((e[:,None,None]-np.arange(2)[None,:,None])*residual+left[:,None,None])
    se = np.sqrt(np.sum(counts*(ic-np.sum(counts*ic)/n)**2))/np.sqrt(n*(n-1))
    return beta[1]/sd,se,q


def simulate(R):
    start = time.process_time()
    for n in [38400,153600]:
        rng = np.random.default_rng([381,29,n])
        draws = rng.multinomial(n,p.ravel(),size=R).reshape(-1,6,2,2)
        for label in ['fitted','wrong']:
            rows = []
            for counts in draws:
                initial = counts[:,:,1]/counts.sum(2) if label=='fitted' else wrong
                rows.append([grouped(counts,initial,u)[:2] for u in units])
            b,se = np.array(rows).transpose(2,0,1)
            diff = b-b[:,1:2]
            print(n,label,R,'bias',np.mean(b-truth[1],0),'coverage',
                  np.mean(abs(b-truth[1])<1.95996398454*se,0),'SE',se.mean(0),
                  'SD',b.std(0),'RMS gap',np.sqrt((diff**2).mean(0)),
                  'relative',np.sqrt((diff**2).mean(0))/se[:,1].mean(),flush=True)
    print('CPU seconds',time.process_time()-start)


if __name__=='__main__':
    import sys
    print('truth',truth,'units',units)
    exact()
    simulate(int(sys.argv[1]) if len(sys.argv)>1 else 500)
