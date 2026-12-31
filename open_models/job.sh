#!/bin/bash
# job.sh NAME CLIENT_SCRIPT serve-args... ; run under flock ~/gpu.lock. Starts vLLM, runs client, always stops the server.
cd ~/vi; n=$1; cl=$2; shift 2; mkdir -p logs; ENVD=${ENVD:-vl}
export HF_HUB_OFFLINE=1
setsid $ENVD/bin/vllm serve "$@" --host 127.0.0.1 --port 8000 --allowed-local-media-path $HOME/vi/sampled > logs/$n.server.log 2>&1 & S=$!
trap 'kill -TERM -$S 2>/dev/null; sleep 5; kill -KILL -$S 2>/dev/null; true' EXIT
for i in $(seq 1 300); do curl -sf http://127.0.0.1:8000/health >/dev/null && break; kill -0 $S 2>/dev/null || { echo SERVER_DIED; tail -5 logs/$n.server.log; exit 1; }; sleep 2; done
echo "ready after $SECONDS s"; bash -c "$cl"; echo "JOB_DONE $n $SECONDS s"
