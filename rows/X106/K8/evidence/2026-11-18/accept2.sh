#!/bin/bash
# The K8a vs K8 acceptance cell, which the first resume logic skipped (it matched other cells' records).
set -u
D="/home/user/cleverly-tmle/.venv/bin/python drive.py"
$D k8:20:interaction 100000 7 accept-k8b --arms k8a,k8 --budget 300 --seed 113
echo ACCEPT2DONE
