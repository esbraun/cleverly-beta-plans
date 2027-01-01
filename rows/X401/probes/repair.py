"""Try carrying the per-risk payment to a two-cell difference."""
from both import panel
from check import sample, fit, SDR, IPSI, np, warnings, design
from cleverly.longitudinal.sequential import boundary_loadings, constant_nodes


def subgroup(label,horizon,frame):
    return design(label,horizon,frame)*np.asarray(frame["W"])[:,None]


def test(d,cls=SDR,**kw):
    result = fit(d,cls,**kw)
    cells = [(f.regimen.label,f) for f in result.msm_fits[0].fits]
    print(cls.__name__, [(k,constant_nodes(f)) for k,f in cells])
    node = boundary_loadings(cells,weights=cells[0][1].obs_weights,cluster=None,alpha=.05)
    for name,e in result.estimates.items():
        if e.inference!="influence_curve":
            print(name,e.inference)
            continue
        gradient = {"a":1,"b":-1} if name.endswith("[a]") else {"a":0,"b":1}
        v = node.bound(np.array([gradient[k] for k in node.levels])) if node else 0.
        width = (e.ci[1]-e.psi)*np.sqrt(1+v/e.plugin_std_error**2)
        print(name,e.psi,e.ci,"trial",e.psi-width,e.psi+width,
              "withhold" if v else "keep")


if __name__=="__main__":
    warnings.simplefilter("ignore")
    test(sample(6))
    test(sample(6),IPSI,tilt=True)
    test(sample(1,weighted=True))
    test(sample(10,first=True))
    test(panel(205))
    test(panel(205),folds=5)
    from pandas import concat
    for j in (1,9):
        x = panel(205).assign(W=1)
        others = []
        for i in range(j):
            z = panel(4000+i).assign(W=0)
            z.loc[z.B==1,"Y2"] = 0.
            others.append(z)
        test(concat([x,*others],ignore_index=True),basis=subgroup)
    # Known risk-set mass and correct absolute loadings, one projected direction.
    from cleverly.inference.node_variance import cell_reach,hazard_bound
    from cleverly.inference.delta import normal_quantile
    m = np.r_[4.,np.ones(100)]
    h = hazard_bound(len(m),.05)
    reach = cell_reach(np.arange(len(m)),m,m,m,alpha=.05,n=len(m))
    radius = max(reach,normal_quantile(.975)*np.sqrt(h*(1-h)*(m@m))/len(m))
    print("cuts",reach,radius,(4*.75+100*.01)/len(m),.25*.99**100)
    v = .8*(.055*.945+.001*.999)/(2400*.5*.06)
    print("true final term",v,np.sqrt(v))
