#!/bin/bash
# Eagle Vision episode 1: big test frames first; the whole film only after go.txt says "eagle"
R=https://raw.githubusercontent.com/17mirr/Kai-videos/main
curl -sfL "$R/run_eagle2.sh?$(date +%s)" -o /workspace/run_e.sh; MODE=test bash /workspace/run_e.sh; echo "RR WAITING for go"
while true; do g=$(curl -sfL "$R/go.txt?$(date +%s)$RANDOM" | head -1); case "$g" in eagle*) break;; stop*) echo "RR STOPPED"; exit;; esac; sleep 15; done
set -- $g; touch /workspace/FULL; curl -sfL "$R/run_eagle2.sh?$(date +%s)" -o /workspace/run_e.sh; MODE=full W=${2:-3} SPP=${3:-24} bash /workspace/run_e.sh; touch /workspace/ALLDONE
