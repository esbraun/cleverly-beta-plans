import warnings
from cleverly.estimators.serialize import dumps,loads
from cleverly._cautions import variance_refit
from tests.studies import clustered_panel_laws as L, few_cluster_longitudinal_designs as S

d=L.DESIGNS[0]
warnings.simplefilter("ignore")
for tag in "base reverse zero scaled limits repeat constant empty iid refit".split():
    f=L.draw(d,20,"equal40",418927650000000123)
    f["w"]=1.
    if tag=="reverse": f=f.iloc[::-1].reset_index(drop=True)
    if tag in ("zero","scaled"): f["w"]=(f[L.ID]!=f[L.ID].iloc[0])*(1000. if tag=="scaled" else 1.)
    if tag=="constant": f["Y"]=1
    if tag=="empty": f["A1"]=1
    m=S.subject(d,20,S.FAMILIES[int(tag=="repeat")],"estimated",
                repeats=2 if tag=="repeat" else 1,g_bounds=(.48,1.) if tag=="limits" else "auto")
    def fit():
        return m.fit(f,id=None if tag=="iid" else L.ID,weights="w" if tag in ("zero","scaled") else None,**L.columns(d))
    try:
        if tag=="refit":
            with variance_refit(): result=fit()
        else: result=fit()
        k="ey_regimen[rule]"
        x=result.estimates[k]
        if tag=="repeat":
            for part in result.repeats:
                u=part.estimates[k]
                print("split",u.effective_clusters,u.plugin_std_error,u._readings)
        print(tag,x.plugin_std_error,x.psi,x.effective_clusters,x.estimand_floor,x.supplies_inference,
              [c.code for c in x.cautions],x._readings)
        if tag=="base":
            y=loads(dumps(result)).estimates[k]
            assert (x.psi,x.ci,x.cautions)==(y.psi,y.ci,y.cautions)
            v=result.contrast(lambda a:a[0]-a[1],[k,"ey_regimen[never]"])
            print("saved and derived",v.psi,v.effective_clusters,v.cautions)
    except Exception as e:
        if tag!="empty" or type(e).__name__!="LongitudinalError": raise
        print(tag,type(e).__name__,str(e)[:140])
