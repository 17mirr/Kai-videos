#!/bin/bash
# the Istanbul film is done: keep serving its clips and draw the Eagle Vision look tests
# guard.sh is left as it is and stops the machine by itself
R=https://raw.githubusercontent.com/17mirr/Kai-videos/main
cd /workspace/srv && (python3 -m http.server 10100 >/dev/null 2>&1 &)
echo "EV START clips $(ls /workspace/srv/*.mp4 | wc -l)"
curl -sfL "$R/run_eagle.sh?$(date +%s)" -o /workspace/run_eagle.sh; W=4 bash /workspace/run_eagle.sh
