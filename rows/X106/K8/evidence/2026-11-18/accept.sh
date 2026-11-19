#!/bin/bash
# X106 K4/K7/K8 acceptance runs. Fresh pairs, seeds distinct from the pilots; pilot pairs excluded.
set -u
D="/home/user/cleverly-tmle/.venv/bin/python drive.py"
# K4
$D k4kernel 1000000 7 accept --arms base,k4 --budget 600 --seed 211
$D k4fit:iptw 1000000 7 accept --arms base,k4 --budget 600 --seed 212
$D k4fit:tmle 1000000 7 accept --arms base,k4 --budget 600 --seed 213
$D k4kernel:10000 1000000 3 descriptive --arms base,k4 --budget 600 --seed 214
$D k4kernel 100000 3 descriptive --arms base,k4 --seed 215
$D k4fit:ctmle 1000000 3 descriptive --arms base,k4 --budget 600 --seed 216
$D k4fit:iptw3 1000000 3 descriptive --arms base,k4 --budget 600 --seed 217
$D k4fit:iptw 10000 5 pilot --arms base,k4 --seed 218
$D k4fit:iptw 10000 7 accept --arms base,k4 --seed 219
# K7
$D k7:4:10:default 100000 25 accept --arms base,k7 --seed 311
$D k7:4:10:default 100000 7 accept --arms base,k7 --case-b k7:4:10:option --seed 312
$D k7:4:20:default 100000 3 trace --arms base,k7 --case-b k7:4:20:option --trace --seed 313
$D k7:4:20:default 100000 5 peak --arms base,k7 --case-b k7:4:20:option --seed 314
$D k7:4:10:default 100000 3 trace --arms base,k7 --trace --seed 315
$D k7:4:5:option:noadjust 100000 1 flat --arms k7,base --case-b k7:4:5:default:noadjust --trace --seed 316
$D k7:4:20:option:noadjust 100000 1 flat --arms k7,base --case-b k7:4:20:default:noadjust --trace --seed 317
$D k7:4:5:default 10000 5 pilot --arms base,k7 --seed 318
$D k7:4:5:default 10000 7 accept --arms base,k7 --seed 319
$D k7:4:5:default 10000 5 pilot --arms base,k7 --case-b k7:4:5:option --seed 320
$D k7:4:5:default 10000 7 accept --arms base,k7 --case-b k7:4:5:option --seed 321
# K8
$D k8:20:interaction 100000 7 accept --arms base,k8 --budget 300 --seed 111
$D k8:20:interaction 100000 9 accept --arms base,k8a --budget 300 --seed 112
$D k8:20:interaction 100000 7 accept --arms k8a,k8 --budget 300 --seed 113
$D k8:20:interaction 100000 3 trace --arms k8a,k8 --budget 300 --trace --seed 114
$D k8:4:main 100000 7 accept --arms base,k8 --seed 115
$D k8:4:main 10000 5 pilot --arms base,k8 --seed 116
$D k8:4:main 10000 7 accept --arms base,k8 --seed 117
$D k8:20:interaction 10000 5 pilot --arms base,k8 --seed 118
$D k8:20:interaction 10000 7 accept --arms base,k8 --seed 119
$D k8:20:interaction 300000 3 ladder --arms base,k8 --budget 600 --seed 120
# capacity, one run per arm, last (the baseline may hit the guard)
$D k7:4:20:default 1000000 1 capacity --arms base,k7 --case-b k7:4:20:option --budget 1800 --seed 322
$D k8:20:interaction 1000000 1 capacity --arms base,k8 --budget 1800 --seed 121
echo ACCEPTDONE
