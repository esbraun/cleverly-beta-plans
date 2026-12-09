import json, sys, glob, numpy as np
from tests.studies import stratified_alternating_law as law
F = "/tmp/claude-0/-home-user/82527caa-359b-5aaf-b864-f549ed39ef20/scratchpad/f2p/"
SETS = {("logit", 2000): ["logit2000.jsonl"], ("logit", 8000): ["logit8000a.jsonl", "logit8000b.jsonl"],
        ("identity", 8000): ["id8000a.jsonl", "id8000b.jsonl"]}
CELL = {"msm[(intercept)]": "marg int", "msm[a]": "marg a"}
for s in (0, 1, 2):
    CELL[f"msm[(intercept)][V={s}]"] = f"v{s} int"; CELL[f"msm[a][V={s}]"] = f"v{s} a"

def stats(e, se, t):
    e, se = np.asarray(e), np.asarray(se); R = e.size; sd = e.std(ddof=1)
    z = (e - t) / se; cov = np.mean(np.abs(z) <= 1.96)
    ratio = se.mean() / sd
    # MCSE of SE ratio: delta method approx sd/sqrt(2(R-1)) relative
    return dict(R=R, cov=cov, cov_mcse=np.sqrt(cov * (1 - cov) / R), ratio=ratio,
                ratio_mcse=ratio / np.sqrt(2 * (R - 1)), bias=(e.mean() - t) / sd,
                bias_mcse=1 / np.sqrt(R), sdz=z.std(ddof=1))

for (link, n), files in SETS.items():
    rows = []
    for f in files:
        try: rows += [json.loads(l) for l in open(F + f)]
        except FileNotFoundError: pass
    if not rows: continue
    truth = law.l2_truths(link)
    sec = np.median([r["hazard"]["sec"] for r in rows])
    shift = max(abs(r["hazard"]["shift"] or 0) for r in rows)
    tg = [r for r in rows if "trueg" in r]
    print(f"\n=== {link} n={n}: hazard R={len(rows)}, trueg R={len(tg)}, median sec {sec:.1f}, max shift {shift:.2e}")
    print(f"{'cell':9s} | {'HAZARD TMLE: cov':>17s} {'SEratio':>13s} {'bias/sd':>13s} | {'os(ghat) ratio':>14s} {'corrIC ratio':>12s} | "
          f"{'TRUE-g TMLE cov':>15s} {'SEratio':>13s} {'bias/sd':>8s} | {'os(g0) ratio':>12s} {'np-tm(g0)':>9s} | {'haz same-draw':>13s}")
    for name, lab in CELL.items():
        t = truth[name]
        h = stats([r["hazard"][name][0] for r in rows], [r["hazard"][name][1] for r in rows], t)
        osh_e = np.array([r["os_hat"][name][0] for r in rows]); osh_se = np.array([r["os_hat"][name][1] for r in rows])
        osh_c = np.array([r["os_hat"][name][2] for r in rows])
        osh = stats(osh_e, osh_se, t); oshc = stats(osh_e, osh_c, t)
        line = (f"{lab:9s} | {h['cov']:.3f}({h['cov_mcse']:.3f}) {h['ratio']:.3f}({h['ratio_mcse']:.3f}) {h['bias']:+.3f}({h['bias_mcse']:.3f}) | "
                f"{osh['ratio']:14.3f} {oshc['ratio']:12.3f} |")
        if tg:
            g = stats([r["trueg"][name][0] for r in tg], [r["trueg"][name][1] for r in tg], t)
            o = stats([r["os_true"][name][0] for r in tg], [r["os_true"][name][1] for r in tg], t)
            ntm = np.array([r["tm_true"][name] for r in tg])
            ntm_ratio = np.mean([r["trueg"][name][1] for r in tg]) / ntm.std(ddof=1)
            hs = stats([r["hazard"][name][0] for r in tg], [r["hazard"][name][1] for r in tg], t)
            line += (f" {g['cov']:.3f}({g['cov_mcse']:.3f}) {g['ratio']:.3f}({g['ratio_mcse']:.3f}) {g['bias']:+.3f}   | "
                     f"{o['ratio']:12.3f} {ntm_ratio:9.3f} | {hs['ratio']:13.3f}")
        print(line)
    # pooled
    zs = np.array([[(r["hazard"][k][0] - truth[k]) / r["hazard"][k][1] for k in CELL] for r in rows])
    print(f"pooled hazard: sd z {zs.std(ddof=1):.3f}  cov {np.mean(np.abs(zs) <= 1.96):.3f}")
    if tg:
        zt = np.array([[(r["trueg"][k][0] - truth[k]) / r["trueg"][k][1] for k in CELL] for r in tg])
        print(f"pooled trueg:  sd z {zt.std(ddof=1):.3f}  cov {np.mean(np.abs(zt) <= 1.96):.3f}")
        # paired difference hazard - trueg in SE units
        for name, lab in CELL.items():
            d = np.array([r["hazard"][name][0] - r["trueg"][name][0] for r in tg])
            sdh = np.std([r["hazard"][name][0] for r in tg], ddof=1); sdt = np.std([r["trueg"][name][0] for r in tg], ddof=1)
            seh = np.mean([r["hazard"][name][1] for r in tg]); set_ = np.mean([r["trueg"][name][1] for r in tg])
            print(f"   {lab:9s} sd(haz)={sdh:.4f} sd(trueg)={sdt:.4f} meanSE haz={seh:.4f} trueg={set_:.4f} sd(diff)/sd(trueg)={d.std(ddof=1)/sdt:.3f} corr={np.corrcoef([r['hazard'][name][0] for r in tg],[r['trueg'][name][0] for r in tg])[0,1]:.3f}")
    # density error
    print("density ghat/g0 (mean over fits of per-fit statistic; max/min are over fits of per-fit extremes)")
    for s in ("v0", "v1", "v2"):
        d = [r["derr"][s] for r in rows]
        f = lambda k, agg=np.mean: agg([x[k] for x in d])
        print(f"  {s}: obs med {f('obs_med'):.3f} min {f('obs_min'):.3f} (worst {f('obs_min', np.min):.3f}) max {f('obs_max'):.3f} (worst {f('obs_max', np.max):.3f}) "
              f"1/g-weighted mean|log r| {f('obs_wmean_abslog'):.3f} 1/g-weighted g0/ghat {f('obs_w_inv_ratio'):.3f} | "
              f"nodes med {f('node_med'):.3f} min {f('node_min'):.3f} max {f('node_max'):.3f} (worst {f('node_min', np.min):.3f}/{f('node_max', np.max):.3f}) mean|log r| {f('node_mean_abslog'):.3f}")
