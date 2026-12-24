**Verdict: amend then implement.** The correction and the df are derived correctly. Two parts of the plan are not: the hazard row of the piece table, and what the study can see. Rev 2 should be re-reviewed on findings 1 and 2 before any code.

# X319 plan review 1

Plan rev 1 read at plans `03fab571`, code at cleverly-tmle `f82cf47f`. 2026-12-24. Counts: **2 blockers, 7 majors, 7 minors, 1 nit**.

`I`, `C`, `M`, `B`, `S`, `T` are the plan's abbreviations. `E` is `src/cleverly/estimators/base.py`, `H` is `src/cleverly/longitudinal/hazard.py`, `R` is
`src/cleverly/_support_rows.py`. Every number below comes from a script in the appendix, run with `/home/user/wt318/.venv/bin/python` beside copies of the pilot files.

## Verified claims

| claim | verdict |
| --- | --- |
| `A_g W_g A_g' = V_g` with the principal root | right. `A = Om^(1/2) N^(1/2) Om^(-1/2)` with `N = Om^(-1/2) V_g Om^(-1/2)`, so `A Om A' = V_g` and `A^2 = V_g Om^-1` |
| equivariance under a recoding | right: `R` goes to `P R P^-1`, and the principal root commutes with similarity |
| equal weights give X231's root; one row with R = 1 gives `(1 - 2d'u + d'Cd)^(-1/2)` | right |
| "its square, averaged over the rows, is the unbiased level" of the arm rule | wrong as written (finding 17) |
| pieces are uncorrelated, so their variances add | right for a TMLE. Not for a `DRTMLE` (finding 10) |
| nodes do not mix, `LTMLE(msm=)` iterated mean | right for constant `v` and the identity link: `M:640-760` fits every live cell on the shared `phi_c` with weight `w h_c clever`, so node s absorbs `phi_c' eps` |
| the point fluctuation's movement of the contrast can be left out | acceptable, and conservative (finding 11) |
| piece table: point fluctuation, MSM, both projection scales (`I:5612`, `I:5785`) | right |
| piece table: continuous dose, projection residual only | right: `I:5735` reads the initial residual, and the projection is solved at the targeted fit |
| piece table: `SDR(msm=)`, `IPSI(msm=)` | right: `M:1164` solves only the projection, on the whole transform |
| piece table: `BlipProjection` later nodes | right: two-block design, `B:477`, and the map `D^a - D^r` |
| piece table: the pre-node bracket | approximate, as the plan says. `_prefix.py` solves one equation a component a node, and the coefficient solves the projection of the stage means |
| piece table: hazard | **wrong** (finding 1) |
| the cited lines of `I`, `C`, `M`, `B`, `S`, `T`, `effect_curves.py`, `longitudinal/estimator.py`, `_strata.py`, `methods.py` | open and correct |
| "every supported projection row is unclustered" | **wrong** (finding 3) |
| sources: X318 section 2, X151 `sources-1.md` line 13, X313 scope | say what the plan says |
| pass probabilities of the coverage gates | reproduced. The control figure is incomplete (finding 13) |
| study counts: 480,000, 80,000 and 130,000 fits; 44 and 80 thin rows | right |

## Blockers

### 1. A hazard working model does not solve one equation a node

The plan gives `LTMLE(msm=)` "iterated mean and hazard" one residual piece a node, each solving its own q equations. The iterated mean does. The hazard fit does not: `target_hazard_msm` (`H:4864`) runs one
`walk_curve` (`H:4111`) on `MSMTargets` (`H:3910`), whose scores are sums over all nodes, for all causes together. The walk moves the logits along the clever covariate itself, so its pull design is `v` times that covariate and not `v phi_c`.

On one n = 2,000 draw of the registered `survival` law, the solved score of each of the four coefficients over its root sum of squares (`hz.py`):

| sum over | (1) | (2) | (3) | (4) |
| --- | --- | --- | --- | --- |
| all nodes | 0.000 | 0.000 | 0.000 | 0.000 |
| node 1 | -0.223 | -0.387 | -0.216 | -0.007 |
| node 2 | 0.414 | 0.516 | 0.426 | 0.026 |
| node 4 | -0.409 | -0.600 | -0.412 | -0.072 |

So `s^_g = s_g - L_g sum s_h` is false for a node piece, and the correction prices T solved equations where the fit solves one. No study cell fits a hazard model, so nothing would show it. `G60.survival` and `G60.competing` are supported rows.

*Fix.* One piece for the walk, with R = nodes by causes, q = causes by terms, `U` the covariate the score uses and `D = v` times the same covariate. Add the pull witness of section 4 on `target_hazard_msm`, with "one piece a node" as a mutation that must fail. Add a thin hazard cell to the study.

### 2. The study cannot see the projection-residual piece, nor the pre-node approximation

The laws make the contrast exactly linear in the feature: `0.8 + 0.6 V` for the point law, `0.6 + 0.5 R` for the node-2 blip. Outcome learners hold the truth. The residual `tau(W) - phi' beta` is then zero at the truth. It is what CLAUDE.md calls a component that vanishes at the truth.
Share of the projection piece in the working variance of the thin coefficient, on the plan's `packed` design (`share.py`, 8 fits a line):

| estimator | median share | largest |
| --- | --- | --- |
| difference, continuous | 0.0005 | 0.0016 |
| difference, binary | 0.0005 | 0.0028 |
| log ratio, binary | 0.0012 | 0.0033 |
| blip at node 2, feature R (pilot law, three fits) | 0.0021 | 0.0024 |
| MSM, V | 0.10 to 0.12 | 0.15 |

A wrong or missing correction of that piece passes every gate of `rows_binary`, `rows_weighted`, `packed`, `packed_ratio` and `packed_blip`. In `blip_censored` the bracket `w phi (gamma* - phi' beta)` is zero too, so the red reading "the pre-node approximation of section 2"
can never occur, and a green cell would license an approximation it did not test. The pilot has the same gap, because its contrasts are linear in the feature as well.

*Fix.* Let the contrast vary with a covariate that is not a feature: for example `A (0.8 + 0.6 V + 1.2 W)`, and in the blip `A2 (0.6 + 0.5 R + 1.2 L2)`, with the outcome learner holding those terms. Declare a floor for the projection piece's share (at least 0.2 of the thin coefficient's working variance), and let the design test compute it.
Truths stay exact, because W and L2 are independent of the thin feature. Repeat the pilot readings on the new laws. `packed_blip` also fits the last node only. Add a node-1 blip, so that a later-node piece and its map are exercised.

## Majors

### 3. A clustered projection row is supported, and the plan says there is none

`T49.clustered` is a supported row (`kinds` point, wald and band, at least 800 equal clusters, `R:3820`, `R:3864`). Section 5 says "every supported projection row is unclustered" and "clustered projections match no row", and open question 1 rests on it. A thin coefficient of a fit it covers now sets `reference_df`, so
`_support.py:4224` gives it the kind `wald_t`, which the row does not license. It would turn from supported to experimental, and the plan does not say so. The list also omits the other suffixed rows of `T49` and `T50` (strata, repeats, in sample, arms, missing, intermediate, pooled, known, `drtmle.known`).

The unclustered side has the opposite fault. The new field `deciding_df` leaves `reference_df` at `None`, so a Student t at 25 df reads as kind `wald` and stays supported on rows whose studies measured a normal reference.

*Fix.* List the rows from the registry. State the outcome for `T49.clustered`: experimental for a thin estimate, or `wald_t` licensed by a gated cell of 800 equal clusters. Give an unclustered deciding t the kind `wald_t`, and license it only where a cell measured it (finding 4).

### 4. The thin estimates that stay supported are mostly the ones the study does not gate

Seven of the ten gated thin coefficients are clustered on 200 clusters and match no row. Unclustered thin coefficients read `supported` from a row count of 24 up. The gated evidence for them is `rows_binary`, `rows_weighted` and `blip_censored`.

| supported family | thin unclustered evidence |
| --- | --- |
| MSM over arms (`G46`, the point MSM rows), `LTMLE(msm=)` (`G19`, `G20`), hazard (`G60`), SDR and IPSI (`G24.msm`, `G34.msm`) | none, or `regimen_gap` at 12 rows, reported |
| log ratio (`T50`) | `rows_ratio`, reported. The pilot reads 0.992 at 32 rows, where today reads 0.978 |
| curve points, joint heterogeneity test at the new Hotelling df | none, not even reported |
| difference, continuous | `labelled`, at 12 rows, reported |

`rows_weighted` has no control, and today's interval reads 0.949 and 0.968 on its pilot, so it would pass its gates. That cell cannot tell the rule from today's, or from X231's root, which the plan rejects on this very ground.

*Fix.* Add unclustered gated cells at a row count just above 24 for the MSM and `LTMLE(msm=)`, and a hazard cell. Gate the type I error of the joint test with one thin term, and the coverage of one thin curve point. Report SDR and the logit link.
Make the weighted cell one where today's interval and X231's root both fail (the pilot has it: 200 clusters, log SD 0.75), and declare X231's root as its second control. A family left without a cell takes the label below 40.

### 5. The in-sample floor of 160 takes the supported label from dense coefficients

The new row count is a Kish count of the working variance. It is far below n for an ordinary continuous or weighted term. The registered in-sample studies, 20 fits a line (`st.py`):

| study | n | today | coefficients under 160 by the plan's count |
| --- | --- | --- | --- |
| point MSM | 1,000 | 60 of 60 supported | 47 of 60 |
| point MSM | 1,500 | 60 of 60 supported | 4 of 60 |
| longitudinal MSM (`G19`) | 500 | 40 of 40 supported | 40 of 40 |
| longitudinal MSM (`G19`) | 1,000 | 40 of 40 supported | 40 of 40 |
| longitudinal MSM (`G19`) | 1,500 | 40 of 40 supported | 7 of 40 |

These coefficients rest on no thin feature. The floor of 160 was chosen on arm totals. For a longitudinal fit the floor also moves from 20 to 160 (`inference.md:575`). Section 5 calls the gated coefficients of these studies dense and treats a label change as a case for a probe.

*Fix.* State the change and justify it, or select the in-sample floor for this count on the implemented code. The study's `in_sample` cells at 24, 80 and 200 rows can carry the selection if they are gated and a continuous modifier is added. Until then keep the arm-total count for the label, and read the row count only below 40.

### 6. The effect curve and its test read the coefficients through code the plan does not list

Section 3 cites `effect_curves.py:590` and `:166`, and `E:1200`. The gates sit elsewhere:

- `E:1060` `_withheld_projection_status` returns the first withheld status of any coefficient. `E:2103` then refuses the joint test, and `E:2216` gives the whole curve that status, so `std_error` and `band` refuse at every point. One rare level would remove the interval of every dense point. This contradicts "each grid point is a combination".
- `E:2206` sets the curve's `reference_df` to `minimum_reference_df` of all coefficients. On a clustered fit every dense point would read the thin coefficient's t. That is the smallest-of-inputs rule that X318 rejected.
- `ProjectionCurve.interval` (`effect_curves.py:452`) computes its own `max(satterthwaite_df, 5)` and skips it when `reference_df` is set. `skew_widened` tests `reference_df is None`, so it needs to know the new field.
- `ProjectionDraw` (`E:2177`) carries no design, so a repeated fit cannot give each point the smallest `d` of its draws.

*Fix.* Add these to section 3. Give `ProjectionCurve` and `ProjectionDraw` the `DecidingDesign`, decide withholding and df at each point, and test a dense point beside a withheld coefficient, on one split and on three, clustered and not.

### 7. The tuned-cap term of a longitudinal working model is in no piece

`_influence` (`M:1075`) and `project_sdr_cells` (`M:1164`) add `tuner_terms` to the bracket for a population-target tuned cap. `test_mtp_tuned_caps.py:1198` fits it with `msm=`, for `LTMLE` and `SDR`. The term solves no equation and has no pull. The plan never names it. The sum of the pieces would drop it from the curve, or leverage it inside the SDR bracket.

*Fix.* Carry it as an uncorrected additive curve, and add its variance to `gamma_g`. Add a tuned cap to the witness list of section 4.

### 8. The tolerance of an unestimable direction must be relative to `V_g`

"A relative eigenvalue tolerance of 1e-10" does not say relative to what. The prototype's `_spd` uses the largest eigenvalue of `W_g` itself. For a row that alone sets a level, `W_g` is rounding error, and its own largest eigenvalue then passes the test. On 200 random weighted designs with one lone level, the direction was kept in 71 (`tol.py`).
Relative to `V_g` it was kept in none. Where it is kept, `m_e` reads 0 and the residual is multiplied by about 1e6 (`sing.py`). The df catches the lone coefficient itself, because one unit decides it, but not a combination that reads the direction by more than 1%.

*Fix.* Define it as the generalized eigenvalues of `(W_g, V_g)`, and for the scalar row form as `1 - 2d'u + d'Cd` against 1. Test a lone level under three codings, for rows and clusters. The bound of 0.01 itself is right: the lost share is at most 0.5% of the standard error. A near-singular direction above the tolerance is harmless in expectation, and `d_e` prices its noise where it decides the estimate.

### 9. The upper bound of 0.98 for `packed_ratio` was set after its pilot reading

The pilot reads 0.967 on 4,000 fits. At the common bound of 0.97 the gate passes with probability 0.947 at a true 0.967, and 0.665 with the pilot's own error in it. At 0.98 both are 1.000 (`pp.py`). The guide does not let a margin move to make a cell pass. The reason given is only half true:
the plan says the rule "does not cause" the wide interval, but in its own pilot the rule moves 32 scattered rows from 0.978 to 0.992. With packed clusters, today's interval is short (0.892), so the scattered reading does not explain that cell.

*Fix.* Keep 0.97, or declare the guide's conservative reading for this cell with its designed chances (SE-ratio interval above 1 with its lower end at or below 1.07, coverage floor kept), published as conservative. Diagnose the width at 32 rows before the declaration. Above the label floor, 0.992 is neither near 0.95 nor labelled, which the row's first acceptance criterion asks for.

## Minors

10. *`DRTMLE`.* The outcome correction `d_q = 1(A = a) (g_r2 / g_r) (Y - Q*)` (`I:5150-5170`) is a multiple of the same residual as the fluctuation piece. So the pieces are correlated, the fluctuation solves more columns than `H`, and the working variances do not add. Only the known-mechanism row `T49.drtmle.known` ships an interval.
Say that the correction is partial there, and test the size of `d_q` and `d_g` on that route.
11. *Movement of the contrast.* It has the same order, one over the thin count, as the correction, so "second-order term" is loose. It is conservative and small under moderate overlap. With a logistic propensity in W of slope 0, 0.5, 1 and 1.5, the rule's SE ratio at 12 thin rows is 1.000, 1.000, 1.005 and 1.123, and at 40 rows 1.000, 1.000, 1.002 and 1.024 (`mix.py`). State it as a limit.
12. *Binary outcome.* The residual variance of row i is `v_i`, not constant. With `D = v H` and equal weights, that law gives `V_g = L_g V` exactly, so the right root is `(I - L_g)^(-1/2)`. The plan's constant variance is wrong where predictions span a wide range. Using `v_i` for a binary point fluctuation and a binary last node costs nothing. A weighted fluctuation is right as written.
13. *Sizes.* The control gate needs both a failed gate and an interval below 0.95. At a true 0.94 it holds with probability 0.995, at 0.942 with 0.70 and at 0.943 with 0.30. The plan's "above 0.9999" is for the second half only. `rows_binary` holds with 0.996 with its pilot error in it.
The predictive pass of `packed_msm` V is 0.54 and of `packed_blip` 0.75, and the misses of the eight piloted gates without `packed_ratio` sum to 0.79. The sizing pilot is therefore decisive. Put these figures in the plan.
14. *Longitudinal law.* The text gives it no cluster effect, but the pilot's law has one of SD 0.5. Declare it, or the red reading "correlation within clusters" does not apply to `packed_ltmle` and `packed_blip`.
15. *Memory.* A continuous dose reads its node predictions in tiles (`I:5737`), so R is the number of quadrature nodes and no `(n, R, q)` array exists. "References where possible, else `n q` a piece" does not cover it. Say that `correct` streams this family, and count its `R x R` covariance.
16. *Docs.* Section 7 omits `docs/architecture-invariants.md` (the median and band rules at line 327 and after), `docs/user-guide/` (`conditional-effects.md`, `results-assessment.md`, `run-time-and-memory.md`, `longitudinal-plans.md`), `dr-tmle/supported-estimands.md`, `dose-response.md`, `method-evidence/hazard-msm.md` and `method-evidence/score-assessment.md`.
The renamed status is also read by `tests/unit/test_inference_status_registry.py` and `test_structural_deciding_clusters.py`. No committed artifact of `snmm-clustered-thin` holds the old name.

## Nit

17. The square of the row factor is `1/(1 - 2a_i + b_i)`. Its reciprocal, averaged over the rows by variance share, is `1 - 2A + B`. The square itself does not average to the arm rule's level.

## Checks

| check | result |
| --- | --- |
| 1 code claims | findings 1, 3, 6, 7 |
| 2 theory, linear remainder | no finding on the remainder: no nuisance is fitted on an estimated index. Finding 1 on the pieces |
| 3 sources | no finding |
| 4 scope | no finding. The extensions are linear steps, and no choice trades quality for study time |
| 5 tests | findings 1, 2, 7, 8 |
| 6 studies, and 15 | findings 2, 4, 9, 13, 14 |
| 7 plots and assessment | the table is complete, but its curve and joint-test rows rest on finding 6. No new result class, engine or support-key value is missing |
| 8 docs | finding 16 |
| 10 nuisances | no finding. The row ships and reads no learner. The study fits `GLM`s as correct arms and a declared mechanism, which points 1 and 3 of the standard allow |
| 11, 12 pieces | findings 1, 10, 11, 12 |
| 13 callers | findings 6, 7. Omitted-variable bounds, the missingness tilt, the refuters, two-phase designs (which refuse projections) and serialization need nothing beyond the plan |
| 14 withholding | finding 8 |
| 16 registered cells | findings 3, 5 |

## Open questions

1. *A support row for a clustered projection.* No new row. But the premise is wrong, because `T49.clustered` exists. Decide its thin estimates as finding 3 says.
2. *The unclustered SNMM.* Yes, as its own row. Open it now rather than when this one lands: it is a known defect, and nothing in it waits for X319 beyond the shared module.

## Appendix: scripts

`hz.py`

```python
import sys,warnings; warnings.simplefilter("ignore"); sys.path.insert(0,"/home/user/wt318")
import numpy as np
from dataclasses import replace
import cleverly.longitudinal.hazard as H, cleverly.longitudinal.estimator as E
from tests.studies import canonical_hazard_msm as S
orig=H._score_terms; cap=[]
infl=H.influence
real=H.target_hazard_msm
walk=H.walk_curve
def w(start,inputs,horizons,targets,**k):
    out=walk(start,inputs,horizons,targets,**k); cap.append((out[0],inputs,horizons,k["combination"])); return out
H.walk_curve=w
sc=[s for s in ("survival",) ][0]
try: fr=S.draw_from_seed(sc,2000,1)[0]
except KeyError: print([x for x in dir(S) if "SCEN" in x],getattr(S,"SCENARIOS",None)); raise
import inspect; print(inspect.signature(S.fit))
f=S.fit(sc,fr)
st,inp,hz,comb=cap[-1]
ob=H._observed
def nodescore(k):
    def m(state,inputs):
        o=ob(state,inputs)
        if k is None: return o
        r=np.zeros_like(o.residual); r[:,k]=o.residual[:,k]; t=np.zeros_like(o.total); t[:,k]=o.total[:,k]
        return o._replace(residual=r,total=t) if hasattr(o,"_replace") else replace(o,residual=r,total=t)
    H._observed=m
    t,_=orig(st,inp,hz); H._observed=ob
    c=comb.combine(t)   # (J,p,n)
    v=c*inp.weights if inp.weights is not None else c
    return v.sum(-1)/np.sqrt((v**2).sum(-1))
print("sum over all nodes / root sum of squares:",np.round(nodescore(None),4))
for k in range(inp.n_times): print("node",k+1,np.round(nodescore(k),3))
```

`st.py`

```python
import sys, warnings, collections; warnings.simplefilter("ignore"); sys.path.insert(0,"/home/user/wt318"); import proto
from tests.studies import canonical_point_msm as P, canonical_longitudinal_msm as Lg
for mod,nm in ((P,"point"),(Lg,"longitudinal")):
    for n in (500,1000,1500):
        c=collections.Counter(); b=0; N=20
        for s in range(N):
            f=mod.fit_cleverly(mod.draw_from_seed(mod.SCENARIO,n,s+1)[0]); q=proto.rule()
            c.update((str(e.inference),e.support.label) for e in f.estimates.values()); b+=sum(x["d"]+1<160 for x in q)
        print(nm,n,"today",dict(c),"below 160 by the plan's row count:",b,"of",sum(c.values()))
```

`share.py`

```python
# working-variance share of the projection piece in the thin coefficient, study laws written with a GLM that holds the truth where possible
import numpy as np, laws as L, proto, warnings; warnings.simplefilter("ignore")
from cleverly.estimators import TMLE; from cleverly.learners import GLM
def shares(pieces,Ji,j,w):
    out=[]
    for U,D,r,S,M in pieces:
        K=(Ji@M)[j]; US=np.einsum("nrp,p->nr",U,K); out.append(float(np.einsum("nr,rs,ns->",US,S,US)))
    t=sum(out); return [round(x/t,5) for x in out]
import laws
def grab():
    c=proto.CAP; w=c["w"]; p=c["H"].shape[1]; r1=c["res"][:,None]; on=np.abs(c["H"]).sum(1)>0; s=c["s"]
    return [((w[:,None]*c["H"])[:,None,:],None,r1,proto.pooled(r1,on[:,None],w),np.eye(p)),(w[:,None,None]*c["U2"],None,s,proto.pooled(s,np.ones(s.shape,bool),w),np.eye(p))],np.linalg.inv(c["J"]),w
from cleverly.effect_modification import EffectModification; from cleverly.bases import Linear,Modifiers; from cleverly.msm import MSM
rng=np.random.default_rng(9); n=2000
import pandas as pd
def data(binary,k=44,clustered=True):
    c=np.repeat(np.arange(200),10); W=rng.normal(size=n); V=np.zeros(n); g=rng.permutation(200)[:5]
    V[np.concatenate([10*a+rng.permutation(10)[:m] for a,m in zip(g,(10,10,9,8,7))])]=1
    A=rng.binomial(1,.4,n); u=.5*rng.normal(size=200)[c]
    if binary: Y=rng.binomial(1,1/(1+np.exp(-(.4*W+A*(.3+.3*V)-.2+u)))).astype(float)
    else: Y=.5*W+A*(.8+.6*V)+.5*V+u+rng.normal(size=n)
    return pd.DataFrame(dict(Y=Y,A=A,W=W,V=V,id=c))
L.G1[0]=.4
for nm,b,kw,j in [("difference, continuous",0,dict(effect_modification=EffectModification(Linear(["V"]),Modifiers(["V"]),"difference")),1),("difference, binary",1,dict(effect_modification=EffectModification(Linear(["V"]),Modifiers(["V"]),"difference")),1),("log ratio, binary",1,dict(effect_modification=EffectModification(Linear(["V"]),Modifiers(["V"]),"log_ratio")),1),("MSM V",0,dict(msm=MSM.linear(modifiers=["V"])),2)]:
    for lear,ln in ((GLM(),"GLM()"),(GLM(interactions=2) ,"GLM(interactions=2)")):
        try:
            z=[]
            for _ in range(8):
                d=data(b); TMLE(outcome_learner=lear,treatment_learner=L.KnownG(),cross_fit=True,random_state=1,simultaneous=False,q_bounds=None if b else (-12.,14.),**kw).fit(d,outcome="Y",treatment="A",covariates=["W","V"],id="id")
                P,Ji,w=grab(); z.append(shares(P,Ji,j,w)[1])
            print(nm,ln,"projection-piece share of the thin coefficient's working variance: median %.5f max %.5f"%(np.median(z),max(z)))
        except Exception as e: print(nm,ln,"ERR",repr(e)[:200])
d=[]
for _ in range(8):
    x=L.draw2(rng,4,40,1,0); f=L.long_fit(x,"blip",2,1); P,Ji,nn,rows=proto.BL[2]; w=np.ones(nn); d.append(shares(P,Ji,1,w))
print("blip node 2, R: piece shares", d[:3], "pieces", len(P))
```

`pp.py`

```python
import numpy as np; from scipy import stats
from passp import band,p,fail_low
rng=np.random.default_rng(1)
print('--')
for hi in (.97,.98): print("60k gate [.94,%s] accepted coverage"%hi, [round(x/60000,5) for x in band(60000,.94,hi)], {c:round(p(60000,.94,hi,c),4) for c in (.943,.945,.947,.960,.965,.966,.967,.968,.969,.970,.972,.975,.977,.978)})
def lowgate(R,c): # fails [.94,..] low AND upper<.95
    k=np.arange(int(.7*R),R); L=stats.beta.ppf(.005,k,R-k+1); U=stats.beta.ppf(.995,k+1,R-k); m=k[(L<.94)&(U<.95)].max(); return stats.binom.cdf(m,R,c),m/R
print("control (fails low gate and wholly below .95)",{c:round(lowgate(60000,c)[0],4) for c in (.93,.936,.938,.94,.941,.942,.943,.9449)},lowgate(60000,.94)[1])
# predictive pass from the plan's pilot readings
def pred(cov,m,lo=.94,hi=.97,R=60000):
    c=rng.beta(cov*m+.5,(1-cov)*m+.5,4000); a,b=band(R,lo,hi); return np.mean(stats.binom.cdf(b,R,c)-stats.binom.cdf(a-1,R,c))
cells=dict(rows_binary=(.947,10000),rows_weighted=(.960,3000),packed=(.951,3000),packed_msm_V=(.943,3000),packed_msm_AV=(.953,3000),ltmle_V=(.952,4000),ltmle_durV=(.955,4000),blip=(.966,3000))
t=0
for k,(c,m) in cells.items(): x=pred(c,m); t+=1-x; print(k,round(x,3))
for hi in (.97,.98): print("packed_ratio hi",hi,round(pred(.967,4000,hi=hi),3))
print("sum of misses without packed_ratio and blip_censored",round(t,3))
c=rng.beta(.936*10000,.064*10000,4000); print("rows_binary control predictive", np.mean([lowgate(60000,x)[0] for x in c[:400]]).round(3))
def se(r,m,R=60000,kap=1.0): # sd of log ratio ~ sqrt(.5/m)*kap from the SD, normal
    x=r*np.exp(rng.normal(0,np.sqrt(.5/m),20000)); h=2.576*np.sqrt(.5/R); y=x*np.exp(rng.normal(0,np.sqrt(.5/R),20000)); return np.mean((y*np.exp(-h)>.93)&(y*np.exp(h)<1.07))
print("SE-ratio gate predictive", {k:round(se(*v),3) for k,v in dict(ltmle_durV=(1.039,4000),ltmle_V=(1.022,4000),blip=(1.034,3000),packed_ratio=(1.025,4000),packed=(.992,3000),msmV=(.993,3000)).items()})
```

`mix.py`

```python
# E[reported var]/truth for the thin coefficient when the contrast moves by phi c(W) phi'eps; linear fluctuation, difference scale
import numpy as np
rng=np.random.default_rng(5)
def run(slope,K,rowsN=2000,n0=2000,reps=60):
    out=[]
    for _ in range(reps):
        n=n0; V=np.zeros(n); V[:K]=1; W=rng.normal(size=n); g=1/(1+np.exp(-slope*W)); g=np.clip(g,.025,.975); A=rng.binomial(1,g)
        if min(A[:K].sum(),K-A[:K].sum())<2: continue
        X=np.stack([np.ones(n),V],1); H=X*(A/g-(1-A)/(1-g))[:,None]; c=1/(g*(1-g))
        B=H.T@H; P=X.T@X; iB=np.linalg.inv(B); iP=np.linalg.inv(P)
        # only the thin rows and the V coefficient: work with full linear map r -> per-row curve for coefficient V
        J=iP*n; a=J[1]
        h=H@a; x=X@a          # loadings
        M=np.eye(n)-H@iB@H.T
        s1=h[:,None]*M
        mv=(X*c[:,None])@iB@H.T; mv=mv-X@iP@(X.T@mv)    # movement of the projection residual
        s2=x[:,None]*mv
        # scalar correction factors, R=1 rows
        def A_(U,D,BB): 
            u=U; d=D@np.linalg.inv(BB); C=U.T@U; return (1-2*(d*u).sum(1)+np.einsum('ip,pq,iq->i',d,C,d))**-.5
        A1=A_(H,H,B); A2=A_(X,X,P)
        t=(h**2).sum(); both=A1[:,None]*s1+A2[:,None]*s2
        out.append((((A1[:,None]*s1)**2).sum()/t,(both**2).sum()/t,((s1+s2)**2).sum()/t))
    m=np.mean(out,0); print(f"g slope {slope} thin {K}: fits {len(out)}; E var/truth: fluctuation piece only {m[0]:.3f}, rule with movement {m[1]:.3f}, today {m[2]:.3f}; SE ratio of rule {m[1]**.5:.3f}")
for sl in (0,.5,1.,1.5):
    for K in (12,40): run(sl,K,reps=12)
```

`sing.py`

```python
import numpy as np, proto
rng=np.random.default_rng(1)
n=60; L=np.zeros(n); L[0]=1
for nm,X in [("intercept+lone level",np.stack([np.ones(n),L],1)),("cell-means basis",np.stack([1-L,L],1)),("intercept+x+lone",np.stack([np.ones(n),rng.normal(size=n),L],1))]:
  for sc in ("recode0","recode1"):
    T=np.eye(X.shape[1]); 
    if sc=="recode1": T[0,-1]=.7; T[-1,-1]=1.3
    w=np.exp(.5*np.random.default_rng(3).normal(size=n)); Z=X@T.T
    U=(w[:,None]*Z)[:,None,:]; D=Z[:,None,:]; r=np.random.default_rng(4).normal(size=(n,1))
    B=np.einsum("nrp,nrq->pq",U,D); r=r-D[:,0]@np.linalg.solve(B,np.einsum("nrp,nr->p",U,r))[:,None]
    V=np.einsum("p,q->pq",U[0,0],U[0,0]); Lg=np.einsum("p,q->pq",U[0,0],D[0,0])@np.linalg.inv(B); VV=np.einsum("nrp,nrq->pq",U,U)
    W=V-Lg@V-V@Lg.T+Lg@VV@Lg.T
    s,new,_,_=proto.correct(U,D,r,np.eye(1),np.arange(n),n)
    print(nm,sc,"max eig W/max eig V %.1e"%(np.abs(np.linalg.eigvalsh(W)).max()/np.linalg.eigvalsh(V).max()),"|s_hat| %.1e |s*| %.1e factor %.1e"%(np.abs(s[0]).max(),np.abs(new[0]).max(),np.abs(new[0]).max()/max(np.abs(s[0]).max(),1e-300)))
```

`tol.py`

```python
import numpy as np
own = v = 0
for s in range(200):
    n = 60; r = np.random.default_rng(s); w = np.exp(.5*r.normal(size=n)); X = np.stack([np.ones(n), r.normal(size=n), np.eye(n)[0]], 1)
    U = w[:, None]*X; B = U.T@X; V = np.outer(U[0], U[0]); L = np.outer(U[0], X[0])@np.linalg.inv(B)
    W = V-L@V-V@L.T+L@(U.T@U)@L.T; W = (W+W.T)/2; e = np.linalg.eigvalsh(W)
    own += (e > 1e-10*max(e.max(), 1e-300)).any(); v += e.max() > 1e-10*np.linalg.eigvalsh(V).max()
print(own, v)  # 71 0
```

## Remediation, plan rev 2

Pilot figures are in [pilot/results.md](pilot/results.md), "Study laws".

| finding | verdict | what changed |
| --- | --- | --- |
| 1 | adopted | section 2: the hazard walk is one piece over nodes and causes with the binomial or multinomial covariance. The prototype gives back the shipped curve on one and two causes. Pull witnesses with two mutations (section 4). Gated cells `rows_hazard` and `rows_competing` (section 5) |
| 2 | adopted, with a limit | the contrasts vary with a covariate outside the features. The projection piece now holds 0.14 to 0.27 of the working variance in the difference, MSM and node-2 blip cells and the main LTMLE coefficient, and the design test holds the floors. On the binary, log-ratio and hazard laws it stays near 0.01 to 0.06, because the contrast's own variance is bounded: there the piece is small whatever the law, and the exact and pull tests of section 4 carry it. The blip cells fit nodes 1 and 2 |
| 3 | adopted | the rows are listed from the registry. A deciding t has the kind `wald_t`, clustered or not, so `T49.clustered` and every unlicensed row read `experimental` when thin |
| 4 | adopted, one part otherwise | unclustered gated cells for the difference, MSM, LTMLE, hazard and blip families, a gated curve point and joint test, and reported SDR and logit cells. No unlicensed thin estimate stays supported. `packed_weighted` fails today's interval. X231's root is not a simulation control: it differs from the rule by under 1% of an SE at any design with a pass probability worth declaring, so the exact weighted test separates the two |
| 5 | adopted | the in-sample floor of the new count is 40, the switch of the deciding t. It reaches no coefficient of the two in-sample studies at n = 1,000 and 1 of 40 at n = 500 |
| 6 | adopted | section 3 lists the callers, with withholding and df decided at each point. The joint test reads a matched Hotelling df in place of the smallest `d_e`, which the new pilot shows far too cautious |
| 7 | adopted | the tuner term is an uncorrected curve that joins `gamma_g`, with a witness on `LTMLE` and `SDR` |
| 8 | adopted | the tolerance is relative to `V_g`, with a mutation test under three codings |
| 9 | adopted | diagnosed: the SE of a log ratio grows with its own error. `packed_ratio` gates the SE ratio in full and coverage from below, licenses nothing and publishes as running wide |
| 10, 11 | adopted | limits 6 and 7 |
| 12 | adopted | the working covariance uses the binary outcome's model variance |
| 13 | adopted | the figures are in section 5, "Size" |
| 14 | adopted | the clustered longitudinal law has a cluster effect of SD 0.5 |
| 15, 16, 17 | adopted | sections 3, 7 and 2 |

Open questions: both answers adopted (section 9).
