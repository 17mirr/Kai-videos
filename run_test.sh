#!/bin/bash
# after the render: cut the finished files into pieces for a slow line
if [ ! -f /workspace/.fix3 ]; then R=https://raw.githubusercontent.com/17mirr/Kai-videos/main; for k in 003 014 017 020 030 031 036 049 050 051 052 053 058 068 069 071 077 103 115 137; do rm -rf /workspace/S/$k.*; done; rm -rf /workspace/srv/p /workspace/srv/*.mp4 /workspace/srv/.?.mp4 /workspace/srv/md5.txt
curl -sfL "$R/run_eagle2.sh?$(date +%s)" -o /workspace/run_e.sh; MODE=full W=1 SPP=32 bash /workspace/run_e.sh; touch /workspace/.fix3; fi
cd /workspace/srv; (python3 -m http.server 10100 >/dev/null 2>&1 &)
mkdir -p p; for f in watch:60m master:120m; do n=${f%%:*}; [ -f p/$n.ok ] || { split -b ${f##*:} -d -a 2 $n.mp4 p/$n.; touch p/$n.ok; }; done
cp /workspace/full.log log.txt; (cd p; md5sum watch.?? master.?? > md5.txt); E=/workspace/r/eagle
ffmpeg -nostdin -y -loglevel error -i master.mp4 -vf "fps=1/3,scale=640:-2,tile=8x13" -q:v 4 -frames:v 2 p/sheet%d.jpg
for t in 47.5 79 84 96 117 130 207 234 250 329 335 408 417 449 494 525 534 541 548 597; do ffmpeg -nostdin -y -loglevel error -ss $t -i master.mp4 -frames:v 1 -q:v 3 p/f$t.jpg; done; echo ok > p/done.txt; echo "RR PIECES"
