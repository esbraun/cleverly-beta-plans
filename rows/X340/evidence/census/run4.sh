# run4.sh REPS OUT BUDGET TIMEOUT SLUGFILE JOBS
mkdir -p $2; cd /home/user/tmle-x340; export PYTHONPATH=.:src
xargs -P $6 -I{} sh -c 'timeout '$4' /home/user/cleverly-tmle/.venv/bin/python /tmp/census/census4.py {} '$1' '$2' '$3' > '$2'/{}.log 2>&1 || echo "exit $? {}" >> '$2'/exits.txt' < $5
