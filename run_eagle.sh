#!/bin/bash
# seven clips were packed before all their frames were there: pack them again from the frames on disk
cd /workspace/srv; mkdir -p fix; rm -f fix/* fixlist.txt
for n in 000 013 026 042 049 066 072; do ffmpeg -nostdin -y -loglevel error -framerate 24 -i /workspace/out/$n/%04d.jpg -c:v libx264 -preset fast -crf 14 -pix_fmt yuv420p fix/$n.mp4; echo "EV FIX $n $(ls /workspace/out/$n/*.jpg | wc -l)"; done
cd fix; for f in *.mp4; do split -b 3m -d -a 2 $f $f.; done; ls -l *.mp4.?? | awk '{print $9,$5}' > ../fixlist.tmp; (for n in 000 013 026 042 049 066 072; do echo "#$n $(ls /workspace/out/$n/*.jpg | wc -l) $(md5sum < $n.mp4 | cut -c1-32)"; done) >> ../fixlist.tmp; mv ../fixlist.tmp ../fixlist.txt; echo "EV FIXDONE"
