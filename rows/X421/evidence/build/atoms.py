"""Zero copies of the existing exact mixed and joint laws."""
from tests.unit import test_mtp_atoms as a, test_mtp_component_atoms as b, test_vector_density_route as v
import pandas as pd,numpy as np,warnings
from unittest.mock import patch
from cleverly.estimators.serialize import dumps,loads
warnings.simplefilter('ignore')
def pad(frame):
    return pd.concat([frame.assign(wt=1.),frame.iloc[:12].assign(wt=0.)],ignore_index=True)
def verify(z,f,labels,truth,eif,rows,point):
    saved=loads(dumps(z))
    for label in labels:
        k=('ey_policy' if point else 'ey_regimen')+'['+label+']'
        x=z.estimates[k]
        assert x.influence_curve.tobytes()==saved.estimates[k].influence_curve.tobytes()
        assert abs(x.psi-truth(label))<1e-10
        np.testing.assert_array_equal(x.influence_curve[-12:],0)
        np.testing.assert_allclose(x.influence_curve[rows]*(len(f)-12)/len(f),eif(label),atol=1e-10,rtol=0)
    print(type(z).__name__,len(labels),len(f),'exact',flush=True)
with patch.object(a.policy_module,'_ATOM_CHECK',False),a.mtp.exact_bins():
    f=pad(a.point_law.UNIT.frame())
    z=a.TMLE(policies=list(a.POINT_POLICIES.values()),ratio='density',outcome_learner=a.binary_law.CellMeans(),treatment_learner=a.multivalue.CellProbabilities(),cross_fit=False,g_bounds=(1e-8,1.-1e-8)).fit(f,outcome='Y',treatment='A',covariates=['W'],dose_atoms=(a.point_law.ATOM_DOSE,),weights='wt').single()
    verify(z,f,a.ATOM_LABELS,a.point_law.atom_truth,a.point_law.atom_eif,a.point_law.UNIT.first_row_of(),True)
    f=pad(a.law.frame())
    for engine in (a.LTMLE,a.SDR):
        z=engine(a.mtp.atom_regimens(('natural',*a.ATOM_LABELS)),reference='natural',**a._exact(engine,'density')).fit(f,dose_atoms=a.mtp.ATOMS,weights='wt',**a.COLUMNS)
        verify(z,f,a.ATOM_LABELS,lambda l:a.law.truth('ey_regimen['+l+']'),lambda l:a.law.eif('ey_regimen['+l+']'),a.law.first_row_of(),False)
with patch.object(a.policy_module,'_ATOM_CHECK',False),a.mtp.exact_bins(v.GRIDS):
    f=pad(b.geo.frame())
    labels=b.law.LABELS
    data=a.CausalData.from_frame(f,continuous_treatment=['D1','D2'],weights='wt',**v.GEO_COLUMNS)
    z=a.TMLE(policies=[b.joint(label) for label in labels],**v.density_settings()).fit(data,dose_atoms=b.law.ATOMS).single()
    verify(z,f,labels,b.law.truth,b.law.eif,b.law.first_row_of(),True)
    for engine in (a.LTMLE,a.SDR):
        plans={l:a.DynamicRegimen(l,(b.joint(l),)) for l in labels}
        z=engine(plans,reference=labels[0],**v.long_tests.settings(ratio='density')).fit(f,dose_atoms=b.law.ATOMS,weights='wt',**v.GEO_LONG_COLUMNS)
        verify(z,f,labels,b.law.truth,b.law.eif,b.law.first_row_of(),False)
with patch.object(a.policy_module,'_ATOM_CHECK',False):
    labels=('natural','flag gated')
    f=pad(v.long_law.mixed_frame('survival'))
    columns={**v.long_tests.COLUMNS,'weights':'wt'}
    x=v.fit_long(labels,'survival',frame=f,columns=columns)
    y=v.fit_long(labels,frame=f,columns={**columns,'outcome':{'event':['Y1','Y2']}})
    for t in (1,2):
        for l in labels:
            assert abs(x.psi(f'risk_regimen[{l} @ t={t}]')-y.psi(f'cif_regimen[{l}, event @ t={t}]'))<1e-12
    print('competing matches survival')
