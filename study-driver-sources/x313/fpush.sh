#!/bin/bash
# fpush.sh V VM SNAPSHOT: download a snapshot's finished keys, check them, push them to plans branch claude/x151-rerun-fcpe-V. Prints PUSHED <keys>.
set -e; V=$1; vm=$2; snap=$3; cd "$OPS"; D=dl/$V; rm -rf $D; mkdir -p $D/x
eval "$(python -c "
import json,pathlib; c=json.loads((pathlib.Path.home()/'.config/tmle-studies/settings.json').read_text())
print(f\"G='gcloud.cmd --configuration={c['configuration']} --project={c['project']}'; A={c['artifacts']}\")")"
$G storage cp "$A/$vm/$snap/out.tgz" "$A/$vm/$snap/sums.sha256" $D/ > /dev/null 2>&1
(cd $D && grep ' out.tgz$\| \*out.tgz$' sums.sha256 | sha256sum -c -)
tar -xzf $D/out.tgz -C $D/x
mkdir -p stacks; cp $D/x/logs/stack-*.txt stacks/ 2>/dev/null || true
n=0; for d in $D/x/out/*__*/; do [ -f $d/done ] && n=$((n+1)); done
[ $n -gt 0 ] || { echo "PUSHED 0 (no finished key yet)"; exit 0; }
B=claude/x151-rerun-fcpe-$V; L="$PLANS_CLONE"; P="$OPS"/p$V; K=rows/X313/rerun-fcpe/run/fcpe
git -C $L fetch -q origin main
git -C $L ls-remote --exit-code --heads origin $B > /dev/null || git -C $L push -q origin origin/main:refs/heads/$B 2>/dev/null
git -C $L fetch -q origin "+refs/heads/$B:refs/remotes/origin/$B"
[ -d $P ] || (cd $L && git worktree add -q -B $B --track $P origin/$B)
mkdir -p $P/$K
for d in $D/x/out/*__*/; do [ -f $d/done ] && { rm -rf $P/$K/$(basename $d); cp -r $d $P/$K/; }; done
if grep -rlaE "/home/|gs://|$PRIVATE_NAMES" $P/$K | head -3 | grep .; then echo "LOCAL NAMES FOUND, not pushed"; exit 1; fi
I=rows/X313/rerun-fcpe/run/snapshots/$V; mkdir -p $P/$I; cp $D/sums.sha256 $P/$I/$vm--$snap.sha256   # the snapshot these keys came from
git -C $P add -f --sparse $K $I
git -C $P diff --cached --quiet || git -C $P commit -q -m "X313 fcpe: VM $V of 15, $n finished keys" -m "$TRAILER"
for t in 1 2 3 4; do git -C $P push -q origin HEAD:refs/heads/$B 2>/dev/null && break; sleep $((t*10)); done
[ "$(git -C $P ls-remote origin refs/heads/$B | cut -f1)" = "$(git -C $P rev-parse HEAD)" ]
rm -rf $D; echo "PUSHED $n keys $(git -C $P rev-parse --short=12 HEAD)"
