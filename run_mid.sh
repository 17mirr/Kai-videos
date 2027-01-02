#!/bin/bash
# After Midnight long film. MODE=test: three full-size frames with timing; MODE=full: everything, resumable
main(){
R=https://raw.githubusercontent.com/17mirr/Kai-videos/main; export DEBIAN_FRONTEND=noninteractive
T0=$(date +%s); say(){ echo "RR $(( $(date +%s)-T0 ))s $*"; }
mkdir -p /workspace/r /workspace/srv; cd /workspace/r
if [ ! -d bv ]; then (apt-get update -qq; apt-get install -y -qq libxi6 libxkbcommon0 libsm6 libgl1 libegl1 libxxf86vm1 libxfixes3 libxrender1 ffmpeg) >/dev/null 2>&1 &
curl -LsSf https://astral.sh/uv/install.sh | sh >/dev/null 2>&1; export PATH=$HOME/.local/bin:$PATH; uv venv -q --python 3.13 bv; uv pip install -q --python bv/bin/python bpy==5.3.1 numpy; wait; fi
curl -sfL "$R/mid.tgz?$(date +%s)" | tar xz; say SETUP cores $(nproc); nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
say LIBS $(ldconfig -p | grep -oE 'lib(nvoptix|cuda|nvidia-ptxjitcompiler|nvidia-rtcore)\.so[.0-9]*' | sort -u | tr '\n' ' ') CAPS $NVIDIA_DRIVER_CAPABILITIES DRV $(nvidia-smi --query-gpu=driver_version --format=csv,noheader)
if fallocate -l 12G /workspace/.probe; then say DISK ok; else say "DISK BAD"; fi; rm -f /workspace/.probe; df -h /workspace | tail -1
export GPU=1 SPP=${SPP:-48}; P=/workspace/r/bv/bin/python; O=/workspace/mid; cd /workspace/srv; (python3 -m http.server 10100 >/dev/null 2>&1 &)
if [ "${MODE:-test}" = test ]; then mkdir -p /workspace/srv/t; for x in "g.kraf .3 .32 .34 .36" "v.sil1 .5 .52 .54" "j.kuc4 .5 .52 .54" "g.bells .5 .52 .54"; do $P /workspace/r/mid/mid.py ${x%% *} /workspace/srv/t ${x#* } 2>&1 | grep -E "^MID|rror:" | while read l; do say "$l"; done; done; say TESTDONE; return; fi
mkdir -p $O /workspace/srv/parts
for k in $(echo "$REDO" | tr ',' ' '); do rm -rf $O/$k.lock $O/$k.ok /workspace/srv/m$k.mp4; rm -f /workspace/srv/parts/m$k.mp4.*; say REDO $k; done
cat > /workspace/r/pack.py <<'Y'
# packs every finished shot as soon as it is done; prints how many shots are still missing
import sys,os,json,subprocess
src=open('/workspace/r/mid/mid.py').read(); i=src.index('def timeline'); ns={'json':json,'HERE':'/workspace/r/mid'}; exec(src[i:src.index('HERE=os.path')],ns); O='/workspace/mid'; S='/workspace/srv'; left=0; L=[]
for k,(sc,sh,a,b) in enumerate(ns['timeline']()):
    if sc=='x': continue
    o=f'{S}/m{k:03d}.mp4'
    if not os.path.exists(o):
        F=[f'{O}/{f:05d}.jpg' for f in range(a,b)]
        if not os.path.exists(f'{O}/{k:03d}.ok') or not all(os.path.exists(f) and os.path.getsize(f)>2000 for f in F): left+=1; continue
        t=f'{S}/.m{k:03d}.mp4'; r=subprocess.run(['ffmpeg','-nostdin','-y','-loglevel','error','-framerate','24','-start_number',str(a),'-i',O+'/%05d.jpg','-frames:v',str(b-a),'-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p',t])
        if r.returncode: left+=1; continue
        subprocess.run(['split','-b','3m','-d','-a','2',t,f'{S}/parts/m{k:03d}.mp4.']); os.rename(t,o)
    L.append(f'{k} {sc} {sh} {b-a} {os.path.getsize(o)}')
open(S+'/list.tmp','w').write('\n'.join(L)+f'\nLEFT {left}\n'); os.replace(S+'/list.tmp',S+'/list.txt'); print(left)
Y
for round in 1 2 3; do
for l in $O/*.lock; do [ -d "$l" ] && [ ! -f "${l%.lock}.ok" ] && rmdir "$l"; done
for i in $(seq ${W:-4}); do ($P /workspace/r/mid/mid.py batch $O 2>&1 | grep --line-buffered -E "^SHOT|^DONE|rror:" | while read l; do say "$l"; done) & sleep 5; done
while pgrep -f "mid.py batch" >/dev/null; do sleep 60; LEFT=$($P /workspace/r/pack.py | tail -1); say FR $(ls $O | grep -c jpg)/13540 left $LEFT $(nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader); done
LEFT=$($P /workspace/r/pack.py | tail -1); say ROUND $round left $LEFT; [ "$LEFT" = 0 ] && break; done
say ALLDONE left $LEFT $(ls /workspace/srv/m*.mp4 | wc -l)
}
main </dev/null 2>&1 | tee -a /workspace/full.log
