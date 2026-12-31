"""Summarize complete paired checkpoints. Check the independent replay by id."""
from pathlib import Path
import pandas as pd

here=Path(__file__).parent
for core in ('Haswell','Sandybridge'):
    print(core)
    for prefix in ('amend','default'):
        path=here/(prefix+'-'+core+'.csv')
        data=pd.read_csv(path)
        sizes=[800,400,400,500,1000,400,1000,1000,1000,1000,1000]
        expected=dict(enumerate(sizes)) if prefix=='amend' else {0:100,3:100}
        assert data.groupby('law').size().to_dict()==expected
        # All fits must complete to identify both earlier refusal sets by nesting.
        assert data.status.eq('ok').all() and data.covered.isin([0.,1.]).all()
        for j,g in data.groupby('law'):
            assert list(g.seed)==list(range(len(g)))
            old=g.gap>1e-8
            rescue=g.k>0
            a=g[rescue]
            print(prefix,j,len(g),'main/r1/r2',len(a),sum(old),0,
                  'covered %d/%d, extra %d/%d, SE/SD %.3f, max SE %.3g vs %.3g'%(
                      a.covered.sum(),len(a),g[old].covered.sum(),sum(old),
                      a.se.mean()/a.err.std(),a.se.max(),g[~rescue].se.max()))
        if prefix=='default': continue
        x=data[data.law<3]
        y=pd.read_csv(here/('optima-'+core+'.csv'))
        assert x[['law','seed','k']].equals(y[['law','seed','blocks']].rename(columns={'blocks':'k'}))
        print('blocks',y.blocks.sum(),'max error',y.error.max(),'target gap',y.gap.max(),
              'max expansion gap',x.gap.max(),'max input sensitivity',x.noise.max())
        print('main / r1 / covered extra',sum(x.k>0),sum(x.gap>1e-8),x[x.gap>1e-8].covered.sum())
