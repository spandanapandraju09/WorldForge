"""Build a local viewer and small review images from the Blender sequence."""
import csv
import json
from pathlib import Path
import argparse
from PIL import Image

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('source', type=Path, nargs='?', default=Path('artifacts/north_studio'))
root = parser.parse_args().source
data = json.loads((root / 'manifest.json').read_text())
with (root / data['transitions_file']).open() as stream:
    rows = list(csv.DictReader(stream))
training = root / 'training_320'
training.mkdir(exist_ok=True)
(training / 'transitions.csv').write_bytes((root / 'transitions.csv').read_bytes())
training_data = dict(data, resolution=[320, 180], source_resolution=data['resolution'],
                     resampling='Lanczos')
clips = []
for episode in data['episodes']:
    pairs = [r for r in rows if r['episode_id'] == episode['episode_id']]
    frames = [pairs[0]['frame_t']] + [r['frame_t_plus_1'] for r in pairs]
    clips.append(dict(name=data['environment'], split=episode['split'], frames=frames,
                      actions=[r['action_name'].replace('_',' ') for r in pairs]))
    for frame in frames:
        target = root / 'review' / frame
        target.parent.mkdir(parents=True,exist_ok=True)
        with Image.open(root / frame) as im:
            im.thumbnail((1280,720), Image.Resampling.LANCZOS)
            im.save(target)
        small = training / frame
        small.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(root / frame) as original:
            original.resize((320, 180), Image.Resampling.LANCZOS).save(small)
(training / 'manifest.json').write_text(json.dumps(training_data, indent=2) + '\n')
template = Path(__file__).with_name('viewer.html').read_text()
html = template.replace('/*CLIPS*/',json.dumps(clips)).replace('1920 × 1440','3840 × 2160')
html = html.replace("/*ROOT*/'native/'", "''").replace("/*PREVIEW*/nativeRoot", "'review/'")
(root/'index.html').write_text(html)
