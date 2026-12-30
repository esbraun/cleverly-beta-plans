#!/bin/bash
# f.sh <step> [args]: VM side of rows/X313/rerun-fcpe/brief.md. Home is /srv/study, so no login name enters a file.
PLANS_AT=5d2f6433056ce44aa253b1a876aebb76c945a667; RUN=ffde0a0dd2e9edc1428c0ebf3fe26ae41e78031b
sudo mkdir -p /srv/study && sudo chown "$(id -u):$(id -g)" /srv/study; cp "$0" /srv/study/f.sh 2>/dev/null
export HOME=/srv/study; cd ~; step=$1; shift
bg() { nohup setsid bash ~/f.sh "$@" > ~/bg-$1.log 2>&1 < /dev/null & echo "$1 begun"; }
case $step in
  setup) # V [1 for the smoke] [old vm, snapshot]
    echo "V=$1 RUN=$RUN${2:+ SMOKE=1}" > ~/vm.env; bg _setup "$3" "$4" ;;
  _setup)
    set -e
    git init -q ~/plans; cd ~/plans; git remote add origin https://github.com/esbraun/cleverly-beta-plans.git
    git sparse-checkout set rows/X313/rerun-fcpe/scripts
    git fetch -q --depth 1 --filter=blob:none origin $PLANS_AT; git checkout -q --detach FETCH_HEAD
    ln -s ~/plans/rows/X313/rerun-fcpe/scripts ~/rerun; bash ~/rerun/g_setup.sh
    [ -z "$1" ] || bash ~/rerun/g_restore.sh "$1" "$2"
    echo "SETUP COMPLETE" ;;
  start) bash ~/rerun/g_start.sh ;;
  status) tail -2 ~/bg-_setup.log; [ -d ~/tmle/.venv ] && [ -e ~/rerun ] && bash ~/rerun/g_status.sh; tail -2 ~/snap.log 2>/dev/null; uptime ;;
  snap) bash ~/rerun/g_snap.sh "$1" ;;
  smoke1) bg _smoke1 ;;
  _smoke1)
    . ~/rerun/g_env.sh
    bash ~/rerun/g_shard.sh 0 && mv ~/out ~/full && . ~/rerun/g_env.sh && tar -C ~ -czf ~/full.tgz full && gcloud storage cp ~/full.tgz "$BUCKET/$(hostname -s)/" > /dev/null 2>&1 && echo "full stored" || { echo "SMOKE1 FAILED"; exit 1; }
    bash ~/rerun/g_start.sh
    until [ "$(find $SCRATCH -name 'chunk-*.parquet' | wc -l)" -ge 2 ]; do sleep 0.5; done
    bash ~/rerun/g_snap.sh smoke-1; echo "SMOKE1 END" ;;
  smoke2) bg _smoke2 "$1" ;;
  _smoke2) # old vm; run after a setup without restore
    . ~/rerun/g_env.sh; OLD=$1; PY=~/tmle/.venv/bin/python
    bash ~/rerun/g_restore.sh $OLD smoke-1 && $PY ~/rerun/g_witness.py mark $SCRATCH || { echo "SMOKE2 FAILED"; exit 1; }
    bash ~/rerun/g_start.sh; until [ -f ~/done.rc ]; do sleep 5; done
    gcloud storage cp "$BUCKET/$OLD/full.tgz" ~/ > /dev/null 2>&1 && tar -C ~ -xzf ~/full.tgz
    $PY ~/rerun/g_witness.py check $O && $PY ~/rerun/resume_check.py ~/full $O; echo "SMOKE2 END rc=$?" ;;
  log) cat ~/bg-_$1.log ;;
esac
