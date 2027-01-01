"""Run beside the source checkout. Site inventory is a review queue, not a defect count."""
import ast
from pathlib import Path
import warnings
import numpy as np
from sklearn.model_selection import GroupKFold
from cleverly.data.weighting import warn_if_counts
from cleverly.estimators._working_basis import WorkingBasis
from cleverly.interventions.tuning import kernel_bandwidth
from cleverly.learners.crossfit import make_folds
from cleverly.learners.density import default_density_bins, bin_edges, hazard_design_bytes
from cleverly.learners.screeners import default_min_retain, _inner_splits
from cleverly.longitudinal._kernel import bandwidth_grid
from cleverly.riesz.dictionary import fit_dictionary

def labels(splits,n):
    a = np.empty(n,int)
    for j,(_,test) in enumerate(splits):
        a[test] = j
    return a[:100]

def measure(n):
    x = np.arange(n,dtype=float)
    w = (x<100).astype(float)
    i = np.arange(n)
    kw = dict(n_folds=5,random_state=42199173)
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter('always')
        warn_if_counts((1+i%3)*w,'w',stacklevel=1)
    h = fit_dictionary(None,x[:,None],i>=0,names=['x'],
                       declared_continuous=[True],n_max=n)
    k = default_density_bins(n*10)
    print(n,'warnings',len(ws),'k',k,'bytes',hazard_design_bytes(n*10,k,3),
          'edge',bin_edges(x,5)[1],'knots',WorkingBasis().fit(x[:,None]).knots_[0][0],
          'rank',np.searchsorted(h.knots[0],49,side='right')/n,
          'floor',default_min_retain(50,n,None),'trim',np.quantile(x+1,.95),
          'tune',kernel_bandwidth(x,w,rule='silverman'),
          'smooth',bandwidth_grid(x,.01)[10],'scale',x.std(),'max',x.max())
    return np.array([make_folds(n,**kw).assignment[:100],
        make_folds(n,stratify=i%2,**kw).assignment[:100],
        make_folds(n,cluster=i//2,**kw).assignment[:100],
        labels(GroupKFold(5).split(x,groups=i//2),n),
        labels(_inner_splits(i,None),n)])

print('moved outer, stratified, cluster, grouped tuning, screening',
      (measure(100)!=measure(120)).sum(axis=1))
root = Path('tmle/src/cleverly')
for p in sorted(root.rglob('*.py')):
    for node in ast.walk(ast.parse(p.read_text())):
        if not isinstance(node,ast.Call):
            continue
        name = ast.unparse(node.func).split('.')[-1]
        if name in ('quantile percentile nanquantile nanpercentile median cut qcut '
                    'weighted_quantile kernel_bandwidth fit_dictionary make_folds '
                    'random_partition KFold GroupKFold StratifiedKFold StratifiedGroupKFold '
                    'default_min_retain SplineTransformer bin_edges default_density_bins '
                    'density_fit_memory preflight_conditional_densities unique argsort '
                    'searchsorted std min max choice permutation linspace').split():
            print(p.relative_to(root),node.lineno,name)

from cleverly.targeting_curves import _layout, _cut_facts
from cleverly.validation._weight_calibration import groups
from cleverly.validation._weight_longitudinal import ratio_groups
for n in (100,120):
    score = np.minimum(np.arange(n),99)/125+.1
    mass = (np.arange(n)<100).astype(float)
    print('cut',n,_cut_facts(_layout(score),mass,[.01])[.01])
    x = (np.arange(n)+1)/125
    print('groups',n,groups(x,mass,1.)[49],ratio_groups(x,mass,np.ones(n),1.)[49],
          'decile',np.quantile(x,.1),'median',np.median(x),'p99',np.quantile(x,.99))
