# stops the rented machine by itself so it can never run on unattended
pip install -q vastai >/dev/null 2>&1
off(){ echo "GUARD-STOP $1"; vastai stop instance $CONTAINER_ID --api-key $CONTAINER_API_KEY; exit; }
T=0; D=0
while true; do sleep 60; T=$((T+1))
 [ -f /workspace/FULL ] || { [ $T -ge 40 ] && off "no go after 40 min"; continue; }
 [ -f /workspace/ALLDONE ] && { D=$((D+1)); [ $D -ge 45 ] && off "done 45 min ago"; }
 [ $T -ge 300 ] && off "5 hour limit"
done
