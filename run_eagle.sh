#!/bin/bash
# Eagle Vision: 4K look tests plus the two-second GPS shot
R=https://raw.githubusercontent.com/17mirr/Kai-videos/main; cd /workspace/r; curl -sfL "$R/eagle.tgz?$(date +%s)" | tar xz; export GPU=1 PCT=100; P=/workspace/r/bv/bin/python; O=/workspace/srv/eagle; mkdir -p $O
T0=$(date +%s); say(){ echo "EV $(( $(date +%s)-T0 ))s $*"; }
one(){ [ -s $O/$4 ] && return; SCENE=$1 T=$2 SPP=$3 OUT=$O/.$4 $P eagle/e3d.py 2>&1 | grep -E "E3D|rror" | while read l; do say "$l"; done; mv $O/.$4 $O/$4; }
export -f one say; export P O T0
( for s in "bars 3 128 t_bars.png" "globe 3.9 96 t_globe.png" "globe 0.35 96 t_globe0.png" "gps 1 96 t_gps.png" "dollar 2 128 t_dollar.png" "odo 3 128 t_odo.png" "audit 3 128 t_audit.png"; do echo $s; done; for i in $(seq 0 65); do echo gpsc $(awk "BEGIN{print $i/30}") 96 g_$(printf %03d $i).png; done ) | xargs -P ${W:-4} -L 1 bash -c 'one $0 $1 $2 $3'
say EAGLEDONE $(ls $O | wc -l)
