#!/bin/bash
# Eagle Vision episode 1. MODE=test: one big frame per scene with timing; MODE=full: everything, resumable, then the finished film
main(){
R=https://raw.githubusercontent.com/17mirr/Kai-videos/main; export DEBIAN_FRONTEND=noninteractive
T0=$(date +%s); say(){ echo "RR $(( $(date +%s)-T0 ))s $*"; }
mkdir -p /workspace/r /workspace/srv /workspace/src /workspace/fr /workspace/S; cd /workspace/r
if [ ! -d bv ]; then (apt-get update -qq; apt-get install -y -qq libxi6 libxkbcommon0 libsm6 libgl1 libegl1 libxxf86vm1 libxfixes3 libxrender1 ffmpeg) >/dev/null 2>&1 &
curl -LsSf https://astral.sh/uv/install.sh | sh >/dev/null 2>&1; export PATH=$HOME/.local/bin:$PATH; uv venv -q --python 3.13 bv; uv pip install -q --python bv/bin/python bpy==5.3.1 numpy opencv-python-headless pillow; wait; fi
if [ ! -f eagle/.ok ]; then curl -sfL "$R/ep1.part_aa" > ep.tgz; curl -sfL "$R/ep1.part_ab" >> ep.tgz; tar xzf ep.tgz && touch eagle/.ok; rm ep.tgz; fi
curl -sfL "$R/ep1-fix.tgz?$(date +%s)" | tar xz 2>/dev/null
curl -sfL "$R/eagle-open.mp4" -o /workspace/src/open.mp4; cp eagle/ph/e?.mp4 /workspace/src/
say SETUP cores $(nproc) ram $(free -g | awk '/Mem/{print $2}'); nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
say LIBS $(ldconfig -p | grep -oE 'lib(nvoptix|cuda)\.so[.0-9]*' | sort -u | tr '\n' ' '); if fallocate -l 16G /workspace/.probe; then say DISK ok; else say "DISK BAD"; fi; rm -f /workspace/.probe
export GPU=1 PCT=100 SPP=${SPP:-24}; P=/workspace/r/bv/bin/python; E=/workspace/r/eagle; export MS=2 SRC=/workspace/src FR=/workspace/fr PH=$E/ph OUT=/workspace/S
pgrep -f "http.server 10100" >/dev/null || (cd /workspace/srv; python3 -m http.server 10100 >/dev/null 2>&1 &)
get(){ while read k u z; do f=/workspace/src/$k.mp4; for t in 1 2 3; do [ "$(stat -c %s $f 2>/dev/null)" = "$z" ] && break; curl -sfL "$u" -o $f; done; [ "$(stat -c %s $f)" = "$z" ] || say "SRC BAD $k"; done; }
(split -n r/6 -d $E/cut/src.txt /tmp/sl.; for l in /tmp/sl.0?; do get < $l & done; wait; say SRC $(ls /workspace/src | wc -l) files $(du -sm /workspace/src | cut -f1) MB) &
if [ "${MODE:-test}" = test ]; then cd $E
 t1(){ F=$3 $P r3d.py /workspace/fr $1 $2 $4 2>&1 | grep -E "^E3|rror:" | while read l; do say "$l"; done; }
 (t1 barsa 657 500,501 -.2; t1 third 137 100; t1 gdp 268 200; t1 audit 234 180) & (t1 dollar 195 150,151; t1 gpsc 151 80; t1 bars 179 150) & (t1 ppp 246 200,201; t1 gps 114 60; t1 odo 211 120) & wait %2 %3 %4; wait
 (F=400 $P mapk.py /workspace/fr pac 617; F=200 $P mapk.py /workspace/fr bases 245; F=150 $P mapk.py /workspace/fr china 211) 2>&1 | grep -E "^MP|rror:" | while read l; do say "$l"; done
 say SEG0; OUT=/workspace/ST $P cut/comp.py 32 2>&1 | grep SEG; say SEG1
 mkdir -p /workspace/srv/t; for d in /workspace/fr/*; do for f in $d/*.jpg; do cp $f /workspace/srv/t/$(basename $d)-$(basename $f); done; done; say TESTDONE; return; fi
cd $E; [ -f /workspace/.clean ] || { rm -rf /workspace/fr/*; touch /workspace/.clean; }; NC=$(nproc); rmdir /workspace/fr/*/*.lock /workspace/S/*.lock 2>/dev/null
for w in $(seq ${W:-3}); do (while read s n t; do $P r3d.py /workspace/fr $s $n $t </dev/null 2>&1 | grep -E "rror:"; done < cut/jobs3d.txt) & sleep 4; done
maps(){ tac cut/jobsmap.txt | while read s n f; do F=$f TH=1 $P mapk.py /workspace/fr $s $n </dev/null 2>&1 | grep -E "rror:"; done; }
MP=$(( NC/5 )); [ $MP -gt 6 ] && MP=6; [ $MP -lt 1 ] && MP=1; for w in $(seq $MP); do maps & sleep 2; done
ids(){ $P - "$1" <<'Y'
import sys; sys.path.insert(0,'/workspace/r/eagle/cut'); import plan
q=sys.argv[1]; print(','.join(str(s[0]) for s in plan.segs() if (s[3]=='q')==(q=='q')))
Y
}
CP=$(( NC/5 )); [ $CP -gt 8 ] && CP=8; [ $CP -lt 2 ] && CP=2
(while [ $(ls /workspace/src/*.mp4 | wc -l) -lt 32 ]; do sleep 5; done; sleep 60; for w in $(seq $CP); do $P cut/comp.py $(ids v) 2>&1 | grep -E "SEG|rror:" & sleep 1; done; wait; say VDONE $(ls /workspace/S/???.mp4 | wc -l)) &
while pgrep -f "r3d.py|mapk.py|comp.py" >/dev/null; do sleep 60; say FR $(find /workspace/fr -name '*.jpg' ! -name '*tmp*' | wc -l)/4699 3D $(for s in $(cut -d' ' -f1 cut/jobs3d.txt); do ls /workspace/fr/$s 2>/dev/null; done | grep -c '[0-9]\.jpg$')/2392 SEG $(ls /workspace/S/???.mp4 2>/dev/null | wc -l) $(nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader); done
rmdir /workspace/S/*.lock /workspace/fr/*/*.lock 2>/dev/null
for r in 1 2; do while read s n t; do $P r3d.py /workspace/fr $s $n $t </dev/null 2>&1 | grep -E "^E3|rror:"; done < cut/jobs3d.txt; maps; done
CP=$(( NC/3 )); [ $CP -gt 14 ] && CP=14; for r in 1 2; do for w in $(seq $CP); do $P cut/comp.py all 2>&1 | grep -E "SEG|rror:" & sleep .5; done; while pgrep -f comp.py >/dev/null; do sleep 5; done; rmdir /workspace/S/*.lock 2>/dev/null; done
say SEGS $(ls /workspace/S/???.mp4 | wc -l)/140
fin
say ALLDONE
}
fin(){ cd /workspace/S; ls ???.mp4 | sed "s/.*/file '&'/" > l.txt
ffmpeg -nostdin -y -loglevel error -f concat -safe 0 -i l.txt -i $E/cut/mix.flac -map 0:v -map 1:a -c:v hevc_nvenc -preset p6 -tune hq -rc vbr -cq 21 -b:v 0 -maxrate 60M -bufsize 120M -pix_fmt yuv420p -tag:v hvc1 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 384k -movflags +faststart /workspace/srv/.m.mp4 && mv /workspace/srv/.m.mp4 /workspace/srv/master.mp4; say MASTER $(stat -c %s /workspace/srv/master.mp4) $(ffprobe -v error -show_entries format=duration -of csv=p=0 /workspace/srv/master.mp4)
ffmpeg -nostdin -y -loglevel error -f concat -safe 0 -i l.txt -i $E/cut/mix.flac -map 0:v -map 1:a -vf scale=1920:1080:flags=lanczos -c:v libx264 -preset medium -b:v 4300k -maxrate 8M -bufsize 16M -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart /workspace/srv/.w.mp4 && mv /workspace/srv/.w.mp4 /workspace/srv/watch.mp4; say WATCH $(stat -c %s /workspace/srv/watch.mp4)
cd /workspace/srv; md5sum master.mp4 watch.mp4 > md5.txt; (cd /workspace/fr; for d in *; do echo $d $(ls $d/*.jpg | wc -l); done) >> md5.txt; cp /workspace/full.log /workspace/srv/log.txt; }
main </dev/null 2>&1 | tee -a /workspace/full.log
