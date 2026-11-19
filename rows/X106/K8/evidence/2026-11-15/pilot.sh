#!/bin/bash
set -u
D="/home/user/cleverly-tmle/.venv/bin/python drive.py"
# K8 pilots (5 pairs each)
$D k8:20:interaction 100000 5 pilot --arms base,k8 --budget 300 --seed 101
$D k8:20:interaction 100000 5 pilot --arms base,k8a --budget 300 --seed 102
$D k8:20:interaction 100000 5 pilot --arms k8a,k8 --budget 300 --seed 103
$D k8:4:main 100000 5 pilot --arms base,k8 --seed 104
# K4 pilots
$D k4kernel 1000000 5 pilot --arms base,k4 --budget 600 --seed 201
$D k4fit:iptw 1000000 5 pilot --arms base,k4 --budget 600 --seed 202
$D k4fit:tmle 1000000 5 pilot --arms base,k4 --budget 600 --seed 203
# K7 pilots
$D k7:4:10:default 100000 5 pilot --arms base,k7 --seed 301
$D k7:4:10:default 100000 5 pilot --arms base,k7 --case-b k7:4:10:option --seed 302
echo PILOTDONE
