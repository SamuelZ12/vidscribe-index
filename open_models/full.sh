# full.sh MODEL...: one server and one GPU lock per attempt and setup, so other jobs get turns.
cd ~/vi
for m in "$@"; do for k in 1 2 3; do for s in video transcript; do
 x=(); [ $s = transcript ] && x=(--transcript)
 for try in 1 2 3 4 5; do n=$(ls runs/$m-$s/*.$k.json 2>/dev/null | wc -l); [ $n = 144 ] && break; echo "== $m $s $k try $try have $n $(date +%H:%M)"; bash models.sh $m -$s --only $k "${x[@]}" | grep -vE '^[^ ]+ [0-9] ok '; done
 echo "HAVE $m $s $k $(ls runs/$m-$s/*.$k.json | wc -l)"
done; done; echo "MODEL_ENDED $m $(cat runs/$m-video/*.json runs/$m-transcript/*.json | grep -o '"attempt"' | wc -l)/864"; done
