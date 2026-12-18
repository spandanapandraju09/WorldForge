# World-Forge: Dataset & VAE Work

This branch contains a reproducible MiniWorld pilot dataset and two VAE baselines:

- `scripts/train_frame_vae.py` learns a frame-wise visual representation.
- `scripts/train_action_conditioned_vae.py` predicts the next frame from the current frame and action.
- `scripts/evaluate_rollouts.py` measures how prediction quality changes when model predictions are fed back over multiple steps.

## Dataset

The pilot uses `MiniWorld-Hallway-v0`, stores RGB PNG frames, and maps each action at time *t* to the recorded frame at *t + 1*. Episodes are split into train, validation, and test sets to keep frames from the same episode together.

To collect a new pilot (requires Gymnasium, MiniWorld, and Pillow):

```bash
python scripts/collect_pilot.py --episodes 12 --steps 60 --seed 2026 --output dataset_pilot
```

## Train the action-conditioned VAE

Install the project’s PyTorch and NumPy dependencies in your Python environment, then run:

```bash
python scripts/train_action_conditioned_vae.py --dataset dataset_pilot --output artifacts/temporal_vae
```

This writes the checkpoint, split metrics, and one-step test prediction preview to `artifacts/temporal_vae`.

## Evaluate autoregressive rollouts

After training the current model architecture, run:

```bash
python scripts/evaluate_rollouts.py --dataset dataset_pilot --checkpoint artifacts/temporal_vae/action_conditioned_vae.pt --split test --horizons 1 3 5 10
```

The evaluator reports MSE, PSNR, MAE, SSIM, and comparison with a persistence baseline at each requested horizon. It writes `rollout_metrics.json` and `rollout_preview.png` under `artifacts/rollout_eval`. At each step, the predicted image becomes the input to the next step, so the longer horizons show accumulated model drift.

The pilot is intended for validating the data and training pipeline. It is small and does not establish performance on broader environments or long video sequences.

## Native capture review

Open [the local sequence viewer](artifacts/sequence_review/index.html) in a browser.
The 1920 × 1440 PNGs are rendered directly in MiniWorld. The 80 × 60 copies
are for the existing VAE. CSV paths are relative to the compact dataset root.
Prefix them with `native/` for the full resolution images.

The local review contains 61 frames in nine short clips from Hallway, FourRooms
and RoomObjects. The original capture had 144 transitions. The review keeps
52 transitions after selecting the longest contiguous run in each episode
without unexpected sky pixels or very low contrast. This heuristic can miss
defects or exclude valid frames. The sample is for visual review and is too
small for performance claims. Step numbers refer to the original capture.

To reproduce in fresh directories with Python 3.11, MiniWorld 2.1.0,
Gymnasium 1.4.0, pyglet 1.5.31, NumPy and Pillow on macOS, run

```bash
python scripts/collect_offscreen_mac.py --output artifacts/raw_repeat
python scripts/review_clarity.py artifacts/raw_repeat artifacts/review_repeat
```

The offscreen renderer subdivides rectangular walls and floors and uses a
0.25 near plane to reduce clipping. On a desktop with a display, the standard
renderer is available through scripts/collect_clarity.py. Rendering can differ
between graphics drivers. Keep raw captures separate from reviewed data.

## North Studio · Blender 4K pilot

Open [North_Studio.blend](North_Studio.blend) for the animated corridor or
[the local viewer](artifacts/north_studio/index.html) to step through saved
frames. Play advances at two actions per second for inspection. Click an
image for its full PNG. The Blender timeline uses 24 fps to preview a sequence
of discrete camera poses. Its frame rate does not represent walking speed.

The initial route contains 13 observations and 12 transitions in a single
training episode. The first Blender frame corresponds to frame_000000.png.
The camera starts at eye height (1.58 m) and moves forward 0.32 m or turns
10 degrees per action. The CSV records the action between each pair of
images. The JSON manifest includes positions and headings. Camera paths are
scripted and do not simulate collisions or sensor noise.

| Local artifact under artifacts/north_studio | Purpose |
| --- | --- |
| train/episode_0000 | 3840 × 2160 RGB PNG originals |
| transitions.csv | Frame pairs, action IDs and action names |
| manifest.json | Capture settings and absolute camera poses |
| review | 1280 × 720 previews |
| training_320 | 320 × 180 RGB copies with matching CSV and manifest |

### Reproduction

The scene builder uses Blender's bundled Python. It creates the geometry,
materials, lights and camera procedurally. The existing WorldForge_4K.blend
is the starting template. Run in a separate Blender process because the
builder replaces the objects in the loaded scene. It saves North_Studio.blend
with the first animated route, then renders individual poses. The original
template is preserved. A new run rewrites the generated scene and renders.

From the project root on macOS, these commands reproduce the first route in
a new output folder. The viewer builder needs Python with Pillow.

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b WorldForge_4K.blend --python-exit-code 1 -P scripts/blender_corridor.py -- --output artifacts/north_repeat --samples 6
python scripts/review_studio.py artifacts/north_repeat
```

Cycles uses CPU rendering and denoising. Six samples favor turnaround time.
Inspect fine textures and shadow stability before choosing the sample count
for larger runs. To capture all three scripted routes, add `--episodes 3`
and use a fresh output folder. Training scripts expect train, validation and
test episodes. For Blender input, give them the training_320 directory. Set
a separate model output directory to preserve the earlier MiniWorld models.
All routes share a scene, so results only measure performance within that
environment. Generalization requires additional scenes held out from training.

## Phase 2 · Five environments

[Local viewer](artifacts/phase2/index.html) · [Quality report](artifacts/phase2/quality.json) · [VAE metrics](artifacts/phase2/vae/metrics.json)

North Studio, Loft, Office, Warehouse and Market Street each contain ten
seeded walks. The first seven per scene are training routes, two are
validation routes and one is a test route. The split is by route and
starting depth. Neighboring routes may cover similar parts of the scene.
All five environments appear in training, so the scores describe familiar
environments. A scene holdout is needed to measure performance in new ones.

Each walk visits ten positions along a clear aisle. Cycles renders a level
512 × 288 RGB image at each position with a 264 pixel focal length and
three denoised samples. The local run used CPU rendering. Each source
yields ten 320 × 180 pinhole views (240 pixel focal length) at 2° intervals
from −9° to +9° or in reverse order. The projection rotates the camera
ray about the optical center and samples the source with bicubic filtering.
Only forward motion requires a new render. The next position is 28 cm
along the final heading. All source and output poses use metres and
clockwise degrees from +Y. No collision or sensor physics are simulated.

The dataset contains ten correlated views per source. Count the 500
positions separately from the 5,000 output views. A route contains 90
turns and nine translations. During downstream action training, report
forward and turn metrics separately because of the imbalance. The 4K
North Studio pilot is separate from this training dataset.

### Local reproduction

Run from the repository root using Python with torch, numpy and Pillow,
and Blender 5.3.1. The script defaults to the macOS Blender application.

```bash
python scripts/phase2.py --epochs 10
```

The pipeline reuses existing scenes and source frames. To retrain using
the same raw captures, pass `--reuse-sources`. Archive the entire
`artifacts/phase2` folder before changing route parameters or render settings
to prevent mixing versions. The scripts keep generated data local.

Each training epoch uses one random 80 × 60 patch per training image.
The convolutional VAE evaluates full 320 × 180 images using the posterior
mean. Checkpoint selection uses the fifth view of each validation position.
Final metrics include all validation and test images and per-scene scores.
PSNR uses aggregate MSE on normalized RGB. SSIM averages 7 × 7 local scores.
Temporal delta MAE compares changes between successive reconstructions
and the corresponding observed changes. This is frame reconstruction,
not action-conditioned prediction.

### First local Phase 2 run

The audit found 5,000 distinct decoded RGB images across 50 routes and
verified 4,950 pose changes. Of these, 2,250 turn left, 2,250 turn right
and 450 go forward. For one-step experiments, dataset/balanced_train.csv
indexes 315 training pairs per action selected within each training route.
Rows in that index are not contiguous. Always use transitions.csv for rollouts.

| Test route | PSNR (dB) | SSIM | MAE |
| --- | ---: | ---: | ---: |
| North Studio | 25.81 | 0.820 | 0.0290 |
| Loft | 27.34 | 0.869 | 0.0284 |
| Office | 27.74 | 0.879 | 0.0264 |
| Warehouse | 28.22 | 0.857 | 0.0238 |
| Market Street | 27.58 | 0.856 | 0.0288 |
| All 500 test views | 27.26 | 0.856 | 0.0273 |

Epoch 10 of 10 yielded the lowest validation subset MAE (0.0294).
The model retains scene layout and large edges. Text, thin objects and
foliage lose definition. The held-out routes tend toward the ends of
the aisles, which limits how well they represent full walks. The five
test walks provide only 50 independent camera locations, with correlated
views along each path.

North_Studio_Metal.blend uses GPU Compute in the desktop application.
The first Metal render of frame 10 took 6 min 10 s including kernel
compilation under concurrent load. Timing is not comparable to a warm
CPU or GPU benchmark. The background process only exposed CPU devices.

## Phase 3 — Frame refinement and action-conditioned prediction

Open [the local comparison](artifacts/phase3/index.html) to play ten actions
on each test route. To rebuild from the existing Phase 2 dataset and frame
checkpoint, run `.venv/bin/python scripts/phase3.py` from the repository
root. This replaces local Phase 3 outputs. To refresh just the report,
run `.venv/bin/python scripts/phase3_viewer.py`.

Both models trained for eight epochs. The frame VAE adds an image-gradient
loss to preserve edges. Epoch 7 reduced test MAE from 0.02729 to 0.01912
across 500 views. PSNR rose from 27.26 to 29.21 dB and SSIM from 0.856
to 0.886. Model inputs remain 320 × 180.

The separate conditional motion VAE learns depth and flow corrections to
camera geometry from 945 balanced pairs. Epoch 4 minimized the average
of the three action-specific validation errors. At inference the model
uses the prior mean, current RGB and action. Each predicted view feeds
the next step. Geometry alone uses fixed 7 m depth. Hold repeats the start.

| Steps | Starts | Hold MAE | Geometry MAE | Motion VAE MAE | Motion VAE SSIM |
|---:|---:|---:|---:|---:|---:|
| 1 | 495 | 0.074294 | 0.008959 | 0.008796 | 0.9637 |
| 3 | 485 | 0.119258 | 0.022611 | 0.022289 | 0.8971 |
| 5 | 475 | 0.139293 | 0.033830 | 0.033505 | 0.8443 |
| 10 | 450 | 0.151358 | 0.051475 | 0.051405 | 0.7664 |

On 45 forward steps MAE fell from 0.026648 to 0.024826 versus geometry.
The 450 turns showed no improvement. Test routes overlap in scene content
with training, and neighboring starts share frames. These results measure
performance on familiar environments. Repeated warping blurs detail and
stretches edges because the model cannot generate newly visible content.

## Dataset and VAE handoff

The six-route benchmark uses two Blender environments, a ticket hall and a
reading room. Both were created after the models were frozen. Each has three
scripted 11-frame routes with changes in position and heading. All 66 original
RGB observations are 1920 × 1080 PNGs. Each route has ten labeled transitions.
Action IDs are 0 for a 2° left turn, 1 for a 2° right turn and 2 for a 0.28 m
forward step. Positions are in metres, with heading clockwise from +Y.
The pinhole camera uses a 27 mm lens and a 36 mm horizontal sensor.

Open [the offline comparison](artifacts/phase7/index.html) from a local checkout.
Each clip begins at the same recorded image and shows Blender, the Phase 5
640 × 360 model, and the fixed-depth geometry baseline side by side.
The viewer uses presentation timing. It is not a measurement of inference speed.

| Component | File |
| --- | --- |
| Native dataset with route poses | `artifacts/phase7/<environment>_<route>/` |
| Transition index (filenames relative to each route) | `artifacts/phase7/transitions.csv` |
| Frozen frame VAE | `artifacts/phase3/frame/frame_vae.pt` |
| Phase 5 motion model for the viewer | `artifacts/phase5/motion_640.pt` |
| Frame reconstruction and motion scores by route | `artifacts/phase7/metrics.json` |
| Latent sequences, actions and split assignments | `artifacts/phase7/latents/` |

### Use the encoded dataset

Each NPZ stores one route in temporal order. `latents[t]` is the posterior
mean of the frame encoder, stored as float16. `actions[t]` takes the camera
from observation t to observation t+1. The split manifest distinguishes gallery
training routes, the previously evaluated archive route and the six new test
routes. The motion model consumes RGB and an integer action directly. The
exported frame latents can be used separately by a downstream sequence model.

```python
import numpy as np

with np.load("artifacts/phase7/latents/gallery_0.npz") as episode:
    current = episode["latents"][:-1].astype(np.float32)
    actions = episode["actions"]
    following = episode["latents"][1:].astype(np.float32)
    assert len(current) == len(actions) == len(following)
```

### Reproduce the benchmark

Use Python 3.11 and the versions in `requirements/dataset-vae.txt`. The
included captures and checkpoints suffice for evaluation. To regenerate
captures, run Blender 5.3.1 in background mode with `scripts/phase7_capture.py`
and pass each route number from 0 through 5 after `--`.

```bash
python -m pip install -r requirements/dataset-vae.txt
python scripts/phase7_evaluate.py
python scripts/export_blender_latents.py
```

All motion models receive the recorded actions at inference. After the
first observation they use their own predicted images. Each route contributes
10 one-step starts, six five-step starts and one ten-step start. Errors are
measured at a common 640 × 360 resolution. MAE averages absolute RGB
differences on a 0–1 scale. SSIM measures structural similarity. Adjacent
starts overlap and the three routes in each room share assets.

### Results on the ticket hall and reading room

| Frozen predictor | 1-step MAE | 5-step MAE | 10-step MAE |
| --- | ---: | ---: | ---: |
| Phase 5 at 320 × 180 | 0.01154 | 0.03292 | 0.04728 |
| Phase 5 at 640 × 360 | 0.01040 | 0.03501 | 0.05067 |
| Phase 6, one-step training | 0.01021 | 0.03400 | 0.04874 |
| Phase 6, five-step training | 0.01014 | 0.03373 | 0.04808 |
| Fixed camera geometry | 0.01306 | 0.04148 | 0.05138 |
| Repeat starting frame | 0.04168 | 0.07429 | 0.08241 |

The five-step-trained model achieved the lowest one-step pixel error.
The 320 × 180 model achieved the lowest five- and ten-step error. For
single-frame reconstruction the frozen frame VAE achieved a mean MAE of
0.00827 and SSIM of 0.9531 on the 66 held-out frames. These results describe
scripted indoor routes with static objects and a calibrated camera.
