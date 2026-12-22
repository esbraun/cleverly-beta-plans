"""X231 paired probe: `spline_k2_r11` of snmm_few_folds, first-order against corrected curves.

Refits the first DRAWS committed draws of each cell. The first-order interval of the same fit is
rebuilt from `psi_curve` and must reproduce the committed bounds, which shows that the draws and
the unchanged path are the study's. The width ratio by k_eff is then applied to every committed row.
"""
import sys, warnings, json
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
sys.path.insert(0, '/home/user/cleverly-tmle')
import numpy as np, pandas as pd
from cleverly.inference.influence import influence_variance, median_estimates
from cleverly.longitudinal import StructuralNestedMean
from tests.studies import snmm_cell_floor as F, snmm_few_folds as S
ROOT = '/home/user/cleverly-tmle/tests/canonical/snmm_few_folds/primary/kept/'
ARM = sys.argv[1]; DRAWS = int(sys.argv[2])
TUNE = pd.read_csv('/home/user/cleverly-tmle/tests/canonical/snmm_cell_floor/tune/tuning.csv').set_index(['law', 'n', 'band'])
def one(row):
    law, n, gen, draw = row['law'], row['n'], row['gen_band'], row['draw']
    data, seed = S.draw_data('primary', law, n, gen, draw, float(TUNE.loc[(law, n, gen), 'c']))
    arm, spec = S.ARM[ARM], S.LAWS[law]
    model = StructuralNestedMean(dict(spec.regimens) if spec.regimens is not None else None,
        reference=spec.reference, blip_features=dict(spec.blip_features), n_folds=arm.n_folds,
        repeats=arm.repeats, random_state=seed, **F.learners(arm.learner))
    with warnings.catch_warnings(), S._few_fold_hook(arm):
        warnings.simplefilter('ignore')
        r = model.fit(data, family='gaussian', **spec.columns(), **spec.fit_kwargs)
    index = [k for k in r if k.startswith('blip[')]
    # psi_curve columns: node, feature, level; the estimates list node, level, feature.
    order = []; at = 0
    for t in (1, 2):
        p, d = np.asarray(r.blip(t)).shape
        order += (at + np.arange(p * d).reshape(p, d)).T.ravel().tolist(); at += p * d
    column = dict(zip(index, order))[spec.target]
    pure = []
    for part in r.repeats:
        c = part.psi_curve[:, column]
        pure.append({spec.target: replace(part.estimates[spec.target], influence_curve=c, variance=influence_variance(c))})
    old = median_estimates(pure)[spec.target]; new = r[spec.target]
    return dict(law=law, n=n, band=row['band'], draw=draw, k_eff=row['k_eff'], truth=spec.truth,
        gap=max(abs(old.ci[0] - row['ci_lower']), abs(old.ci[1] - row['ci_upper'])),
        old_lo=old.ci[0], old_hi=old.ci[1], new_lo=new.ci[0], new_hi=new.ci[1], psi=new.psi)
if __name__ == '__main__':
    kept = pd.read_csv(ROOT + ARM + '.csv.gz')
    kept = kept[(kept.credited == 1) & kept.band.isin(['5-10', '10-20'])] if (kept.credited == 1).any() else kept
    kept = kept[kept.band.isin(['5-10', '10-20'])]
    pick = kept.sort_values('draw').groupby(['law', 'n', 'band']).head(DRAWS)
    with ProcessPoolExecutor(4) as ex: out = pd.DataFrame(ex.map(one, pick.to_dict('records'), chunksize=4))
    out.to_csv(f'{ARM}.csv', index=False)
    out['ratio'] = (out.new_hi - out.new_lo) / (out.old_hi - out.old_lo)
    print('fits', len(out), 'largest gap to the committed bounds', out.gap.max(), 'median gap', out.gap.median())
    fit = np.polyfit(1 / out.k_eff, out.ratio, 1); print('width ratio ~', fit, out.groupby('band').ratio.describe().round(4))
    for band, g in kept.groupby('band'):
        ratio = np.polyval(fit, 1 / g.k_eff)
        truth = g.law.map({k: v.truth for k, v in S.LAWS.items()})
        lo = g.estimate - (g.estimate - g.ci_lower) * ratio; hi = g.estimate + (g.ci_upper - g.estimate) * ratio
        cells = pd.DataFrame(dict(law=g.law, n=g.n, old=(g.ci_lower <= truth) & (truth <= g.ci_upper), new=(lo <= truth) & (truth <= hi)))
        by = cells.groupby(['law', 'n'])[['old', 'new']].mean()
        print(band, 'rows', len(g), 'coverage committed', round(cells.old.mean(), 4), 'projected', round(cells.new.mean(), 4), '\n', by.round(4).T.to_string())
