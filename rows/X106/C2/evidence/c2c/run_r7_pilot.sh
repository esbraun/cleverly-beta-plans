PY=/tmp/venv/bin/python
for i in 1 2 3 4 5; do
  $PY drive.py candidate /tmp/wt/c2c 32000 plain    1 7200 c2c-pilot-32k
  $PY drive.py candidate /tmp/wt/c2c 32000 n-jobs=4 1 7200 c2c-pilot-32k
done
