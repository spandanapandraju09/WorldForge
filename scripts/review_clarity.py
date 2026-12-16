"""Keep the longest contiguous usable clip in each MiniWorld recording."""
import argparse
import csv
import json
import shutil
from itertools import groupby
from pathlib import Path

import numpy as np
from PIL import Image


def usable(path, outdoor):
    with Image.open(path) as image:
        if image.size != (1920, 1440) or image.mode != 'RGB':
            raise ValueError(f"Unexpected frame format at {path}")
        rgb = np.asarray(image)
    # A level camera in RoomObjects can see sky above the horizon.
    # In the enclosed scenes, sky anywhere indicates missing geometry.
    region = rgb[720:] if outdoor else rgb
    blue = (region[:, :, 2] == 255) & (region[:, :, 0] < 80) & (region[:, :, 1] > 190)
    return not blue.any() and rgb.std() > 5


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    src, dst = args.source, args.output
    data = json.loads((src / 'manifest.json').read_text())
    with (src / 'transitions.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    dst.mkdir(parents=True, exist_ok=False)
    clips, selected, review = [], [], []
    for episode in data['episodes']:
        seq = [r for r in rows if r['episode_id'] == episode['episode_id']]
        paths = [seq[0]['frame_t']] + [r['frame_t_plus_1'] for r in seq]
        valid = [usable(src / 'native' / p, 'RoomObjects' in episode['environment']) for p in paths]
        groups = [list(indices) for ok, indices in groupby(range(len(paths)), valid.__getitem__) if ok]
        keep = max(groups, key=len, default=[])
        print(episode['episode_id'], len(keep), flush=True)
        if len(keep) < 2:
            continue
        start, end = keep[0], keep[-1]
        frames = paths[start:end+1]
        actions = seq[start:end]
        for base in ('native', '.'):
            (dst / base / episode['frames_directory']).mkdir(parents=True)
            for p in frames:
                shutil.copyfile(src / base / p, dst / base / p)
        selected.extend(actions)
        clips.append(dict(episode, first_step=start, steps_recorded=len(actions),
                          unchanged_native=sum(int(r['unchanged_native']) for r in actions)))
        review.append(dict(name=episode['environment'][10:-3], split=episode['split'],
                           frames=frames, actions=[r['action_name'].replace('_', ' ') for r in actions]))
    if not selected:
        raise ValueError('No usable sequences')
    with (dst / 'transitions.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(selected)
    data.update(episodes=clips, transitions_recorded=len(selected), source_transitions=len(rows))
    (dst / 'manifest.json').write_text(json.dumps(data, indent=2) + '\n')
    template = Path(__file__).with_name('viewer.html').read_text()
    (dst / 'index.html').write_text(template.replace('/*CLIPS*/', json.dumps(review)))


if __name__ == '__main__':
    main()
