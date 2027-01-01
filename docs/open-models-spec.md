# Open models on Video-Index: rules

Written December 31, 2026, after smoke tests of the server and before scoring any answer. Changes made later are listed in the [report](open-models-report.md).

**Question.** How close do open models that run on one H100 get to Codex CLI with `gpt-6.2-sol` on the 144 questions of Video-Index v1.1?

**Models.** Qwen4-35B-A3B (FP8), Muse Glimmer 1.5 30B (Meta's BF16 weights, converted to FP8 by vLLM at load, because BF16 left no room for video) and WeMM-Video-35B-A3B (FP8, with sound). A model that will not run after reasonable fixes is reported as not run.

**Pictures.** Every model gets the same file per question: at most 256 evenly spaced frames, at most 2 per second, at most 117,440,512 pixels in total and 1280x720 per frame. Each model's own processor may shrink them further. Only WeMM gets the soundtrack.

**Setups.** `video`: the frames and the question. `transcript`: the same, plus vidscribe's timestamped transcript (default Linux model). Three attempts each, seeds 1 to 3, with thinking on and the sampling settings each maker recommends. Output is capped at 16,384 tokens.

**Scoring.** The last "Answer: X" letter against the public key. Errors, cut-off answers and missing letters count as wrong. Requests that fail because the server crashed are rerun; answers are never rerun. Attempts are averaged within a question. Intervals are 95% percentile intervals from 10,000 fixed-seed question resamples.

**Comparisons fixed in advance.** For each model: `video` minus Codex `stock` (video and ffmpeg, no transcript), and `transcript` minus `video`, on all 144 questions and on the 66 with an audio track.

**Limits known in advance.** Codex is an agent that can go back and extract frames at any moment. These models see one fixed set. The public key and questions may be in the open models' training data. The transcripts come from a different speech model than the November Codex runs used.
