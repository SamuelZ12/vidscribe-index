"""report.py OPEN_RUNS CODEX_RUNS: score the open models next to the saved Codex answers. Prints Markdown."""
import json
import random
import sys
from pathlib import Path
from statistics import mean, median

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pilot import SEED, rows

OPEN, CODEX = map(Path, sys.argv[1:3])
MODELS = {'qwen4': 'Qwen4-35B-A3B', 'muse': 'Muse Glimmer 1.5 30B', 'wemm': 'WeMM-Video-35B-A3B'}
# Codex setup: (historical dev folder, attempts it holds)
SAVED = {'stock': ('stock', 1), 'ffmpeg-transcript': ('ffmpeg-transcript', 1)}


def interval(values):
    rng = random.Random(SEED)
    draws = sorted(mean(rng.choices(values, k=len(values))) for _ in range(10000))
    return f'{100 * mean(values):.1f} [{100 * draws[249]:.1f}, {100 * draws[9749]:.1f}]'


def load(paths):
    records = [json.loads(p.read_text()) for p in paths]
    assert len(records) == 3
    return records


def usable(record):
    # Cut-off replies count as wrong, even if a letter appears in them.
    return record['status'] == 'ok' and record.get('finish', 'stop') == 'stop'


def main():
    data = {r['item_id']: r for r in rows()}
    dev = set(json.loads((Path(__file__).resolve().parents[1] / 'split.json').read_text())['dev'])
    raw = {}
    for m in MODELS:
        for setup in ('video', 'transcript'):
            folder = OPEN / f'{m}-{setup}'
            if folder.is_dir():
                raw[m, setup] = {i: load([folder / f"{i.replace('/', '_')}.{k}.json" for k in (1, 2, 3)]) for i in data}
    for setup, (old, count) in SAVED.items():
        raw['codex', setup] = {i: load([CODEX / (old if i in dev and k <= count else f"full-{'dev' if i in dev else 'holdout'}-{setup}") / f'{i}.{k}.json'
                                        for k in (1, 2, 3)]) for i in data}
    score = {s: {i: mean(usable(r) and r['answer'] == data[i]['answer'] for r in rs) for i, rs in v.items()} for s, v in raw.items()}
    audio = [i for i in data if data[i]['audio']]
    silent = [i for i in data if not data[i]['audio']]
    print('| Model | Setup | All 144 | With audio (%d) | Silent (%d) | No usable answer | Median s |\n|---|---|---:|---:|---:|---:|---:|' % (len(audio), len(silent)))
    for s, points in score.items():
        records = [r for rs in raw[s].values() for r in rs]
        bad = sum(not usable(r) for r in records)
        print(f"| {MODELS.get(s[0], 'Codex, gpt-6.2-sol')} | {s[1]} | {interval([points[i] for i in data])} | {100 * mean(points[i] for i in audio):.1f} | "
              f"{100 * mean(points[i] for i in silent):.1f} | {bad}/{len(records)} | {median(r['seconds'] for r in records):.1f} |")
    print(f"\nChance: {100 * mean(r['chance'] for r in data.values()):.1f}%\n\n| Difference | All, points | With audio, points |\n|---|---:|---:|")
    for m, name in MODELS.items():
        for a, b, label in (((m, 'video'), ('codex', 'stock'), f'{name} video minus Codex stock'),
                            ((m, 'transcript'), (m, 'video'), f'{name} transcript minus video')):
            if a in score and b in score:
                print(f'| {label} | {interval([score[a][i] - score[b][i] for i in data])} | {interval([score[a][i] - score[b][i] for i in audio])} |')


if __name__ == '__main__':
    main()
