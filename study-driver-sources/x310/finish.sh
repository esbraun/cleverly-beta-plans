#!/bin/bash
# finish.sh <shard> <vm>: download the final snapshot, verify it, push it. Prints PUSHED on success; never deletes the VM.
set -e; i=$1; vm=$2; cd "$OPS"; D=dl/$i; rm -rf $D; mkdir -p $D/x
eval "$(python -c "
import json,pathlib; c=json.loads((pathlib.Path.home()/'.config/tmle-studies/settings.json').read_text())
print(f\"G='gcloud.cmd --configuration={c['configuration']} --project={c['project']}'; A={c['artifacts']}\")")"
$G storage cp "$A/$vm/final/*" $D/ > /dev/null 2>&1
(cd $D && sha256sum -c final.sha256)
tar -tzf $D/final.tgz | grep -vE '^(run\.json|done\.json|chunks/[a-z_]+_[0-9]{6}\.parquet)$' && { echo "unexpected entries"; exit 1; }
tar -xzf $D/final.tgz -C $D/x
n=$(ls $D/x/chunks | wc -l); [ $n = 120 ] && [ -f $D/x/run.json ] && [ -f $D/x/done.json ] || { echo "incomplete: $n chunks"; exit 1; }
python - $D $i <<'PY'
import json,os,sys,re,pathlib
d,i=pathlib.Path(sys.argv[1]),sys.argv[2]
k=json.loads((d/'x/run.json').read_text()); assert k['key']['shard']==f'{i}/15' and k['head'].startswith('feec0717'),k
log=(d/'final.log').read_text(); print('CPU-h in this log',round(sum(map(int,re.findall(r'(\d+) CPU-s',log)))/3600,2),'UNEXPECTED',log.count('UNEXPECTED'))
for p in [d/'final.log',d/'final.state',*(d/'x').rglob('*')]:
    if p.is_file(): assert not re.search(('/home/|gs://|'+os.environ['PRIVATE_NAMES']).encode(),p.read_bytes()),p
PY
cat $D/final.state
# a throwaway partial clone of this one branch, so the results never enter the lean plans clone
P="$OPS"/plans; B=claude/x310-stage-3-ckpt; U=$(git -C "$PLANS_CLONE" remote get-url origin)
if [ ! -d $P/.git ]; then
  git ls-remote --exit-code --heads $U $B > /dev/null || { m=$(git ls-remote $U refs/heads/main | cut -f1); git -C "$PLANS_CLONE" fetch -q origin main; git -C "$PLANS_CLONE" push -q origin $m:refs/heads/$B 2>/dev/null; }
  rm -rf $P; git clone -q -c core.autocrlf=false --filter=blob:none --no-checkout --single-branch --branch $B $U $P
  git -C $P sparse-checkout set --no-cone '/README.md' '/ckpt/x310-stage-3/'; git -C $P checkout -q $B
fi
git -C $P pull -q --rebase origin $B
T=$P/ckpt/x310-stage-3/google-shard-$i; mkdir -p $T; cp -r $D/x/. $T/; cp $D/final.log $T/x310.log; cp $D/final.state $T/state.log
git -C $P add -f --sparse ckpt/x310-stage-3/google-shard-$i
git -C $P commit -q -m "X310 stage 3: google shard $i of 15" -m "$TRAILER"
for t in 1 2 3 4; do git -C $P push -q origin HEAD:refs/heads/$B 2>/dev/null && break; sleep $((t*10)); git -C $P pull -q --rebase origin $B; done
[ "$(git -C $P ls-remote origin refs/heads/$B | cut -f1)" = "$(git -C $P rev-parse HEAD)" ]
[ "$(git -C $P ls-tree -r --name-only HEAD ckpt/x310-stage-3/google-shard-$i | wc -l)" = 124 ] && echo "PUSHED shard $i $(git -C $P rev-parse --short=12 HEAD)"
