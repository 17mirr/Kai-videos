#!/bin/bash
# renders the Istanbul film; MODE=test draws a few frames, MODE=full everything
main(){
R=https://raw.githubusercontent.com/17mirr/Kai-videos/main
export DEBIAN_FRONTEND=noninteractive
T0=$(date +%s); say(){ echo "RR $(( $(date +%s)-T0 ))s $*"; }
mkdir -p /workspace/r /workspace/out /workspace/srv; cd /workspace/r
if [ ! -d bv ]; then
(apt-get update -qq; apt-get install -y -qq libxi6 libxkbcommon0 libsm6 libgl1 libegl1 libxxf86vm1 libxfixes3 libxrender1 ffmpeg) >/dev/null 2>&1 &
curl -LsSf https://astral.sh/uv/install.sh | sh >/dev/null 2>&1; export PATH=$HOME/.local/bin:$PATH
uv venv -q --python 3.13 bv; uv pip install -q --python bv/bin/python bpy==5.3.1 numpy; wait; fi
curl -sfL "$R/ist.tgz?$(date +%s)" | tar xz; say SETUP $(ls ist | wc -l) cores $(nproc); nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
export IROOT=/workspace/r/ist GPU=1 PCT=100 SPP=${SPP:-64}
cd /workspace/srv; (python3 -m http.server 10100 >/dev/null 2>&1 &)
run(){ /workspace/r/bv/bin/python $IROOT/final.py "$@" 2>&1 | grep --line-buffered -E "SHOT|DONE|Error|rror:" | while read l; do say "$l"; done; }
if [ "${MODE:-test}" = test ]; then OUT=/workspace/out_t run test; cd /workspace/out_t; for d in */; do for f in $d*.jpg; do cp $f /workspace/srv/t_${d%/}_$(basename $f); done; done; say TESTDONE $(ls /workspace/srv | wc -l); return; fi
export OUT=/workspace/out; rm -f $OUT/*.lock
for i in $(seq ${W:-4}); do run & sleep 4; done; J=$(jobs -rp | wc -l)
pack(){ for d in $OUT/*/; do n=$(basename $d); [ -f /workspace/srv/$n.mp4 ] && continue; grep -q "SHOT $((10#$n)) " /workspace/full.log || continue; ffmpeg -nostdin -y -loglevel error -framerate 24 -i $d/%04d.jpg -c:v libx264 -preset fast -crf 14 -pix_fmt yuv420p /workspace/srv/.$n.mp4 && mv /workspace/srv/.$n.mp4 /workspace/srv/$n.mp4; done; }
while pgrep -f final.py >/dev/null; do sleep 45; pack; say FR $(find $OUT -name '*.jpg' | wc -l)/11845 clips $(ls /workspace/srv/*.mp4 2>/dev/null | wc -l) $(nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader); done
pack; say ALLDONE $(ls /workspace/srv/*.mp4 | wc -l)
}
main </dev/null 2>&1 | tee -a /workspace/full.log
