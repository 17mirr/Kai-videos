#!/bin/bash
# Istanbul film: a few test frames first; the whole film only after go.txt says "full"
R=https://raw.githubusercontent.com/17mirr/Kai-videos/main
curl -sfL "$R/run_ist.sh?$(date +%s)" -o /workspace/run_ist.sh
MODE=test bash /workspace/run_ist.sh
echo "RR WAITING for go"
while true; do g=$(curl -sfL "$R/go.txt?$(date +%s)$RANDOM" | head -1); case "$g" in full*) break;; stop*) echo "RR STOPPED"; exit;; esac; sleep 15; done
set -- $g; touch /workspace/FULL; curl -sfL "$R/run_ist.sh?$(date +%s)" -o /workspace/run_ist.sh
MODE=full W=${2:-4} SPP=${3:-64} bash /workspace/run_ist.sh
touch /workspace/ALLDONE
