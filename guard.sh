# stops the rented machine by itself so it can never run on unattended
pip install -q vastai >/dev/null 2>&1; sleep 1500; echo GUARD-STOP; vastai stop instance $CONTAINER_ID --api-key $CONTAINER_API_KEY
