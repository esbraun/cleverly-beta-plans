import sys, json, time
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/Fix-18/stage4"); sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/Fix-18/stage5")
import run4, riesz
basis, n, rep = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
run4.ARMS["x"] = (n, "stage3" if n == 8000 else "stage2", "correct", "oracle", ("natural", "scale at 2"))
orig = run4.estimator
def est(arm):
    e = orig(arm); e.treatment_learner = riesz.RieszRatio(basis=basis); return e
run4.estimator = est
fr = run4.frame_for("x", rep); t = time.time(); res = run4.fit("x", fr); r = run4.record("x", rep, fr, res, time.time() - t)
c = r["contrasts"]["scale at 2"]
print(basis, n, rep, "curve/v0 %.3f" % (c["curve_var"] / c["var_d0"]), "bands", [round(b[4] / b[3], 3) for b in r["bands"]], "l2 %.4f" % r["ratio_l2"], "sec %.1f" % r["seconds"], "lam", res.fits is not None)
