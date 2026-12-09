"""p64: make_team_readmission / team_readmission_truth independent check (group C)."""
import numpy as np
from cleverly.datasets import make_team_readmission, team_readmission_truth
ex = lambda x: 1/(1+np.exp(-x))
def sim(n_teams, size, seed, plan=None):
    rng = np.random.default_rng(seed); n = n_teams*size; team = np.arange(n)//size
    al = (rng.random(n) < 0.35).astype(float); r = rng.standard_normal(n)
    po = ex(-0.2 + 0.4*al + 0.7*r)
    o = (rng.random(n) < po).astype(float) if plan is None else np.full(n, plan[0])
    f30 = (rng.random(n) < ex(2.4 - 0.3*r + 0.3*o)).astype(float)
    e = (rng.random(n) < ex(-1.7 + 0.3*al + 0.8*r - 0.5*o)).astype(float)
    c = (rng.random(n) < ex(-0.4 + 0.5*r + 1.0*o + 0.6*e)).astype(float) if plan is None else np.full(n, plan[1])
    st = (rng.random(n) < ex(2.4 - 0.2*r + 0.3*c)).astype(float)
    f90 = np.where(e == 1, 1.0, st)
    u = np.where(rng.random((n_teams, 2)) < 0.5, -1.0, 1.0)[team, o.astype(int)]
    p = ex(-1.5 + 0.3*al + 0.7*r - 0.3*o - 0.5*c)
    y = np.where(e == 1, 1.0, (rng.random(n) < p + 0.95*u*np.minimum(p, 1-p)).astype(float))
    s30 = f30 == 1; s90 = s30 & (f90 == 1)
    return dict(team=team.astype(float), lives_alone=al, discharge_risk=r, offer=o, followed_30=f30,
                readmitted_30=np.where(s30, e, np.nan), call=np.where(s30, c, np.nan),
                followed_90=np.where(s30, f90, np.nan), readmitted_90=np.where(s90, y, np.nan)), y
out = []
def P(*a):
    s = " ".join(str(x) for x in a); print(s); out.append(s)
fr, truth = make_team_readmission(n_teams=25_000, team_size=40, seed=3)
N = len(fr); sm, _ = sim(25_000, 40, 33)
P(f"== law check n={N} (25000 teams x 40)")
for k in sm:
    if k == "team": continue
    g = fr[k].to_numpy(); s = sm[k]; g = g[~np.isnan(g)]; s = s[~np.isnan(s)]
    # cluster-robust-ish: inflate SE by 2 for readmitted_90 (team latent)
    se = np.sqrt(g.var()/len(g) + s.var()/len(s)) * (2 if k == "readmitted_90" else 1)
    P(f"{k}: gen={g.mean():.5f} (n={len(g)}) sim={s.mean():.5f} (n={len(s)}) z={(g.mean()-s.mean())/se:.2f}")
m = (fr.readmitted_30 == 0) & fr.readmitted_90.notna()
P(f"E[readmitted_90|r30=0,observed]: gen={fr.readmitted_90[m].mean():.5f} sim={np.nanmean(sm['readmitted_90'][(sm['readmitted_30'] == 0)]):.5f}")
P("readmitted_30=1 => readmitted_90 in {1, nan}:", bool(((fr.readmitted_30 == 1) & (fr.readmitted_90 == 0)).sum() == 0))
P("team sizes all 40:", bool((fr.groupby('team').size() == 40).all()))
P("== truth check (MC, 100000 teams x 40 = 4e6, team latent included)")
for label, plan in {"always": (1., 1.), "never": (0., 0.), "offer_only": (1., 0.)}.items():
    zs = []; ms = []
    for sd in (101, 202):
        _, y = sim(100_000, 40, sd, plan)
        # team-clustered SE
        tm = y.reshape(100_000, 40).mean(1); se = tm.std()/np.sqrt(100_000)
        ms.append(y.mean()); zs.append((y.mean()-truth[f"ey_regimen[{label}]"])/se)
    P(f"ey_regimen[{label}]: truth={truth[f'ey_regimen[{label}]']:.6f} mc={ms} gap/SE={[round(z,2) for z in zs]}")
_, ya = sim(100_000, 40, 303, (1., 1.)); _, yn = sim(100_000, 40, 303, (0., 0.))
d = (ya-yn).reshape(100_000, 40).mean(1); k = "ate_regimen[always vs never]"
P(f"{k}: truth={truth[k]:.6f} mc={d.mean():.6f} gap/SE={(d.mean()-truth[k])/(d.std()/np.sqrt(100_000)):.2f} id_err={truth[k]-(truth['ey_regimen[always]']-truth['ey_regimen[never]']):.1e}")
_, y01 = sim(100_000, 40, 404, (0., 1.)); t01 = team_readmission_truth(0.0, 1.0); tm = y01.reshape(100_000, 40).mean(1)
P(f"team_readmission_truth(0,1): truth={t01:.6f} mc={y01.mean():.6f} gap/SE={(y01.mean()-t01)/(tm.std()/np.sqrt(1e5)):.2f}")
P("nodes 64 vs 128:", abs(team_readmission_truth(1.0, 1.0) - team_readmission_truth(1.0, 1.0, nodes=128)))
# IPW on the generator's own large data: known offer, call, and censoring chances
f = fr; al = f.lives_alone.to_numpy(); r = f.discharge_risk.to_numpy(); o = f.offer.to_numpy(); f30 = f.followed_30.to_numpy()
e = f.readmitted_30.to_numpy(); c = f.call.to_numpy(); f90 = f.followed_90.to_numpy(); y = f.readmitted_90.to_numpy()
for label, (a1, a2) in {"always": (1, 1), "never": (0, 0), "offer_only": (1, 0)}.items():
    po = ex(-0.2 + 0.4*al + 0.7*r); g1 = np.where(o == 1, po, 1-po); pf30 = ex(2.4 - 0.3*r + 0.3*o)
    pc = ex(-0.4 + 0.5*r + 1.0*o + 0.6*np.nan_to_num(e)); g2 = np.where(c == 1, pc, 1-pc)
    pf90 = np.where(e == 1, 1.0, ex(2.4 - 0.2*r + 0.3*np.nan_to_num(c)))
    ok = (o == a1) & (f30 == 1) & (c == a2) & (f90 == 1)
    w = np.where(ok, 1/(g1*pf30*g2*pf90), 0.0); yy = np.where(ok, np.nan_to_num(y), 0.0)
    est = (w*yy).mean(); tm = (w*yy).reshape(-1, 40).mean(1); se = tm.std()/np.sqrt(len(tm))
    P(f"IPW ey_regimen[{label}]: truth={truth[f'ey_regimen[{label}]']:.5f} ipw={est:.5f} gap/SE(team-clustered)={(est-truth[f'ey_regimen[{label}]'])/se:.2f}")
P("docstring -0.1301:", round(truth["ate_regimen[always vs never]"], 4))
P("seed reproducible:", make_team_readmission(5, 10, seed=4)[0].equals(make_team_readmission(5, 10, seed=4)[0]))
P("truth invariant:", make_team_readmission(5, 10, seed=4)[1] == make_team_readmission(7, 3, seed=9)[1])
P("keys:", sorted(truth))
open("/home/user/cleverly-beta-plans/rows/X183/probes/out/p64_readmission.txt", "w").write("\n".join(out) + "\n")
