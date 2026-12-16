"""Evaluate frozen Phase 3 weights on directly rendered archive views."""
import json
import math
from pathlib import Path

import torch
from PIL import Image, ImageDraw
from phase3_evaluate import save, ssim_batch
from phase3_motion import MotionVAE
from train_action_conditioned_vae import load_rgb

root = Path(__file__).resolve().parents[1] / "artifacts"
out = root / "phase4"
poses = json.loads((out / "poses.json").read_text())
frames = []
for record in poses:
    with Image.open(out / record["frame"]) as frame:
        assert frame.size == (1920,1080)
        small = frame.convert("RGB").resize((320,180), Image.Resampling.LANCZOS)
        path = out / record["frame"].replace(".png","_320.png")
        small.save(path)
        frames.append(load_rgb(path))
for prev, curr in zip(poses, poses[1:]):
    action = curr["action_from_previous"]
    angle = math.radians(prev["heading"])
    dx, dy = curr["x"]-prev["x"], curr["y"]-prev["y"]
    assert abs(dx-(.28*math.sin(angle) if action==2 else 0))<1e-7
    assert abs(dy-(.28*math.cos(angle) if action==2 else 0))<1e-7
    assert curr["heading"]-prev["heading"] == [-2,2,0][action]
torch.set_num_threads(4)
model = MotionVAE()
model.load_state_dict(torch.load(root/"phase3/motion/motion_vae.pt", weights_only=True)["model_state_dict"])
model.eval()
frames = torch.stack(frames)
actions = torch.tensor([p["action_from_previous"] for p in poses[1:]])
pred = geo = composed = frames[:-1]
coordinates = model.uv.expand(len(pred),-1,-1,-1)
report = {}
with torch.inference_mode():
    for step in range(1,len(frames)):
        a = actions[step-1:]
        target = frames[step:]
        pred = model(pred[:len(a)],a)
        context = model.context_features(composed[:len(a)],a)
        latent = model.prior(context).chunk(2,1)[0]
        local = model.sampling_grid(composed[:len(a)],a,context,latent)
        coordinates = model.warp(coordinates[:len(a)],local)
        composed = model.warp(frames[:len(a)],coordinates)
        geo = model.baseline(geo[:len(a)],a)
        if step in (1,5,10):
            report[step] = {"starts":len(a)}
            for name, estimate in [("vae",pred),("composed",composed),("geometry",geo),("hold",frames[:len(a)])]:
                report[step][name] = dict(mae=(estimate-target).abs().mean().item(),
                                          ssim=ssim_batch(estimate,target).mean().item())
            save(composed[0],out/f"composed_{step}.png")
            save(pred[0],out/f"prediction_{step}.png")
(out/"metrics.json").write_text(json.dumps(report,indent=2))
sheet = Image.new("RGB",(1024, 3*280),"#202629")
draw = ImageDraw.Draw(sheet)
for i,idx in enumerate((0,5,10)):
    name = poses[idx]["frame"]
    for col,path in enumerate((name,name.replace(".png","_320.png"))):
        with Image.open(out/path) as im:
            im = im.resize((1920,1080),Image.Resampling.BICUBIC)
            crop = im.crop((20,310,532,558))
            sheet.paste(crop,(512*col,280*i+28))
        label = "Native 1080p" if col==0 else "320 x 180 enlarged"
        draw.text((512*col+8,280*i+6),f"Frame {idx}   {label}",fill="white")
sheet.save(out/"clarity.png")

# Include all frames at their native size in a locally playable sequence.
native = [Image.open(out/p["frame"]).convert("RGB") for p in poses]
native[0].save(out/"archive_sequence.png",save_all=True,append_images=native[1:],
               duration=350,loop=0,format="PNG")
