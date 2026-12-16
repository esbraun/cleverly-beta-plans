#!/bin/bash
P2=/tmp/claude-0/-home-user/5b2ac308-9873-57f8-a3ad-b2d9ab73ba19/scratchpad/p4/proto2
until grep -q DONE $P2/fitq2.out; do sleep 5; done
$P2/callq.sh
$P2/agq.sh
