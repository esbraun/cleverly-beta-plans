set -e
cd "$W/joined"
export PYTHONPATH="$PWD/src:$PWD" PYTHONHASHSEED=0
python "$E/fresh.py" > "$W/deltas"
bash "$E/pair-check.sh"
cd "$W/part3"
PYTHONPATH="$PWD/src:$PWD" python "$E/fresh.py" > "$W/parent-deltas"
python "$E/deltas.py" > "$E/deltas.txt"
