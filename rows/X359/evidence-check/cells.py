import pandas as pd
d=pd.read_csv("/home/user/w/tmle/tests/canonical/few_cluster_point_estimands/properties.csv",low_memory=False)
m=d[d.cell.str.startswith("drtmle_known-projection_difference")&d.cell.str.endswith("__t_reference")].copy()
m["J"]=m.cell.str.extract(r"__j(\d+)__").astype(int); m["law"]=m.cell.str.split("__").str[1]; m["est"]=m.cell.str.extract(r"\[(.*?)\]")
print(sorted(m.J.unique()),m.law.unique(),m.est.unique())
for J in sorted(m.J.unique()):
    x=m[m.J==J]; print(J,len(x),"all-draw cov",x.all_draw_coverage.min(),x.all_draw_coverage.max(),"lower CI min",x.all_draw_ci_lower.min(),"passed",x.passed.sum(),"shown min",x.shown_draws.min(),"seratio up max",x.se_ratio_ci_upper.max())
print(m[m.J>=20][["est","law","J","all_draw_coverage","all_draw_ci_lower","se_ratio","se_ratio_ci_upper","passed"]].round(4).to_string())
