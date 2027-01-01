#!/bin/bash
# pack the two-second GPS shot as one clip and cut the film clips into small pieces for a slow line
cd /workspace/srv; mkdir -p parts
[ -s gps4k.mp4 ] || ffmpeg -nostdin -y -loglevel error -framerate 30 -i eagle/g_%03d.png -c:v libx264 -preset slow -crf 13 -pix_fmt yuv420p gps4k.mp4
for f in [0-9]*.mp4 gps4k.mp4; do split -b 3m -d -a 2 $f parts/$f.; done; (cd parts; ls | wc -l > ../n.txt; ls -l | awk 'NR>1{print $9,$5}' > ../list.txt)
echo "EV PARTS $(cat n.txt)"
