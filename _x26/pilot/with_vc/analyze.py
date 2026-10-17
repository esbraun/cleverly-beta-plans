import sys, pickle, numpy as np, pandas as pd
import tests.studies.omitted_variable_bound_plugin_properties as P
import tests.studies.omitted_variable_bound_plugin as S
R = int(sys.argv[1])
d = pickle.load(open(f"pilot_{R}.pkl", "rb"))
rows = pd.DataFrame(d["rows"]); rows["requested_replicates"] = R
surv = rows.groupby("cell")["replicate"].nunique()
rows["failed_replicates"] = rows["cell"].map(R - surv).astype(int)
rows = rows.loc[:, list(P.REPLICATE_COLUMNS)]
pd.set_option("display.width", 250, "display.max_columns", 50, "display.max_rows", 500)
# own table
out = []
for cell, g in rows.groupby("cell"):
    sd = g["estimate"].std(ddof=1)
    out.append(dict(cell=cell, n=len(g), refused=R-len(g), coverage=g["covered"].mean(), se_ratio=g["std_error"].mean()/sd,
                    rms_ratio=np.sqrt((g["std_error"]**2).mean())/sd, role=g["role"].iloc[0]))
own = pd.DataFrame(out).set_index("cell").loc[list(S.PROPERTY_CELLS["interval_calibration"])]
own.to_csv("own.csv")
try:
    summary = P.summarize_properties(rows)
    summary.to_csv("summary.csv", index=False)
    print(summary.columns.tolist())
except Exception as e:
    import traceback; traceback.print_exc()
print(own.round(4).to_string())
# refusals
ref = pd.DataFrame(d["refused"], columns=["scenario","token","replicate","message"])
print("refusals", len(ref))
if len(ref):
    ref["key"] = ref["message"].str.extract(r"refused: (\w+)")[0].fillna(ref["message"])
    print(ref.groupby(["scenario","token","key"]).size().to_string())
nu = pd.DataFrame(d["nu2"])
nu.to_csv("nu2_rows.csv", index=False)
def read(g):
    e=g["estimate"].to_numpy(); se=g["std_error"].to_numpy(); t=g["truth"].iloc[0]
    sd=e.std(ddof=1); 
    re=g["raw_estimate"].to_numpy(); rse=g["raw_std_error"].to_numpy(); rsd=re.std(ddof=1)
    return pd.Series(dict(n=len(g), coverage=(np.abs(e-t)<=S.TWO_SIDED*se).mean(), bias_sd=(e.mean()-t)/sd, se_ratio=se.mean()/sd,
        raw_coverage=(np.abs(re-t)<=S.TWO_SIDED*rse).mean(), raw_bias_sd=(re.mean()-t)/rsd, raw_se_ratio=rse.mean()/rsd, corr=g["correction"].mean()))
print(nu.groupby(["scenario","parameter"]).apply(read).round(3).to_string())
