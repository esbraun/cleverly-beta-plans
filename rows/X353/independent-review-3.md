# X353 third review: the repairs of the measuring script

This review ran without the installed library. It printed its scripts in the list of commands.

**Verdict — Hold the six measurements until the remaining integrity gaps are closed.**

**0 blockers · 3 majors · 4 minors**

Both reported defects are repaired in their original reproductions. Neither repair changes the registered statistical decision function.

## 1. Every look holds its own draws

**Major — The checksums do not establish exact draw identity.**

`measure_six.py:87–89,336–355,374–376` checks the count, sum and squared sum of replicate IDs at every cumulative look. I confirmed that replacing draws 100, 104 and 105 with duplicates of 101, 102 and 106 passes the repaired check. Both triples have the same sum and squared sum. Their simulation results can differ.

**No finding** on the reported block swap, whole-fit losses, individual-estimand losses or cells decided before their siblings. The reader checks every gated cell through its fit's stopping count. `few_cluster_longitudinal_looks.py:533–566,645–674` supplies the corresponding replay and stopping-count checks.

The writer performs a weaker check. `few_cluster_longitudinal_looks.py:433–440` checks counts only. `measure_six.py:295–296` seals immediately afterward. Invalid results can therefore be sealed before the reader rejects them.

**Minor — All draws lost.** `few_cluster_longitudinal_looks.py:489–491,600–606` permits an absent moments file and returns an empty frame containing only `block`. `measure_six.py:346` then raises `KeyError('cell')`. I reproduced that exception. It stops the reading safely but prevents a valid all-loss failure from being reported.

## 2. A finished folder without its seal

**No finding** on the original defect. `measure_six.py:77–84,134–149,286–297` removes finished unsealed output and corresponding scratch files before regeneration. This covers both pilots, property keys and interruption after `done` but before sealing.

An unfinished property key resumes from checkpoints, as the brief specifies. The study verifies the state and slice declarations and distinguishes chunk directories by declaration digest. See `few_cluster_longitudinal_looks.py:316–330,378–418`.

**Major — A mixed checkpoint can still contribute another stream's draws.** `few_cluster_longitudinal_looks.py:287–293,319–321,351–357` authenticates the slice declaration but does not bind the Parquet contents to it. A restored slice containing current JSON and stale Parquet from the same key and replicate range on another stream can pass. With matching losses, the ID checks cannot distinguish the streams. The wrapper subsequently seals those moments.

An intact checkpoint from another stream is refused. This finding requires mismatched checkpoint files.

## 3. Reproduction of the committed numbers

**No finding** in the comparison itself. `measure_six.py:412–461` compares decision and loss counts exactly, checks required look identities, compares numerical bounds with `rtol=1e-8, atol=1e-10`, and compares all pilot flags by cell. My isolated changed-decision test was rejected.

**Minor — The cited output does not establish the entire reproduction claim.** `check_measure.py:215–234` prints the sound comparison without adding differences to its failure count. It tests pilot flags only after deliberately dropping a row. `check_measure.out:30–35` establishes the reported look comparison, but does not independently establish 39 keys and 3,096 equal pilot flag rows.

I verified the committed gate digest, 3,096 relevant pilot rows, 2,108 gated rows and 88 active property keys. The repairs introduce no new numerical calculation affecting a sound run.

## 4. Section 5a and the registered rule

**No finding** on the normal production path.

| Check | Evidence |
|---|---|
| Six kinds, families, entries and ladders | `measure_six.py:32–53,269–275,397–405`; `few_cluster_longitudinal_designs.py:59–63,373–403` |
| Scaled and step pilots, union of flags | `measure_six.py:183–208,223–243`; `few_cluster_longitudinal_pilot.py:282–302,362–379` |
| Separate property streams | `few_cluster_longitudinal_designs.py:720–727,950–954`; `few_cluster_longitudinal_looks.py:143–147,377–378` |
| Looks at 1,000, 2,000, 3,000, 5,000 and 8,000 | `few_cluster_sequential.py:47–59` |
| Interim, failure and final limits of 3.89, 3.29 and 2.584, heavy tails and lost-fit allowance | `few_cluster_sequential.py:404–436` |
| First decision locked, missing or unsuccessful cells give 40 | `few_cluster_longitudinal_looks.py:440–453`; `measure_six.py:380–405` |

**Major — `read --frozen` can bypass the fresh pilot.** `measure_six.py:246–253,387–406,465–473` permits the shipping verdict command to read committed gates alone. It prints the same verdict format even when fresh gates would require more cells or stricter decisions. Section 5a requires both pilots (`plan.md:290–294`). Reserve frozen mode for reproduction and refuse it in `read`.

## 5. Other findings

**Minor — Interrupted seal writes prevent automatic recovery.** `measure_six.py:73–74,92–100,139–142,290–294` writes directly to the final seal filename. An interruption during that write leaves an existing, malformed seal. Resume tries to parse it and stops. Publish the seal by atomic rename.

**Minor — Fault preparation can count as successful rejection.** `check_measure.py:24–38,187–200` catches exceptions from both fault construction and the operation under test. A preparation error can therefore pass a negative test. The recorded block-swap trial did exercise the intended rejection (`check_measure.out:25–26`).

## Limits

I did not rerun the simulations or the complete fault suite. The environment lacked `narwhals` and `pyarrow`, and installation was excluded. The draw-collision, empty-moments and changed-decision tests exercised extracted functions with synthetic data. The mixed-checkpoint and frozen-reading findings come from tracing the code.

## Commands and tools

One interactive Bash session through `exec_command` and `write_stdin`. No other access tools. The command inventory below uses `$REVIEW` for the designated working directory and abbreviates repeated source paths with the shell variables used during review.

<details>
<summary>Complete command inventory</summary>

```bash
bash --noprofile --norc -i
unset HISTFILE
export GIT_PAGER=cat GIT_TERMINAL_PROMPT=0
mkdir -p "$REVIEW" && cd "$REVIEW"
git clone -q --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-tmle tmle
git -C tmle sparse-checkout set --no-cone '/*' '!/tests/canonical/'
git -C tmle checkout -q 71d6b4120bbce45a4f6be67b2636145dbbbda861
git clone -q --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-beta-plans plans
git -C plans sparse-checkout set --no-cone '/rows/X353/'
git -C plans checkout -q ff246d6bef967f14f28eeb0ef3f9b2073170970d
git -C tmle rev-parse HEAD
git -C plans rev-parse HEAD
T=$PWD/tmle
cd plans/rows/X353
F=probes/floors
M=$F/measure_six.py
C=$F/check_measure.py
git diff 74d91740..ff246d6b -- "$M" "$C"
grep -n '^#' independent-review-2.md plan.md
cat independent-review-2-check.md
grep -n '^def ' "$M"
nl -ba "$M"
sed -n '108,$p' independent-review-2.md
ls "$T"/tests/studies | grep few
D=$T/tests/studies/few_cluster
L=${D}_longitudinal
K=${L}_looks.py
S=${L}_designs.py
P=${L}_pilot.py
Q=${D}_sequential.py
nl -ba "$K" | grep -E 'def |block|replicate|scratch|done|stamp|lost'
nl -ba plan.md | sed -n '266,306p'
nl -ba floor-measure-brief.md
nl -ba "$K" | sed -n '93,150p;316,358p;378,465p;487,511p;533,566p;623,674p'
grep -nE 'rid[12]|def combine' "${D}_moments.py"
grep -nE 'scratch|chunks|def run_shard|def key_rows' "$S"
nl -ba "$Q" | grep -E 'LOOKS|lost|def decide|FAIL|OPEN|final|ALPHA|PASS'
nl -ba "$S" | sed -n '1253,1340p'
nl -ba "$F/check_measure.out" | tail -55
python -B -c 'import numpy,pandas,scipy,pyarrow,joblib'
nl -ba "$K" | sed -n '595,610p'
nl -ba "$C" | sed -n '1,60p;121,151p;209,$p'
ls "$F"
grep -nE 'def |STEP|licensed' "$P"
export PYTHONPATH=$T/src:$T:$PWD/$F OPENBLAS_NUM_THREADS=1
python -B -c 'import measure_six as m; print(m.seq.LOOKS)'
nl -ba "$P" | sed -n '155,179p;254,305p;362,380p'
nl -ba "$K" | sed -n '758,804p'
python -B -c '
import pandas as pd,numpy as np
from types import SimpleNamespace as N
s=open("probes/floors/measure_six.py").read().splitlines()
for a,b in [(87,89),(336,355),(412,444)]: exec("\n".join(s[a-1:b]))
seq=N(LOOKS=(1000,2000,3000,5000,8000))
K=N(stems_by_fit=lambda *a:{"f":"ab"},stem_of=lambda f,n,e,*a:e)
SPEC=N(estimands=lambda n:[N(name=c) for c in "ab"])
def test(x): reconcile_looks(None,("d","s",6),N(moments=x,lost=l,timing=pd.DataFrame(dict(fit=["f"],replicates=[2000]))),None)
l=pd.DataFrame([["f","",10],["f","b",1000]],columns=["fit","estimand","replicate"])
x=pd.DataFrame([(c,i//1000+1,1,i,i*i) for c in "ab" for i in range(2000) if i!=10 and (c,i)!=("b",1000)],columns="cell block present rid1 rid2".split())
test(x)
for y in [x.drop(0),pd.DataFrame({"block":[]})]:
 try: test(y)
 except Exception as e: print(repr(e))
for i,j in zip([100,104,105],[101,102,106]): x.loc[i-1]=x.loc[j-1]
test(x)
print("duplicate substitution accepted")
a=pd.DataFrame(dict(cell=["a"],look=[1000],lost=[0],decision=["pass"]))
print(same_looks(a,a.assign(decision="fail"),{"a"}))
'
nl -ba "$K" | sed -n '150,202p;260,295p;360,378p'
grep -nE 'checkpoint|stream|STEP_LAWS|LADDERS|PILOT_REPLICATES|key_label' "$S" | head -75
grep -nE 'GATES:|GATES =' "$P"
git -C "$T" ls-tree -r --name-only HEAD tests/canonical/few_cluster_longitudinal_designs | grep -E 'gates|property-looks'
G=tests/canonical/few_cluster_longitudinal_designs/pilot-gates.csv.gz
git -C "$T" show HEAD:$G | sha256sum
nl -ba "$S" | sed -n '57,70p;720,730p;920,955p'
nl -ba "$Q" | sed -n '47,68p;404,436p'
nl -ba "$K" | sed -n '296,315p'
git -C "$T" show HEAD:$G | gzip -dc | awk -F, 'NR==1{print;next} /ltmle_in_sample_.*k1_l2_none_end|ltmle_cross_fitted_.*k2_l2_censored_end/{n++} END{print n}'
grep -nE '3096|3,096|39 keys|314 looks|pilot flags of' "$F"/*.out plan.md | cut -c1-160
history | cut -c1-90 | tail -60
R=${L}_record.py
grep -nE 'def |licens|terminal|pass|floor' "$R" | head -95
nl -ba "$Q" | sed -n '388,405p'
grep -nE 'kind|rule_contrast|rule_mean|arm_mean_always_never|contrast_always_never' "$S" | head -40
nl -ba "$C" | sed -n '151,208p'
nl -ba "$K" | sed -n '202,211p'
nl -ba "$S" | sed -n '850,856p'
nl -ba "$R" | sed -n '488,499p;546,569p'
git -C "$T" show HEAD:$G | gzip -dc | head -3
git -C "$T" show HEAD:$G | gzip -dc | awk -F, '/ltmle_in_sample_.*k1_l2_none_end|ltmle_cross_fitted_.*k2_l2_censored_end/{n++;g+=$6=="True";e[$5]++;k[$2,$3,$4]++} END{print n,g,length(k); for(i in e)print i,e[i]}'
nl -ba "$S" | sed -n '370,406p'
history | tail -9
git -C "$T" show HEAD:$G | gzip -dc | awk -F, '$6=="True" && (($1~/in_sample/ && $2=="k1_l2_none_end" && ($5~/always vs never/ || ($4>=12 && $5~/^ey_regimen\[(always|never)\]/))) || ($1~/cross_fitted/ && $2=="k2_l2_censored_end" && $4>=5 && $5!~/first|stochastic/)){k[$2,$3,$4]++;n++} END{print length(k),n}'
exit
```

</details>
