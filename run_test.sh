#!/bin/bash
# After Midnight: a few full-size frames first; the whole film only after go.txt says "mid"
R=https://raw.githubusercontent.com/17mirr/Kai-videos/main
curl -sfL "$R/run_mid.sh?$(date +%s)" -o /workspace/run_mid.sh; MODE=test bash /workspace/run_mid.sh; echo "RR WAITING for go"
while true; do g=$(curl -sfL "$R/go.txt?$(date +%s)$RANDOM" | head -1); case "$g" in mid*) break;; stop*) echo "RR STOPPED"; exit;; esac; sleep 15; done
set -- $g; touch /workspace/FULL; curl -sfL "$R/run_mid.sh?$(date +%s)" -o /workspace/run_mid.sh; MODE=full REDO=$4 W=${2:-4} SPP=${3:-48} bash /workspace/run_mid.sh; touch /workspace/ALLDONE
