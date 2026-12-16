#!/bin/bash
P2=/tmp/claude-0/-home-user/5b2ac308-9873-57f8-a3ad-b2d9ab73ba19/scratchpad/p4/proto2
$P2/memq.sh
$P2/redoq.sh
until grep -q DONE $P2/agq.out; do sleep 5; done
$P2/callq.sh
