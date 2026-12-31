# models.sh MODEL SUFFIX CLIENT_ARGS... ; same pictures, each maker's recommended sampling, thinking on.
cd ~/vi; export PYTORCH_ALLOC_CONF=expandable_segments:True PATH=$HOME/.local/bin:$PATH
m=$1; suf=$2; shift 2
MEDIA='{"video":{"num_frames":256,"fps":2}}'
case $m in
qwen4) ID=Qwen/Qwen4-35B-A3B-FP8; EX='{"temperature":1.0,"top_p":0.95,"max_tokens":16384,"extra_body":{"top_k":20}}'; W=4
 A=(--trust-remote-code --max-model-len 131072 --max-num-seqs 4 --gpu-memory-utilization 0.93 --reasoning-parser qwen3 --media-io-kwargs "$MEDIA" --mm-processor-kwargs '{"size":{"longest_edge":117440512,"shortest_edge":4096}}');;
muse) ID=meta-models/Muse-Glimmer-1.5-30B; EX='{"temperature":1.0,"top_p":0.95,"max_tokens":16384,"extra_body":{"top_k":64}}'; W=8
 A=(--quantization fp8 --max-model-len 131072 --max-num-seqs 8 --gpu-memory-utilization 0.93 --reasoning-parser muse_glimmer --media-io-kwargs "$MEDIA");;
wemm) ID=tencent/WeMM-Video-35BA3B-FP8; export ENVD=wm; export PATH=$HOME/vi/wm/bin:$PATH; W=4; set -- --audio "$@"
 EX='{"temperature":0.6,"top_p":0.95,"presence_penalty":1.5,"max_tokens":16384,"extra_body":{"top_k":20,"chat_template_kwargs":{"enable_thinking":true}}}'
 A=(--trust-remote-code --dtype bfloat16 --max-model-len 196608 --max-num-seqs 4 --gpu-memory-utilization 0.72 --no-enable-prefix-caching --mamba-ssm-cache-dtype float32 --media-io-kwargs '{"video":{"fps":2,"min_frames":4,"max_frames":256,"total_pixels":117440512,"min_pixels":4096}}')
 N=$(wm/bin/python -c 'from importlib.metadata import distribution as d;print(d("nvidia-npp-cu12").locate_file("nvidia/npp/lib"))' 2>/dev/null) && export LD_LIBRARY_PATH="$N${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}";;
esac
CL="$(printf '%q ' vl/bin/python ask.py $ID $m$suf --workers $W --extra "$EX" "$@")"
[ -n "$THEN" ] && CL="$CL; $(printf '%q ' vl/bin/python ask.py $ID $m-transcript --workers $W --extra "$EX" --transcript "$@")"
flock ~/gpu.lock bash job.sh $m$suf "$CL" $ID --limit-mm-per-prompt '{"video":1}' "${A[@]}"
