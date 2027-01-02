from repro import fit, SDR, np
from cleverly.longitudinal import sequential as seq
from cleverly.inference.cluster import influence_variance
import inspect
from unittest.mock import patch

# Restricted to the natural law and known-product witness in repro.
old = seq._mixed_node_density
def natural(data,plans,time,risk,nums,**kw):
    p=old(data,plans,time,risk,nums,**kw)
    j=p.targets[:,0]
    use=(data.weights>0)&risk&(j>=0)&(p.observed[:,0]>0)
    nums['natural'][time][use]=p.cell_probabilities[np.where(use)[0],j[use]]
    return p
src=inspect.getsource(seq.known_product_refusal)
ns=vars(seq).copy()
exec(src.replace('rows = masks.following(time)','rows = masks.following(time) & (data.weights>0)'),ns)
with patch.object(seq,'_mixed_node_density',natural),patch.object(seq,'known_product_refusal',ns['known_product_refusal']):
    for kw in [dict(mixed=True),dict(mixed=True,cluster=True,q=.85),dict(known=True),{},dict(engine=SDR)]:
        a,b=[fit(k,**kw) for k in (0,80)]
        f,g=[next(iter(z.fits.values())) for z in (a,b)]
        if kw.get('mixed'):
            assert not f.trimmed_share and not g.trimmed_share
            assert np.all(g.ratio_trim.entries[:480]==1)
        for x,y in zip(a.estimates.values(),b.estimates.values(),strict=True):
            np.testing.assert_allclose(x.psi,y.psi,atol=1e-10,rtol=0)
            u=y.influence_curve[:480]*480/560
            cl=b.data.cluster
            se=influence_variance(u,None if cl is None else cl[:480])**.5
            print('oracle',x.name,abs(x.psi-y.psi),se-x.plugin_std_error)
            assert abs(se-x.plugin_std_error)<1e-9
        for i,j in zip(f.steps,g.steps,strict=True):
            np.testing.assert_array_equal(i.trained_on,j.trained_on[:480])
            if kw.get('engine') is SDR:
                np.testing.assert_allclose(i.regression_target[i.trained_on],
                    j.regression_target[:480][i.trained_on],rtol=0,atol=1e-10)
        if not kw:
            for h,l in zip(a.mechanism.treatment,b.mechanism.treatment):
                for key in h:
                    np.testing.assert_array_equal(h[key]<.05,l[key][:480]<.05)
# Required-support oracle: non-required missing pair, zero-only level,
# positive pair represented only by an excluded copy, retained pair.
x=np.array([[0,0],[0,1],[1,0],[1,1],[1,1],[2,1]])
w=np.array([1,1,1,1,0,0])
def cells(rows):
    return set(map(tuple,x[rows][w[rows]>0]))
for rows,need,loss in [([0,1,2],(0,1),False),([0,1,2,3],(1,1),False),
                       ([0,1,2,4],(1,1),True),([0,1,2,3,4],(0,0),False)]:
    assert bool((cells(range(6))-cells(rows)) & {need})==loss
    assert (2,1) not in cells(range(6))
