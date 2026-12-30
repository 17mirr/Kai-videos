#!/bin/bash
# renders the elevator scenes and serves the finished clips on port 10100
R=https://raw.githubusercontent.com/17mirr/Kai-videos/main
export DEBIAN_FRONTEND=noninteractive
T0=$(date +%s); say(){ echo "RR $(( $(date +%s)-T0 ))s $*"; }
mkdir -p /workspace/r /workspace/out /workspace/srv; cd /workspace/r
(apt-get update -qq; apt-get install -y -qq libxi6 libxkbcommon0 libsm6 libgl1 libegl1 libxxf86vm1 libxfixes3 libxrender1 ffmpeg) >/dev/null 2>&1 &
A=$!
for p in aa ab ac; do curl -sfL $R/elev8.part_$p -o p_$p & done
curl -LsSf https://astral.sh/uv/install.sh | sh >/dev/null 2>&1; export PATH=$HOME/.local/bin:$PATH
uv venv -q --python 3.13 bv; uv pip install -q --python bv/bin/python bpy==5.3.1 numpy || uv pip install -q --python bv/bin/python bpy numpy
wait; cat p_* | tar x; say SETUP $(ls elev | wc -l) $(du -sh rb | cut -f1); nvidia-smi --query-gpu=name,memory.used,utilization.gpu --format=csv,noheader
export EROOT=/workspace/r/elev RBROOT=/workspace/r/rb/ OUT=/workspace/out GPU=1
cd /workspace/srv; (python3 -m http.server 10100 >/dev/null 2>&1 &)
pack(){ # shot -> one clip (or a still) in srv
  for d in /workspace/out/*/; do n=$(basename $d); c=$(ls $d | wc -l); [ -f /workspace/srv/.done_$n ] && continue
    [ "$1" = all ] || [ -z "$(find $d -newermt '-150 seconds' -name '*.jpg')" ] || continue
    if [ $c -le 1 ]; then cp $d/*.jpg /workspace/srv/$n.jpg; else f=$(ls $d | head -1); s=$((10#${f%.jpg})); ffmpeg -y -loglevel error -framerate 24 -start_number $s -i $d/%04d.jpg -c:v libx264 -preset fast -crf 11 -pix_fmt yuv444p -color_range pc /workspace/srv/${n}__$s.mkv; fi; touch /workspace/srv/.done_$n; done; }
job(){ local o="$1"; shift; ONLY="$o" timeout 2700 /workspace/r/bv/bin/python $EROOT/sc8.py "$@" 2>&1 | grep --line-buffered -E "SHOT|FAIL|Error|SCENE" | while read l; do say "$l"; done; }
(job car_idle,car_snap,pull_out,wide_fall wide; job "" hall pit pile belt) & 
(job wide_ride,wide_empty,wide_stopped,wide_dark wide; job "" city45 tall ropes) &
(job "" drop; job "" gov; job "" door) &
(job "" strand; job "" wedge; job "" cw; job "" brake) &
sleep 5; while [ $(jobs -r | wc -l) -gt 0 ]; do sleep 60; [ $(( ++K%5 )) = 0 ] && pack part; say FRAMES $(find /workspace/out -name '*.jpg' | wc -l) $(nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader); done
pack all; cd /workspace/srv; tar cf film.tar *.mkv *.jpg; say ALLDONE $(du -m film.tar | cut -f1)MB $(ls | wc -l) files
