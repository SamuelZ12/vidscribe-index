# Open models on Video-Index v1.1

Three open models that fit on one 80 GB H100 scored far below Codex CLI with `gpt-6.2-sol` on the 144 questions. With frames alone, all three also scored below random guessing. Adding vidscribe's transcript raised Qwen4's score. The gains for the other two models are not clear of zero.

Run December 31, 2026. The [rules](open-models-spec.md) were fixed before any answer was scored.

## Results

Accuracy in percent, three attempts per question, with 95% intervals over questions.

| Model | Setup | All 144 | With audio (66) | Silent (78) | No usable answer | Median s |
|---|---|---:|---:|---:|---:|---:|
| Qwen4-35B-A3B | video | 12.0 [7.9, 16.7] | 11.6 | 12.4 | 1/432 | 27.8 |
| Qwen4-35B-A3B | transcript | 18.1 [12.5, 23.8] | 25.3 | 12.0 | 7/432 | 25.3 |
| Muse Glimmer 1.5 30B | video | 16.2 [11.3, 21.5] | 18.2 | 14.5 | 15/432 | 84.3 |
| Muse Glimmer 1.5 30B | transcript | 19.7 [14.1, 25.7] | 24.2 | 15.8 | 16/432 | 86.0 |
| WeMM-Video-35B-A3B | video | 10.6 [6.7, 15.0] | 13.6 | 8.1 | 3/432 | 31.3 |
| WeMM-Video-35B-A3B | transcript | 13.4 [9.0, 18.1] | 17.7 | 9.8 | 7/432 | 34.8 |
| Codex, gpt-6.2-sol | stock | 37.7 [30.8, 44.7] | 31.3 | 43.2 | 0/432 | 26.7 |
| Codex, gpt-6.2-sol | ffmpeg-transcript | 35.2 [28.2, 42.4] | 32.8 | 37.2 | 0/432 | 23.4 |

Chance: 24.8%

| Difference | All, points | With audio, points |
|---|---:|---:|
| Qwen4-35B-A3B video minus Codex stock | -25.7 [-33.1, -18.1] | -19.7 [-30.8, -9.1] |
| Qwen4-35B-A3B transcript minus video | 6.0 [0.9, 11.3] | 13.6 [4.5, 23.2] |
| Muse Glimmer 1.5 30B video minus Codex stock | -21.5 [-29.9, -13.2] | -13.1 [-24.2, -2.0] |
| Muse Glimmer 1.5 30B transcript minus video | 3.5 [-0.2, 7.4] | 6.1 [-0.5, 13.1] |
| WeMM-Video-35B-A3B video minus Codex stock | -27.1 [-34.3, -20.1] | -17.7 [-27.3, -8.1] |
| WeMM-Video-35B-A3B transcript minus video | 2.8 [-0.5, 6.2] | 4.0 [-1.0, 10.1] |

`video` gives the model the frames and the question. `transcript` adds vidscribe's timestamped transcript. The Codex rows are the saved runs from the [full report](full-report.md), rescored by the same script. Median seconds for the open models covers the request only, with four questions running at once (eight for Muse). No row includes the time to make the transcript.

## Why scores fall below chance

With the transcript, Muse is not clearly below chance (-5.1 points [-11.0, 1.1]), and on questions with audio Qwen4 and Muse score about at chance.

Video-Index v1.1 was [built by removing questions](https://huggingface.co/datasets/Video-Index/Video-Index-v1-1) that leading agents all answered correctly. That leaves many questions where a wrong option looks right. Codex shows the same pattern when it cannot see the video: with only a transcript it scored 9.0% on the 78 silent videos. With frames alone, Qwen4 and Muse shared the same clear most common wrong answer on 71 of the 144 questions. So a score below chance here does not mean a model does worse than guessing on ordinary video questions.

## Limits

- **This does not isolate the model.** Codex is an agent that can go back and extract frames at any moment. The open models see one fixed set of at most 256 frames, which is sparse for a two-hour video. Only WeMM hears the sound.
- **The models ran compressed.** All three used 8-bit weights (FP8). Qwen4 and WeMM came that way from their makers. vLLM converted Muse's BF16 weights at load, because BF16 left no room for video.
- **The transcripts differ.** The open models got transcripts from vidscribe's default Linux model. The November Codex runs used a different speech model, so compare the transcript rows across agents with care.
- **Training data may overlap.** The questions and key are public and come from 33 public benchmarks.
- **Several comparisons, no correction.** Qwen4's transcript gain is one of three transcript comparisons, and its interval starts close to zero.

## Changes after the rules were fixed

- Muse and WeMM server settings were adjusted until they ran. No prompt, picture, sampling setting or scoring rule changed.
- WeMM's first full run crashed when its audio encoder ran out of GPU memory. Unanswered questions were rerun with more memory left free. Answers from before the crashes were kept.
- That rerun also lowered WeMM's input limit, which rejected the longest transcript question (`VideoOdyssey_1535`) in all three attempts. It was rerun with a higher limit. The Qwen4 and Muse scores were already known at that point.
- For Qwen4 and Muse, a client bug discarded the text of the 39 replies that had no final answer. Their run times fit hitting the output cap, and they count as wrong, but the text can no longer be checked.
- The scorer at first accepted a letter found in a cut-off reply. It was corrected to match the rules, which turned one WeMM answer from right to wrong.
- A reply that gives only the letter counts as an answer. The scorer did this from the start, and the rules did not say so.

## Setup

| Model | Weights | Revision | Server |
|---|---|---|---|
| Qwen4-35B-A3B | `Qwen/Qwen4-35B-A3B-FP8` | `96ea0a8` | vLLM 0.36.0 |
| Muse Glimmer 1.5 30B | `meta-models/Muse-Glimmer-1.5-30B` | `4bc2b40` | vLLM 0.36.0, `--quantization fp8` |
| WeMM-Video-35B-A3B | `tencent/WeMM-Video-35BA3B-FP8` | `350f562` | vLLM 0.18.0 with Tencent's patch |

The scripts are in [`open_models/`](../open_models). They expect the videos, transcripts and environments under `~/vi` on the GPU machine. `sample.py` makes the shared frames, `full.sh` runs a model, and `report.py` prints the tables above.
