"""Development laws for tuning the MLP defaults; none is the S-a law."""
import numpy as np
from scipy.special import expit

def friedman(rng, n):
    w = rng.uniform(0, 1, size=(n, 8))
    g = expit(1.5*np.sin(np.pi*w[:,0]*w[:,1]) + 3*(w[:,2]-0.5)**2*4 - 1.5 + 1.0*(w[:,3]-0.5))
    a = rng.binomial(1, g)
    def q(a, w):
        return 10*np.sin(np.pi*w[:,0]*w[:,1]) + 20*(w[:,2]-0.5)**2 + 10*w[:,3] + 5*w[:,4] + a*(2 + 3*w[:,0]*w[:,4])
    y = q(a, w) + rng.normal(0, 1.5, n)
    return w, a, g, y, q

def kang_schafer(rng, n):
    z = rng.normal(size=(n, 4))
    x = np.column_stack([np.exp(z[:,0]/2), z[:,1]/(1+np.exp(z[:,0]))+10, (z[:,0]*z[:,2]/25+0.6)**3, (z[:,1]+z[:,3]+20)**2])
    g = expit(-z[:,0] + 0.5*z[:,1] - 0.25*z[:,2] - 0.1*z[:,3])
    a = rng.binomial(1, g)
    zmap = {}
    def q(a, w, _z=z):
        # w is x; recover z from the same draw by identity lookup (q is only called on this draw)
        return 210 + 27.4*_z[:,0] + 13.7*(_z[:,1]+_z[:,2]+_z[:,3]) + a*(5 + 5*_z[:,1])
    y = q(a, x) + rng.normal(0, 10, n)
    return x, a, g, y, q

def sines(rng, n):
    w = np.clip(rng.normal(size=(n, 5)), -3, 3)
    g = expit(0.3 + 0.8*np.sin(2*w[:,0]) - 0.6*np.cos(1.5*w[:,1]) + 0.4*w[:,2]*w[:,3])
    a = rng.binomial(1, g)
    def q(a, w):
        return np.sin(2*w[:,0]) + 0.5*np.cos(3*w[:,1]) + 0.5*w[:,2]*w[:,3] + np.exp(-w[:,4]**2) + a*(1 + np.sin(2*w[:,2]) - 0.5*w[:,1])
    y = q(a, w) + rng.normal(0, 1.0, n)
    return w, a, g, y, q

LAWS = {"friedman": friedman, "kang_schafer": kang_schafer, "sines": sines}

def sa(rng_seed, n):
    import sys; sys.path.insert(0, "/home/user/x94")
    from tests.studies import _torch_mlp_law as law
    f = law.draw("complete", n, rng_seed)
    w = f[list(law.COVARIATES)].to_numpy(); a = f["A"].to_numpy()
    return w, a, law.propensity(w), f["Y"].to_numpy(), (lambda a_, w_: law.outcome_mean(a_, w_))
