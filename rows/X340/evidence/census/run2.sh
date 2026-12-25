# run.sh REPS OUT BUDGET TIMEOUT SLUGFILE
mkdir -p $2; cd /home/user/cleverly-tmle; export PYTHONPATH=.
xargs -P 4 -I{} sh -c 'timeout '$4' .venv/bin/python /tmp/census/census2.py {} '$1' '$2' '$3' > '$2'/{}.log 2>&1 || echo "exit $? {}" >> '$2'/exits.txt' < $5
