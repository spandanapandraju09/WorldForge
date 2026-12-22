"""Validate held-out Blender captures and score frozen frame and motion VAEs."""
import csv
import json
import math
from statistics import mean

import torch
from PIL import Image, ImageDraw
from torch.nn import functional as F
from phase3_motion import MotionVAE
from phase5_compare import common, rgb, root, route, scores
from train_frame_vae import FrameVAE

OUT = root / "phase7"
HORIZONS = (1, 5, 10)
ROUTES = [f"{scene}_{index}" for scene in ("ticket_hall", "reading_room") for index in range(3)]
CHECKPOINTS = {
    "phase5_320": root/"phase5/motion_320.pt",
    "phase5_640": root/"phase5/motion_640.pt",
    "phase6_one": root/"phase6/one_step_control.pt",
    "phase6_five": root/"phase6/five_step_training.pt",
}


def validate(folder):
    poses = json.loads((folder/"poses.json").read_text())
    assert len(poses) == 11 and poses[0]["action_from_previous"] is None
    rows = []
    for i, pose in enumerate(poses):
        with Image.open(folder/pose["frame"]) as frame:
            frame.load()
            assert frame.size == (1920,1080) and frame.mode == "RGB"
        if i == 0:
            continue
        prev = poses[i-1]
        action = pose["action_from_previous"]
        radians = math.radians(prev["heading"])
        assert action in (0,1,2)
        assert abs(pose["heading"] - prev["heading"] - (-2,2,0)[action]) < 1e-6
        for key, direction in (("x",math.sin(radians)),("y",math.cos(radians))):
            assert abs(pose[key]-prev[key]-(.28*direction if action==2 else 0)) < 1e-6
        rows.append((folder.name,i-1,prev["frame"],action,pose["frame"]))
    return rows


def clip(frames, filename):
    frames[0].save(filename,save_all=True,append_images=frames[1:],duration=[380]*10+[1000],
                   loop=0,quality=88)


@torch.inference_mode()
def main():
    models = {}
    for key,path in CHECKPOINTS.items():
        weights = torch.load(path,weights_only=True,map_location="cpu")
        model = MotionVAE(scale=weights["scale"])
        model.load_state_dict(weights["model_state_dict"])
        models[key] = model.eval()
    frame_model = FrameVAE()
    frame_model.load_state_dict(torch.load(root/"phase3/frame/frame_vae.pt",weights_only=True)["model_state_dict"])
    frame_model.eval()
    frame_scores, results, transitions = {}, {}, []
    for name in ROUTES:
        folder = OUT/name
        transitions.extend(validate(folder))
        target, actions = route(folder,2)
        low,_ = route(folder,1)
        recon = frame_model(F.pad(target,(0,0,0,4),mode="replicate"),sample=False)[0][:,:,:360]
        frame_scores[name] = scores(recon,target)
        results[name] = {}
        preview = {"recorded":target}
        for method in [*models,"geometry","hold"]:
            model = models.get(method,models["phase5_640"])
            pred = low[:-1] if method=="phase5_320" else target[:-1]
            results[name][method] = {}
            frames = [target[0]]
            for h in range(1,11):
                a = actions[h-1:]
                pred = pred[:len(a)]
                if method=="geometry":
                    pred = model.baseline(pred,a)
                elif method!="hold":
                    pred = model(pred,a)
                if method in ("phase5_640","geometry"):
                    frames.append(pred[0])
                if h in HORIZONS:
                    results[name][method][h] = dict(starts=len(a),**scores(common(pred),target[h:]))
            if method in ("phase5_640","geometry"):
                preview[method] = frames
        panels = []
        for i in range(11):
            panel = Image.new("RGB",(1200,253),"#152126")
            draw = ImageDraw.Draw(panel)
            for col,(key,label) in enumerate([("recorded","Blender"),("phase5_640","Phase 5 VAE"),("geometry","Camera geometry")]):
                panel.paste(rgb(preview[key][i]).resize((400,225),Image.Resampling.LANCZOS),(col*400,28))
                draw.text((col*400+10,8),f"{label}  |  step {i}",fill="white")
            panels.append(panel)
        clip(panels,folder/"playback.webp")
    aggregate = {m:{h:{metric:mean(results[r][m][h][metric] for r in ROUTES)
                            for metric in ("mae","ssim")} for h in HORIZONS}
                 for m in results[ROUTES[0]]}
    report = dict(split="test",routes=results,mean_by_route=aggregate,frame_vae=frame_scores)
    (OUT/"metrics.json").write_text(json.dumps(report,indent=2)+"\n")
    with (OUT/"transitions.csv").open("w",newline="") as f:
        writer = csv.writer(f,lineterminator="\n")
        writer.writerow(("route","step","frame_t","action","frame_t_plus_1"))
        writer.writerows(transitions)
    html = ['<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>World-Forge route evaluation</title><style>body{font:16px/1.5 system-ui;max-width:1200px;margin:32px auto;padding:0 20px;color:#172629}img{width:100%}select,button{font:inherit;padding:6px}td,th{padding:6px 12px;text-align:left}table{border-collapse:collapse}tr{border-bottom:1px solid #ccd3d2}</style><h1>Held-out camera routes</h1><label>Route <select id="route">']
    html.extend(f'<option value="{r}">{r.replace("_"," ")}</option>' for r in ROUTES)
    html.append('</select></label> <button onclick="show()">Replay</button><p><img id="clip" alt="Recorded frames, VAE predictions and camera geometry"></p><h2>Average pixel error</h2><table><tr><th>Model<th>1 step<th>5 steps<th>10 steps')
    for method,values in aggregate.items():
        html.append(f'<tr><td>{method}'+''.join(f'<td>{values[h]["mae"]:.5f}' for h in HORIZONS))
    html.append('</table><p>Lower error is better. Six routes across two environments. Every prediction after step one uses the previous prediction.</p><a href="metrics.json">Per-route metrics and SSIM</a><script>const route=document.querySelector("select"),img=document.querySelector("img");function show(){img.src=route.value+"/playback.webp?replay="+Date.now();}route.onchange=()=>document.querySelector("img").src=route.value+"/playback.webp";route.onchange();</script>')
    (OUT/"index.html").write_text("".join(html))

if __name__=="__main__":
    main()
