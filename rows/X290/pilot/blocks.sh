cd /tmp/acc; export OMP_NUM_THREADS=1
for i in 0 1 2 3 4 5 6 7 8 9; do for c in binary:10000000 gauss:11000000; do
 [ $i -gt 2 ] && [ ${c%%:*} = gauss ] && continue
 n=${c%%:*}; s=$(( ${c##*:} + i*10000 )); f=blk/$n-$i.txt
 [ -s $f ] || { /home/user/cleverly-tmle/.venv/bin/python sim_oracle.py $n 10000 $s > $f.tmp 2>&1 && mv $f.tmp $f; }
done; done
