"""Seeded fit comparisons. Invoke from base twice (plain and frozen) and tmle once."""
from probes import G,native,tree,here,load_laws
import json,sys,hashlib,warnings
import numpy as np
import pytest
from cleverly.inference.influence import ParameterEstimate
from tests.unit import test_longitudinal_projection_pieces as panel,test_projection_pull_factors as point,test_replicate_projection_fits as rep,test_continuous_msm as dose,test_repeated_leverage as arm,test_projection_deciding_units as conditional,test_structural_nested_mean as structural,test_ipsi_e2e as ipsi,test_blip_projection_record as blip,test_score_assessment_tmle as score,test_drtmle_projection as dr,test_cde_projection as cde
from tests.studies import clustered_panel_laws as law, few_cluster_longitudinal_designs as D, few_cluster_longitudinal_msm as msm
load_laws()
from tests.studies import two_fold as S,two_fold_laws as laws
mode=sys.argv[1]
warnings.simplefilter("ignore")
def panel_fit(draw):
    name,j=("k2_l2_none_survival",11) if draw==5193 else ("k3_l2_censored_survival",12)
    d=law.DESIGNS_BY_NAME[name]
    return msm.fit_draw("ltmle_cross_fitted_estimated_identity",d,j,law.draw(d,j,"unequal40",D.draw_seed(name,"unequal40",j,draw,"property",msm.SEED),latent="scaled"))
def rows():
    cell=laws.CELLS["blip:cs"]
    return laws.fit(cell,laws.draw(cell.law,S.seed("gated","blip:cs",227)).frame,2,S.seed("gated","blip:cs",227,2,1),1)
def spy(p,j,n,**kw):
    first=G.REAL(p,j,n,**kw)
    raw=G.L.first_order_curve(p,j,n,kw.get("fixed"))
    a=G.stats(first,raw,kw)[-1]
    weights.append(float(a))
    if mode=="base":return first
    wanted=G.apply(first,raw,kw,a)
    if mode=="prototype":return wanted
    got=native(p,j,n,**kw)
    np.testing.assert_array_equal(got.curve,wanted.curve)
    return got
G.install(spy)
post=ParameterEstimate.__post_init__
def capture(self):
    post(self)
    estimates.append(self)
ParameterEstimate.__post_init__=capture
cases={**panel.CASES,**{"point "+k:lambda k=k:point._fit(point.frame.__wrapped__(),k,pytest.MonkeyPatch()) for k in point.CASES},
       **{"rep "+k:lambda k=k:rep.spread(rep.THIN,k) for k in rep.VARIANCES},
       **{"conditional "+k:lambda k=k:conditional.fit(conditional.draw(),**conditional.FORMS[k]) for k in conditional.FORMS},
       "dose":dose._fit,"arm":lambda:arm._fit(1,False),
       "structural":lambda:structural._fit(structural.laws.LAWS[next(iter(structural.TRUTH))]()),
       "ipsi":lambda:ipsi._constant_fit(ipsi.panel.__wrapped__(),5.,regimens=ipsi.THREE_TILTS,msm=ipsi._log_delta_msm("identity")),
       "blip":lambda:blip._fit(censoring=True),"score":lambda:score.paired("difference"),"dr":lambda:dr.law_p_fit(dr.law_p(2000,dr.LAW_P_SEED)),
       "cde":lambda:cde.exact_fit(1,"difference"),"227":rows,**{str(d):lambda d=d:panel_fit(d) for d in (33547,5193,33467)}}
def digest(data):
    return hashlib.sha256(json.dumps(data).encode()).hexdigest()
out={}
for name,run in cases.items():
    weights=[];estimates=[]
    result=run()
    def values(e):
        return [e.name,float(e.psi).hex(),float(e.plugin_std_error).hex(),*[float(x).hex() for x in ((e.std_error,*e.ci) if e.supplies_inference else ())],str(e.inference),str(getattr(e.support,'label',None))]
    vals=[values(e) for e in estimates]
    row=[len(vals),len(weights),sum(a<1 for a in weights),digest([v[:2] for v in vals]),digest(vals)]
    out[name]=row
    print(name,*row[:3],flush=True)
    if name.isdigit():
        for k,e in result.estimates.items():
            if e.supplies_inference: print(k,e.psi,e.std_error,e.ci,e.reference_df)
(here/(mode+'.json')).write_text(json.dumps(out,indent=1)+'\n',newline='\n')
if mode=='build':
    base,prototype=[json.loads((here/(k+'.json')).read_text()) for k in ('base','prototype')]
    assert out==prototype
    for k,v in out.items():
        assert base[k][:4]==v[:4] and (v[2] or base[k]==v), k
    print("matched",len(out),"fits",sum(v[0] for v in out.values()),"records",sum(v[1] for v in out.values()),"calls",sum(v[2] for v in out.values()),"active")
