cd /home/user/cleverly-beta-plans/rows/X94/hazard-tuning
export PYTHONPATH=/home/user/x94-b/src
/home/user/x94/.venv/bin/python run.py confirm.json confirm.jsonl > confirm.log 2>&1
/home/user/x94/.venv/bin/python sb_quick.py sb_configs.json sb_quick.jsonl > sb_quick.log 2>&1
