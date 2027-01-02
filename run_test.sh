#!/bin/bash
# after the render: cut the finished files into pieces for a slow line
cd /workspace/srv; (python3 -m http.server 10100 >/dev/null 2>&1 &)
mkdir -p p; for f in watch:60m master:120m; do n=${f%%:*}; [ -f p/$n.ok ] || { split -b ${f##*:} -d -a 2 $n.mp4 p/$n.; touch p/$n.ok; }; done
(cd p; md5sum watch.?? master.?? > md5.txt); E=/workspace/r/eagle
ffmpeg -nostdin -y -loglevel error -i master.mp4 -vf "fps=1/3,scale=640:-2,tile=8x13" -q:v 4 -frames:v 2 p/sheet%d.jpg
for t in 47.5 79 84 96 117 130 207 234 250 329 335 408 417 449 494 525 534 541 548 597; do ffmpeg -nostdin -y -loglevel error -ss $t -i master.mp4 -frames:v 1 -q:v 3 p/f$t.jpg; done; echo "RR PIECES"
