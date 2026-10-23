import sys, pandas as pd, numpy as np
d = pd.concat([pd.read_csv(f) for f in sys.argv[1:]])
d = d[d.fail.isna()]
piv = d.pivot_table(index="r", columns="arm", values="error")
piv = piv.dropna()
R = len(piv); print("complete paired reps", R)
SD = piv["c_glm_fw"].std() if "c_glm_fw" in piv else piv.iloc[:,0].std()
print("common SD scale (glm fw SD) %.4f" % SD)
rows = []
for arm in piv:
    e = piv[arm]; sub = d[d.arm == arm]
    rows.append((arm, e.mean(), e.std(), e.mean()/e.std(), 1/np.sqrt(R), (sub.exit=="cap").mean(), sub.rounds.median(), sub.seconds.mean(),
                 ((sub.error.abs()) < 1.96*sub.se).mean(), sub.se.mean()/e.std()))
print(pd.DataFrame(rows, columns=["arm","mean","sd","std_bias","~se","cap_share","med_rounds","sec","cover","se_ratio"]).round(4).to_string(index=False))
base = "a_spline5_fw"
print("\npaired differences vs", base, "(in units of SD of arm a)")
for arm in piv:
    if arm == base: continue
    diff = piv[base] - piv[arm]
    print("%-16s mean %.5f se %.5f  -> %.3f +/- %.3f SD   corr %.3f" % (arm, diff.mean(), diff.std()/np.sqrt(R),
          diff.mean()/piv[base].std(), diff.std()/np.sqrt(R)/piv[base].std(), np.corrcoef(piv[base], piv[arm])[0,1]))
a = d[d.arm == base]
print("\narm a by exit:"); print(a.groupby("exit").error.agg(["mean","std","count"]))
for arm in ["b_spline5_pool","d_spline12_fw","e_sqglm5_fw","f_glmsg5_fw"]:
    x = d[d.arm == arm]
    if len(x): print(arm, x.groupby("exit").error.agg(["mean","count"]).to_dict())
