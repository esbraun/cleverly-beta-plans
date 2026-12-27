cd /tmp/p; . ./env.sh
sed 's/targeting="iterative"/targeting="one_step",step_size=.01/' sim.py > sim1.py
for i in 0 1 2 3; do timeout 110 $PY sim1.py rare 400 logit $((9000+100*i)) 60 drop,iter > o_$i.txt 2>&1 & done; wait; cat o_*.txt > o_all.txt; $PY sm.py o_all.txt | grep "rule\|0 none\|drop\|iter" | head -60
