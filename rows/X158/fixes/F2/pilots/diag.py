import sys
cand_name, rr = sys.argv[1], int(sys.argv[2])
sys.argv = ["run.py", cand_name, "logit", "2000", "0", "0", "0"]
exec(open("/tmp/claude-0/-home-user/82527caa-359b-5aaf-b864-f549ed39ef20/scratchpad/f2d/run.py").read())
seed = stream_seed(STUDY, "property_sample", "interval_calibration", "dose_logit_n2000", rr)
frame = law.l2_sample(2000, seed); STATE["frame"] = frame; STATE["true"] = False
lib_fit(frame); dens = CAP["density"]
w, v, a = frame.W.to_numpy(), frame.V.to_numpy(), frame.D.to_numpy()
nd = np.linspace(-1.25, 1.25, 11)
np.set_printoptions(precision=3, suppress=True, linewidth=200)
print("edges", np.round(dens.edges, 2))
for vv in (2,):
    for ww in (0, 1, 2):
        idx = np.flatnonzero((v == vv) & (w == ww))
        g = dens._density_on(idx[:1], nd)[0]; g0 = norm.pdf(nd - law.dose_mean(ww, vv))
        print(f"W={ww} V={vv} n={idx.size} doses in cell max {a[idx].max():.2f} min {a[idx].min():.2f}")
        print("  ratio", g / g0)
