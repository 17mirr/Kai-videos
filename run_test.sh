#!/bin/bash
main(){
R=https://raw.githubusercontent.com/17mirr/Kai-videos/main
export DEBIAN_FRONTEND=noninteractive
T0=$(date +%s); say(){ echo "RR $(( $(date +%s)-T0 ))s $*"; }
mkdir -p /workspace/hi /workspace/srv/hi; cd /workspace/r; export PATH=$HOME/.local/bin:$PATH
curl -sfL $R/sc8_hi.py -o elev/sc8_hi.py; say HI-START $(ls /workspace/srv | wc -l)
export EROOT=/workspace/r/elev RBROOT=/workspace/r/rb/ OUT=/workspace/hi GPU=1
cd /workspace/srv; (python3 -m http.server 10100 >/dev/null 2>&1 &)
for d in /workspace/out/*/; do n=$(basename $d); [ -f /workspace/srv/.done_$n ] && continue; k=$(ls $d | wc -l); if [ $k -le 1 ]; then cp $d/*.jpg /workspace/srv/$n.jpg; else f=$(ls $d | head -1); s=$((10#${f%.jpg})); ffmpeg -nostdin -y -loglevel error -framerate 24 -start_number $s -i $d/%04d.jpg -c:v libx264 -preset fast -crf 11 -pix_fmt yuv444p -color_range pc /workspace/srv/${n}__$s.mkv; fi; touch /workspace/srv/.done_$n; done; say PACKED $(ls /workspace/srv | wc -l)
job(){ local o="$1"; shift; ONLY="$o" timeout 1300 /workspace/r/bv/bin/python $EROOT/sc8_hi.py "$@" 2>&1 | grep --line-buffered -E "SHOT|FAIL|Error|SCENE" | while read l; do say "$l"; done; }
(job wide_stopped,car_snap wide) & (job wide_ride,car_idle wide) & (job cw_ride cw; job gov_loop gov; job scars wedge) &
while [ $(jobs -r | wc -l) -gt 0 ]; do sleep 30; say HI $(find /workspace/hi -name '*.jpg' | wc -l); done
for d in /workspace/hi/*/; do n=$(basename $d); [ $n = scars ] && cp $d/*.jpg /workspace/srv/scars.jpg && continue; f=$(ls $d | head -1); s=$((10#${f%.jpg})); ffmpeg -nostdin -y -loglevel error -framerate 24 -start_number $s -i $d/%04d.jpg -c:v libx264 -preset fast -crf 12 -pix_fmt yuv444p -color_range pc /workspace/srv/${n}__$s.mkv; done
cd /workspace/srv; tar cf film.tar *.mkv *.jpg; say HIDONE $(du -m film.tar | cut -f1)MB $(ls | wc -l) files
}
main </dev/null
