# X19 plan review (revision 1)

Reviewer: opus, high effort, 2026-10-07. Inputs read first-hand: `X19-plan.md` (incl. Orchestrator
decisions), `_x19_npcausal_ipsi.R` (whole), `_x19_kim2021_arxiv.txt` (Sections 2-5, Appendix A),
`_x19_kim_src/inc_dropout_utils.R` (recursion, step 4-6), `_x8_kennedy.txt` (Theorem 2, Remark 2,
Section 4.2 Algorithm 1, Theorems 3-4, Appendix 8.1-8.3 Lemmas 2-4), `_x12_diaz2023_arxiv.txt`
(Example 3, Section 4 "multiply robust ... not generally possible for d that depend on P"),
`X12-plan.md` 6.5/6.14, `X4-plan.md`/review (G2 `SL.cellmeans`, D-Q1), worktree at d7727727
(`longitudinal/data.py` docstring, `sequential.py` `cumulative_with_unbounded`, `_REFUSED`,
`refuse_multi_arm_tilt`, `tests/discrete_law_longitudinal.py::CellMeans`,
`tests/canonical/npcausal_incremental/run_study.R`), X12 branch roadmap X19 and F3 rows.
Probe (not committed): `_x19_review/fallback.py` (cell sparsity of law A per training size).

## Verdict

The design is sound and the base results cover it. I verified the core mathematics independently
(see "Confirmed"). Two items block the paired study as written (F1, F3); the rest are witness gaps,
citation corrections and study specifics. Q6 is decided below (F12): **not in X19; amend F3 and open
a main-grid row after X19.**

## Findings

### F1. HIGH. Pooled treatment-model fallback breaks the exact `npcausal` pairing

Evidence: `ipsi.R` 135-139 fits **one** SuperLearner over every training `(id, time)` row. With the
time-blocked one-hot `x.trt` (3.4 condition 3), a `(time, H_t)` cell unseen in the training fold
falls back to the **pooled** training mean of `A` over all times. `CellMeans` per node falls back to
the **node-t** training mean (`default_ = np.average(target)` over that node's rows). K1's "identical
fallback both sides" holds for the per-time outcome fits but not for the treatment fit. Law A,
node 3 (32 `H_3` cells, smallest mass 0.0041): P(some `H_3` cell empty in a training fold) = 0.016
at 1,000 training rows (n 2,000, K 2), 0.001 at 1,600 (K 5); with two folds per replicate that is
about 3 % of K=2 replicates, i.e. about 30 paired replicates that miss 1e-10. G1 (3 replicates)
would very likely pass and the defect would surface only in the declared run.

Required plan change: the runner's `SL.cellmeans` falls back **within the time block** (the wrapper
reads the time-block columns of `x.trt` and returns the training mean of rows in the same block;
outcome fits keep the plain training mean). Add a runner self-check on a constructed fold with an
empty `(time, H_t)` cell (both sides, 1e-12), and make G1 include one replicate with a forced empty
cell. Restate K1 accordingly.

### F2. MEDIUM. Fallback bias at the small `root_n` size; K for `root_n` undeclared

Evidence (`fallback.py`): held-out mass in node-3 `(H_3, a)` cells unseen in training is 4.7e-2 at
250 training rows, 1.8e-2 at 400, 1.3e-3 at 1,000, 2.3e-4 at 1,600. Under a tilt the estimator
**reads** counterfactual-arm predictions, so the fallback is not the masked-row path the `CellMeans`
docstring describes ("Only rows the estimator masks away can hit that path"). A cell with
$\hat\pi(h)\in\{0,1\}$ by chance but $\pi(h)\in(0,1)$ gives held-out rows of the unseen arm weight
$\delta$ and a fallback $\hat m$. K1's 0.04 SE holds at n 2,000 only; at n 500 the bias can be of
order one SE (rough bound: mass x max(δ,1/δ) x |fallback - m| ≈ 0.05 x 2 x 1-3 vs SE 0.106).

Required: the design test computes, per declared (n, K) of **every** cell (root_n, power, type I,
simultaneous), the expected fallback-read mass and its bias in SE units, and asserts it below a
declared ceiling (say 0.1 SE) before declaration; declare K for `root_n`; if n 500 fails, move the
grid (e.g. 1,000 / 4,000 / 16,000; cell means are cheap, memory is n-linear). Correct the
`CellMeans` docstring sentence in the same PR (it is false for tilts; X12 random MTPs too).

### F3. MEDIUM. T18 is blind to M3, and S1 law Ax does not test "no positivity"

Evidence: T18's variant has cells with $\pi_t=0$ and $\pi_t=1$. The observed arm there has
probability 1 (`A=0` where π=0, `A=1` where π=1), so `bound(g)` never binds and
$q_t(A_t)/\text{bound}(g_t)$ equals the cancelled form exactly. M3 cannot fail T18. M14 names "a
binding-bound law" without specifying it. S1 law Ax uses π ∈ {0.01, 0.99}, which is positive.

Required: (a) T18 law adds a positive-mass cell with $0<\pi_t<$ the lower bound at the observed arm
(realizable count, e.g. a cell of 512 with 1 treated and `g_bounds=(0.01,1)`, or `g_bounds=(0.05,1)`
with π = 1/32), and asserts M3's effect > 1e-4 there. (b) M14's law: the cumulative product with
the tilt factors folded in crosses the bound while the non-tilt product does not; named in 3.1.
(c) Law Ax uses exact 0/1 cells (the claim) plus, separately, small-π cells; the design test states
that the never-observed arm's prediction is multiplied by $\hat q=0$ and by $A-\hat\pi=0$ exactly.

### F4. MEDIUM. Missing nonzero witnesses and mutation controls (CLAUDE.md "terms that vanish")

Components that can be wrong without failing any listed test:

| id | mutation | witness law / test |
| --- | --- | --- |
| M15 | mechanism-term weight $W_{t-1}$ built from tilt factors only (censoring factors $1\{C_s=1\}/\omega_s$, $s<t$, dropped) | T2 IC (censored law, mechanism share ≥ 0.10 at node 2); M8 drops censoring from all of $W$ and does not cover this |
| M16 | label factor dropped from $W_{t-1}$ at a tilt node | add a **label-then-tilt** plan to T1 (static node 1, tilt node 2); T1 has only tilt-then-static and tilt-beside-F1 |
| M17 | competing risks: continuation $(1-Y^j_t)$ / cause-specific at-risk instead of all-cause | T4; state in 2.3 that $Z_{t+1}=Y^j_t+(1-Y^{\text{any}}_t)\bar m_{t+1}$ (shipped `sequential.py` ~1402 rule) |
| M18 | unweighted treatment regression under `weights=` (π of $P_0$ instead of $P_w$) | T5 with weights correlated with $A$ given $H$ |

Each with an effect size > 1e-4 asserted on its law.

### F5. MEDIUM. Q4 (`LTMLE` + known π via F1 known nodes) inherits `g_bounds`

Evidence: F1/X12 6.14 compute a policy node's factor as numerator x 1/bound(running denominator).
With $g=\pi$ known and small, the translated `LTMLE` fit bounds it, so it estimates a truncated
functional where IPSI is exact (no positivity). T14's bit identity to a hand-built F1 fit shares the
same bound and cannot see it.

Required: keep Q4 (no new theory) but state on the page that the translated `LTMLE` fit applies
`g_bounds` at tilt nodes and needs positivity there, and point users with a known π to `IPSI`.
Add to T14 a binding law: IPSI with known π equals the functional to 1e-12; translated `LTMLE`
differs by more than 1e-4 when the bound binds and equals IPSI when it does not. (Alternative,
implementer's choice: cancelled form at translated tilt nodes; then T14 asserts equality on the
binding law.)

### F6. LOW. Kennedy's Algorithm 1 averages fold means too

Evidence: `_x8_kennedy.txt` Section 4.2: "$\hat\psi(\delta)=\frac1K\sum_k P^k_n\{\varphi(Z;\hat\eta_{-k})\}
=P_n\{\varphi(Z;\hat\eta_{-S})\}$" (an identity only at equal fold sizes) and Algorithm 1 ends
"Finally, set $\hat\psi(\delta)$ to be the average of the K estimators". The plan attributes the
fold-mean average to Kim (6) only and cites Algorithm 1 as the pooled form.

Required: 1.3 and 2.4 quote both texts; the pooled form is chosen for `npcausal` parity (line 208)
and because it is the $P_n\{\varphi(Z;\hat\eta_{-S})\}$ form of Theorem 3's statement; the two
differ by $\sum_k(n_k/n-1/K)P^k_n\varphi$, which is O(1/n) under balanced folds. The page states the
pooled choice and that grouped cluster folds can be unequal. M10 stays.

### F7. LOW. Kennedy omits the proofs of Lemmas 2-3

Evidence: Appendix 8.2: "We omit the proofs since they are lengthy ... we plan to include them in a
forthcoming paper". Theorem 2's proof and step 2 (mixed plans) rest on them.

Required: 1.3 step 2, F5 `references.md` and F6 verdicts cite Kim et al. (2021) Appendix F (Lemmas
F.2-F.5, proved; "intervention distribution completely general") as the proof source, with Kennedy
Lemmas 2-4 as the statements. No refusal follows.

### F8. LOW. Kim Algorithm 1 overloads $M_s$; T9 must use the code's regression target

Evidence: Appendix A step 4: "Let $M_{t+1}=Y_t$ ... (a) Regress $M_{s+1}$ on $(H_s,A_s)$ ... (b)
Compute $M_s=\dots$" where (b) is the augmentation term. Kim's code regresses `M.tp1` (the E.1
pseudo-outcome $\sum_a q\,m$) and multiplies `M.t` (the augmentation) into step 5. A literal
transcription regresses the wrong quantity.

Required: T9 transcribes the code's split (regression target = E.1 recursion, $M_s$ = step 4b) and
the page records the notational overload. I checked algebraically that Kim Theorem 4.1 equals the
plan's 2.3 form: bracket 1 x cumulative weight = $W_{s-1}R_s\,\delta(m_1-m_0)(A-\pi)/D^2$, bracket 2
x weight = $W_{s-1}R_s[\bar m_s-r_s(R_{s+1}/\omega_s)m_s(A_s)]$, which telescopes to the plan's φ.

### F9. LOW. `npcausal` pairing details

- `res$se` and `res.ptwise$se` are `sigma = sd(ifvals)`, the IC SD, not a standard error
  (`ipsi.R` 212, 243). Compare cleverly's SE with `sigma / sqrt(n) * sqrt((n - 1) / n)` (point runner
  lines 74-86 precedent). 3.4 item 7 omits the `1/sqrt(n)`.
- With one call per δ, `calpha` is the k = 1 critical value, so "S1 reports calpha beside cleverly's
  critical value" compares nothing. `est`, `se`, `calpha` are correct for k > 1; only the returned
  `ifvals` are mis-centred, and they un-recycle exactly from the known `est.eff`. Make one full-grid
  call per fold mode (and per-δ calls only if the un-recycle is not used). This also cuts the R
  treatment refits and the 10,000-draw multiplier loops by about k.
- The copied function: `environment(copy) <- asNamespace("npcausal")`; assert the deparse of the
  **whole** body minus the replaced statement equals the pinned body, not only the replaced line.
- The adapter is legitimate (estimation stays in the pinned body; `lmtp_crossfit_adapter.R`
  precedent; R RNG reproduction in Python is fragile). Q9 agreed.

### F10. LOW. Study specifics

- `clustered` (S2): declare a within-cluster dependence (shared cluster effect in L or Y) large
  enough that an iid-unit SE under-covers; compute that limit in the design test as a witness.
- `weighted` (S2): weights informative (correlated with Y given H) so the unweighted truth differs
  by > 1 SE.
- `no_double_robustness` control: "correct $\hat m$" is not defined when $\hat\pi$ is wrong,
  because $m_t$ depends on π through the recursion. Define it as the recursion's limit under the
  constant $\hat\pi$ and compute the bias limit from that.
- Survival: the one-step risk curve can be non-monotone across horizons; say so beside the range
  rule (2.6).

### F11. LOW. Refusal and API text

- R4 must say what is missing (CLAUDE.md): "IPSI estimates no density ratio for a modified
  treatment policy or risk-ratio node, so a plan that mixes them with an odds tilt has no estimator
  here. Fit plans of those nodes alone with LTMLE or SDR."
- R3 "one string, shared by both callers": the point caller has a treatment, not a node. Make the
  shared function take the label (`treatment 'A'` / `node 'A2'`) so the point text does not say
  "node".
- `reference="natural course"`: state whether IPSI adds `Incremental(1.0)` implicitly or the label
  must be among `regimens` (under censoring ψ(1) is not the observed mean).
- Docs disambiguate `IPSI` (Kennedy odds tilt) from `lmtp::ipsi` (`RiskRatioTilt`).

### F12. Q6 decision (binding per the orchestrator's delegation)

**Not in X19. Amend F3 and add a main-grid row immediately after X19.**

Reason: Kim et al.'s $\psi_t(\delta)=E[Y_t^{Q_t(\delta)}]$ for a non-absorbing $Y_t$ is not a fixed
linear combination of anything an IPSI fit produces. `LongitudinalData` reads `outcome=[...]` only
as an absorbing event ("The event is absorbing ... Checked, not assumed", `data.py` docstring), so a
non-absorbing per-time outcome has no encoding. Delivering the curve needs a new outcome
declaration that `LTMLE`, `SDR` and `IPSI` must each fit or refuse: a data-model change across
estimators, not a standard step inside X19. Each single $\psi_t$ is already reachable: it is X19's
end-of-study estimand on the panel truncated after node $t$ with $Y_t$ as the outcome and earlier
$Y_s$ as covariates (Kim Theorem 3.1 at that $t$ is Kennedy's/Kim's end-of-study case).

Actions: (1) X19 F2/F4 state the truncation route in one sentence each. (2) Amend F3: cite Kim,
Kennedy and Naimi (2021) Theorems 3.1, 4.1, 5.1 as the source that closes the incremental case of a
non-absorbing time-varying outcome. (3) New main-grid row after X19, "Repeated-outcome curves": a
non-absorbing outcome declaration; per-horizon backward pass seeded at $Y_t$; joint band over
plans x horizons (Kim Theorem 5.1 for tilts; for static and dynamic plans each horizon is the
shipped end-of-study estimand on a truncated panel, stacked as a fixed-dimension IC); exact-law
witnesses; a truth-calibrated study (Kim's code is unpinned, so no paired comparator).

## Decisions on the plan's open questions

| Q | decision |
| --- | --- |
| Q1 | orchestrator-accepted; confirmed: the estimator is Kennedy Algorithm 1 literally (training-fold recursion, step 4 "in D0 ... predictions in D"), so Theorem 3 (and Kim Theorem 5.1 under dropout) covers it with no fluctuation and no fold-local-update issue |
| Q2 | agree (`IPSI`), with F11's disambiguation |
| Q3 | agree; add label-then-tilt (F4 M16) |
| Q4 | agree with F5 |
| Q5 | agree; A3 also reads Kim JCI (the local `_x19_kim2021_jci.pdf` is 0 bytes) |
| Q6 | F12 |
| Q7 | agree: a fixed finite grid is a fixed-dimension stack; `npcausal`'s `calpha` is also a sup over `delta.seq` only |
| Q8, Q10, Q11 | agree |
| Q9 | agree with F9 |
| K1 | superseded by F1 and F2 |

## Confirmed (no change)

- EIF (2.3): Lemma 3 with Lemma 4 gives $\sum_t W_{t-1}\delta(m_1-m_0)(A_t-\pi_t)/D_t^2$; weight
  through $t-1$ is correct. I verified algebraically, for **arbitrary** $(m_1,m_0,\pi)$ and both arms,
  that $\bar m_t-r_tm_t(A_t)+\text{mech}_t=r_tV_t\bar m_t$, so the Lemma form equals `npcausal`'s
  `cumwt_T*y + sum cumwt_t*vt_t*rt_t` at estimated nuisances, not only at the truth (T8 is a valid
  1e-12 identity). At δ = 1 the node terms cancel exactly, so `Incremental(1.0)` equals the natural
  course pointwise (T1r).
- Dropout form equals Kim Theorem 4.1 (F8); the mechanism term carries $R_s$ (censoring through
  $s-1$), matching the plan's $W_{t-1}$.
- `g_bounds` off the tilt is correct: $r_t\in[\min(\delta,1/\delta),\max(\delta,1/\delta)]$ and
  $D_t\ge\min(1,\delta)$ for any $\hat\pi\in[0,1]$; Kennedy 8.1 notes weak positivity is automatic.
  The cumulative bound on non-tilt factors matches shipped `cumulative_with_unbounded`.
- Known π: the Lemma-2 part is orthogonal to the treatment tangent space (its functional does not
  read π), and the mechanism term lies in it, so the known-π EIF is φ minus the mechanism term;
  dropping it from the estimate too is the efficient choice (Kennedy's Theorem 3 remark keeps it,
  which is valid but less efficient). T10's "$\hat\pi=\pi$, $\hat m$ wrong gives $P\varphi=\psi$" holds.
- `npcausal` defects verified: `rf` cbind recycles `rtp1` (row r gets unit $((r-1)\bmod n)+1$);
  `nsplits=1` trains on an empty mask; `ifvals - est.eff` recycles column-major for k > 1.
- Scope steps 1-8 are standard; R2's Díaz et al. citation checks out (arXiv Section 4, text before
  Example-3 reference). Survival/competing handled by the shipped indicator reduction (with F4 M17).
- S1/S2 truths, power sizing rule (F1 lesson), 1,000 replicates, red-cell policy, and failure rule
  conform to the brief. The R budget is plausible; F9's grid call reduces it.
