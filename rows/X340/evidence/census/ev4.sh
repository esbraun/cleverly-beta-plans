# ev4.sh SLUG ONLY N SHARDS BUDGET
cd /home/user/tmle-x340; export PYTHONPATH=.:src ONLY="$2"
for i in $(seq 0 $(($4-1))); do mkdir -p /tmp/census/e4min/$1_$i; SH=$i/$4 /home/user/cleverly-tmle/.venv/bin/python /tmp/census/census4.py $1 $3 /tmp/census/e4min/$1_$i $5 > /tmp/census/e4min/$1_$i/log 2>&1 & done; wait
