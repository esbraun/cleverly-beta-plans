# X347 independent plan review, second repeat

## Verdict

**One blocker, one major finding, one minor finding.** The two weight masks are correct. The amendment misses a source of policy probability in the multinode hazard model.

## Blocker — Unsupported counterfactual treatment paths pass

**Location:** scope 7, code 8, T15 (`plan.md:31,156,183`), `sequential.py:3732–3767`, `hazard.py:2854–2867` in the library checkout.

**Confidence:** High. Reproduced in sample, with five folds and in a replicate refit.

The check reads policy probabilities at observed histories. The multinode hazard model without post-baseline covariates also evaluates the policy at counterfactual treatment histories. These can demand a treatment level that the check never sees.

My example has 400 rows, 320 with positive weight.

- Among positive-weight rows, everyone with `W=1` received `A1=1`.
- Every positive-weight survivor received `A2=0`.
- The policy draws `A1=1` with probability .5, then draws `A2=1` with probability .9 when `W=1, A1=0`, and zero otherwise.
- No positive-weight observed history requests `A2=1`. Nevertheless, the policy assigns that arm .225 of its baseline path probability, before accounting for survival.

Both proposed masks pass. There are **zero weighted observations of the second treatment level**.

| Hazard fit | Estimate | 95% interval |
|---|---:|---:|
| Constant learner, in sample | .378388 | .305403–.457332 |
| Constant learner, five folds | .378388 | .305403–.457332 |
| Alternative learner, in sample | .476099 | .399864–.553465 |
| Alternative learner, five folds | .476099 | .399864–.553465 |
| Alternative learner, probability reduced to .1 | .389547 | .316243–.468209 |

The two learners agree on the weighted observed second-treatment design. Their extrapolation differs. Changing the policy probability on the unobserved history also changes the estimate.

A five-column JK1 refit with logistic learners and `g_bounds=(1e-12,1)` accepted the replicate that removed every observation of `A2=1`, returning **.46710712**, with no failed replicates. Default bounds happened to withhold that replicate for cumulative truncation, which does not reliably protect the fit.

**Smallest fix:** On the multinode hazard path-enumeration route, supplement observed-history demand with positive policy mass on reachable counterfactual prefixes of positive-weight units through the requested horizon. Compare the resulting required levels against weighted observed followers in each training complement. Recompute demand under replicate weights. Add this example to T15.

This is a failure of the proposed marginal arm safeguard. A complete check of conditional positivity would be a larger undertaking.

## Major — T15 does not establish the whole contract

**Location:** `plan.md:183`, `sequential.py:3688–3742`, `estimator.py:7577–7594`, `frequency.py:535–541`.

**Confidence:** High.

T15 correctly distinguishes the two masks, provided its zero-demand fixture includes actual zero-weight recipients of the otherwise unsupported level.

| Mutation | Result of my probe | T15 catches it? |
|---|---|---|
| Mask only at-risk rows | Unsupported .9 policy fits at .020450 hazard and .200000 on both means | Yes |
| Mask only fitted rows | Valid zero-weight-only demand is refused on all three models | Yes |
| Check full-sample support only | One weighted treated row passes despite its missing training complement | Yes |
| Restrict demand to training rows | A held-out-only request can escape | No |
| Use original weights in replicate checks | A replicate can lose an arm silently | No |
| Ignore counterfactual path demand | Blocker above | No |

The held-out case uses one positive-weight treated row, which is also the **only** row allowed to draw treatment 1. In sample the hazard estimate was .203714 and both means gave .203584. Five folds correctly refused all three. Restricting demand to the complement would erase the request precisely when the training set loses the recipient. T15's constant .9 policy cannot detect that mutation.

**Smallest fix:** Add the held-out-only request, a replicate deleting the last weighted recipient while retaining other followers, and the multinode case above. Assert the arm-specific refusal and fold or replicate identity.

## Minor — The supplied guard script does not apply cleanly to the specified prototype

**Location:** `evidence-review/guard.py:30`.

**Confidence:** High.

`python guard.py . both` applied the sequential changes, then failed its hazard replacement assertion with a match count of zero. The script expects the separately repaired prototype. I verified that both sequential masks had been written and used those changes with the requested prototype.

**Smallest fix:** State the required patch sequence, or supply a guard patch against `probes/prototype.patch` directly.

## No finding on the ordinary observed-history rule

The theoretical condition is correct as a necessary empirical support check. Demand comes from positive-weight at-risk histories, and supply comes from positive-weight followers in the relevant training set. Demand must include validation histories. Marginal arm support alone cannot guarantee conditional positivity.

My ordinary one-node checks gave the following results.

| Input | Hazard | Iterated survival mean | Outcome mean |
|---|---|---|---|
| .9 policy, zero treated weight | Refused | Refused | Refused |
| Same, five folds | Refused | Refused | Refused |
| Only zero-weight rows request treatment | .200000 | .200000 | .200000 |
| Sole weighted recipient and requester, five folds | Refused | Refused | Refused |
| JK1 deletes treated arm | Replicate 0 failed | Replicate 0 failed | Replicate 0 failed |

The separate survey replicate route uses replacement weights. The frequency bootstrap route intersects both row sets with `counts > 0`. I inspected the latter statically. Cross-fitted survey replicate refits are already refused by the library.

## Short reproduction scripts

These use the supplied `evidence-review/policy_arm.py` helpers and the sequential portion of `guard.py both`.

**Multinode blocker**

```python
from policy_arm import *
i = np.arange(400)
w, z = i % 2, i >= 320
d = pd.DataFrame(dict(
    W=w, A1=np.where(z, 0, np.where(w, 1, i//2 % 2)),
    A2=z.astype(int), wt=1.*~z,
    Y1=1.*(i//2 % 5 == 0),
    Y2=1.*((i//2 % 5 == 0) | (i//2 % 7 == 0))))
d.loc[d.Y1 == 1, "A2"] = np.nan

def q(h):
    p = .9*((np.asarray(h["W"]) == 1) &
            (np.asarray(h["A1"]) == 0))
    return np.c_[1-p, p]

class Alt(Const):
    def predict_proba(self, x):
        x = np.asarray(x)
        p = (np.full(len(x), .5) if x.shape[1] < 3
             else np.where(x[:, -1] > 0, .95, .5))
        return np.c_[1-p, p]

r = DynamicRegimen("q", (
    pol(.5), Stochastic(q, "second", density_kind="known")))
for k in (1, 5):
    for learner in (Const(), Alt()):
        print(table(ltmle({"q": r}, "q", [2],
            n_folds=k, learner=learner).fit(
            d, outcome=["Y1", "Y2"], treatment=["A1", "A2"],
            baseline=["W"], weights="wt")))
```

**Replicate extension**

```python
from cleverly import ReplicateDesign
from cleverly.longitudinal import LongitudinalData
from sklearn.linear_model import LogisticRegression as LR

d.wt = 1.
g = np.where(z, 0, 1+i//4 % 4)
for j in range(5):
    d[str(j)] = 1.25*(g != j)
data = LongitudinalData.from_frame(
    d, outcome=["Y1", "Y2"], treatment=["A1", "A2"],
    baseline=["W"], weights="wt",
    replicates=ReplicateDesign(tuple(map(str, range(5))), "JK1"))
a = next(iter(ltmle(
    {"q": r}, "q", [2], learner=LR(C=np.inf), mech=LR(C=1),
    g_bounds=(1e-12, 1.), replicate_variance="refit"
).fit(data).estimates.values()))
print(a.replicate.failures, a.replicate.covariance.values)
```

**Mask and fold fixtures**

```python
from policy_arm import *
i = np.arange(400)
d = frame_(1.*(1-A2))
d["Z"] = A2                         # zero-weight-only demand
q = Stochastic(lambda h: np.c_[
    1-.9*np.asarray(h["Z"]), .9*np.asarray(h["Z"])],
    "q", density_kind="known")
# Constant demand: use pol(.9).
# Held-out-only demand:
d["Z"] = (i == 1).astype(int)
d.loc[1, "wt"] = 1.
# Compare n_folds=1 and 5, separately removing each
# "& weighted" in _check_policy_arm_support.
```

## Commits and command record

- Library `e59fdeb8458d27a852d4f4dd1c1f962501e9c7d9`
- Plan diff `cf99577da3149859a6f357afa75c2b8cd73b09dd` → `f8d072264846f07be8f4057489887ea7676cbf24`

The full shell history, including command arguments, script bodies, unsuccessful attempts and inspection commands, is in `/dev/shm/commands.txt` (116 lines, repository account names redacted). The probe scripts remain in `/dev/shm/proto`.

**Commands and tools used:** one persistent Bash shell through `exec_command` and `write_stdin`, with `cd`, `export`, `git clone`, `git fetch`, `git sparse-checkout init`, `printf`, `git checkout`, `git diff`, `git apply`, `git rev-parse`, `pwd`, `ls`, `df`, `stty`, `cp`, `find`, `dirname`, `echo`, `grep`, `head`, `tail`, `cut`, `sed`, `cat`, `jobs`, `python`, `python -m pip install`, `history`, `wc` and `exit`. Python executions included the supplied guard and policy probes and local `multi.py`, `check.py`, `rep.py`, `path.py`, `more.py`, `low.py`, `alt.py`, `direct.py`, `wide.py` and stdin variants.

No app, connector, `gh`, test suite, study, push or post.