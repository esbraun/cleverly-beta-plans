"""Draw the study laws and recover the conditional variance of the final innovation."""
import dataclasses as dc
import numpy as np
from scipy.special import expit
from cleverly.inference import _projection_leverage as L
from tests.studies import clustered_panel_laws as law
from tests.studies import few_cluster_longitudinal_designs as D
from tests.studies import few_cluster_longitudinal_msm as M
from tests.studies import few_cluster_point_estimands as S
from tests.studies import few_cluster_point_laws as P


def panel(name, z, j, x):
    d=law.DESIGNS_BY_NAME[name]
    seed=D.draw_seed(name,z,j,x,"property",M.SEED)
    f=law.draw(d,j,z,seed,latent="scaled")
    # Condition on the generating latent variables as well as observed histories.
    k=d.nodes
    g=f[law.ID].to_numpy(int)
    arm=f.A1.to_numpy(int)
    m={"end":1,"survival":k,"competing":2*k}[d.outcome]
    u=law._latents(np.random.default_rng([seed,11,1]),(m,j,int(d.levels)),"scaled")
    u=u[:,g,arm]
    w,v=f.W1.to_numpy(),f.W2.to_numpy()
    s=[law._scale(d,f[f"A{h}"]) for h in range(1,k+1)]
    last=f[f"L{k}"].to_numpy() if k>1 else np.zeros(len(f))
    if d.outcome=="end":
        prob=law._perturb(law.end_probability(w,v,sum(s),last),u[0])
    else:
        prob=law._perturb(law.hazard(k,w,v,s[-1],last),u[k-1])
        if d.outcome=="competing":
            share=law._perturb(law.cause_share(w,s[-1]),u[-1])
            return f,[np.nan_to_num(prob*a) for a in (share,1-share)]
    return f,[np.nan_to_num(prob)]


def point(name,option,j,x):
    seed=S.draw_seed(name,option,j,x,"property")
    f=S.draw(name,j,option,seed)
    spec=S.law(name)
    rng=np.random.default_rng(seed)
    if not spec.equal:
        rng.integers(int(P.laws.SIZES.min()),int(P.laws.SIZES.max())+1,size=j)
    u=rng.normal(size=j)[f.cluster.to_numpy(int)]
    a=f.A.to_numpy(int)
    w=f[["W1","W2","V"]].to_numpy()
    logits=[P.arm_logit(spec,t,w,u,f["size"].to_numpy()) for t in spec.arms]
    return f,[expit(np.choose(a,logits))]


def replace_last(pieces,prob,is_point):
    out=list(pieces)
    i=0 if is_point else len(out)-2
    pc=out[i]
    assert isinstance(pc.covariance,L.PooledCovariance) and pc.covariance.spread is not None
    m,r,_=L._shape(pc)
    assert m==len(prob)
    # One received Bernoulli outcome shared by every active regimen of this cause.
    sd=np.sqrt(prob*(1-prob))
    out[i]=dc.replace(pc,covariance=L.PooledCovariance(
        np.ones((r,r)),np.broadcast_to(sd[:,None],(m,r))))
    return out


def truth(t):
    fit,name,z,j=t
    if fit.startswith("point:"):
        return np.array(list(S.truths(fit.split(":")[-1],S.law(name)).values()))
    return np.concatenate(list(M.coefficient_truths(name,M.FITS[fit][2]).values()))


def prepare(t,x):
    fit,name,z,j=t
    if fit.startswith("point:"):
        _,config,option=fit.split(":")
        f,probs=point(name,option,j,x)
        return probs,lambda:S.fit_result(config,option,name,f,j),list(S.truths(option,S.law(name)))
    f,probs=panel(name,z,j,x)
    return probs,lambda:M.fit_draw(fit,law.DESIGNS_BY_NAME[name],j,f),[e.name for e in M.estimands(name)]
