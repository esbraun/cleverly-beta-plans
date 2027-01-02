#!/bin/bash
cd ~/c; . .venv/bin/activate; X=~/m/exits.txt
part(){ # part i workers
 local i=$1 t=$SECONDS low=99999999 oom=0 a
 CLEVERLY_TEST_SHARD=$i/8 env --default-signal=INT python -m pytest -q -v -rf -n $2 --dist loadgroup --junitxml=$HOME/m/fast-$i.xml > ~/m/fast-$i.log 2>&1 & local p=$!
 while kill -0 $p 2>/dev/null; do a=$(awk '/MemAvailable/{print $2}' /proc/meminfo); [ $a -lt $low ] && low=$a
  if [ $a -lt 900000 ] && [ $oom = 0 ]; then oom=1; echo "part $i low memory, stopping it" >> $X; kill -INT $p; sleep 20; kill -TERM $p 2>/dev/null; pkill -TERM -P $p; fi; sleep 3; done
 wait $p; local r=$?; grep -qiE "MemoryError|node down|crashed while running" ~/m/fast-$i.log && echo "part $i: worker lost or memory error in the log" >> $X
 echo "part $i n=$2 exit $r seconds $((SECONDS-t)) lowest free MB $((low/1024)) | $(tail -1 ~/m/fast-$i.log)" >> $X
 [ $oom = 0 ] && ! sudo dmesg | tail -50 | grep -q "Out of memory.*$(date +%H)"; }
for i in "$@"; do
 part $i 8 || { mv ~/m/fast-$i.log ~/m/fast-$i.n8-out-of-memory.log; mv ~/m/fast-$i.xml ~/m/fast-$i.n8.xml 2>/dev/null; part $i 4; }
 bash ~/snap.sh part$i || echo "snap FAILED" >> ~/snaps.txt
done
python ~/alone.py >> $X 2>&1
bash ~/snap.sh final || echo "snap FAILED" >> ~/snaps.txt
touch ~/job.done
