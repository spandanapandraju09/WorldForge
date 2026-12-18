"""Compare two training resolutions with matched gallery pairs and archive targets."""
import json
from pathlib import Path

import numpy as np
import torch
from PIL import Image, ImageDraw
from torch.nn import functional as F
from phase3_motion import MotionVAE
from train_frame_vae import FrameVAE, ssim_batch

root = Path(__file__).resolve().parents[1] / "artifacts"
out = root / "phase5"
torch.set_num_threads(4)


def route(folder, scale):
    poses = json.loads((folder / "poses.json").read_text())
    frames = []
    for pose in poses:
        with Image.open(folder / pose["frame"]) as image:
            assert image.size == (1920,1080)
            resized = image.convert("RGB").resize((320*scale,180*scale),Image.Resampling.LANCZOS)
            frames.append(torch.from_numpy(np.asarray(resized).copy()).permute(2,0,1).float()/255)
    return torch.stack(frames), torch.tensor([p["action_from_previous"] for p in poses[1:]])


def common(image):
    return F.interpolate(image,size=(360,640),mode="bicubic",align_corners=False).clamp(0,1)


def scores(prediction, target):
    return dict(mae=(prediction-target).abs().mean().item(),ssim=ssim_batch(prediction,target).mean().item())


def rgb(frame):
    return Image.fromarray(frame.permute(1,2,0).mul(255).round().byte().numpy())


if __name__ == "__main__":
    reference, actions = route(root/"phase4",2)
    checkpoint = torch.load(root/"phase3/motion/motion_vae.pt",weights_only=True)
    frame_model = FrameVAE()
    frame_model.load_state_dict(torch.load(root/"phase3/frame/frame_vae.pt",weights_only=True)["model_state_dict"])
    report = {}
    panels = [rgb(reference[-1])]
    for scale in (1,2):
        torch.manual_seed(2026)
        model = MotionVAE(scale=scale)
        weights = {name: checkpoint["model_state_dict"][name] for name,_ in model.named_parameters()}
        model.load_state_dict({**model.state_dict(),**weights})
        optimizer = torch.optim.AdamW(model.parameters(),lr=.0003)
        gallery = [route(out/f"gallery_{i}",scale) for i in range(2)]
        current = torch.cat([f[:-1] for f,a in gallery])
        following = torch.cat([f[1:] for f,a in gallery])
        training_actions = torch.cat([a for f,a in gallery])
        for epoch in range(3):
            for ids in torch.randperm(len(current)).split(2):
                pred, recon, kl = model(current[ids],training_actions[ids],following[ids])
                loss = F.l1_loss(pred,following[ids])+.5*F.l1_loss(recon,following[ids])+.0002*kl
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
        torch.save(dict(scale=scale,model_state_dict=model.state_dict()),out/f"motion_{320*scale}.pt")
        test,_ = route(root/"phase4",scale)
        with torch.inference_mode():
            # The frame encoder expects a height congruent to four modulo eight.
            padded = F.pad(test,(0,0,0,4),mode="replicate") if scale==2 else test
            rebuilt = frame_model(padded,sample=False)[0][:,:,:test.size(2)]
            metrics = {"frame_reconstruction":scores(common(rebuilt),reference)}
            pred = test[:-1]
            for h in range(1,len(test)):
                a = actions[h-1:]
                pred = model(pred[:len(a)],a)
                if h in (1,5,10):
                    metrics[str(h)] = scores(common(pred),reference[h:])
            panels.append(rgb(common(pred)[0]))
        report[str(320*scale)] = metrics
    (out/"comparison.json").write_text(json.dumps(report,indent=2))
    sheet = Image.new("RGB",(640,3*390),"#202629")
    draw = ImageDraw.Draw(sheet)
    for row,(panel,title) in enumerate(zip(panels,["Recorded archive view","Ten steps from 320 x 180","Ten steps from 640 x 360"])):
        draw.text((12,row*390+8),title,fill="white")
        sheet.paste(panel,(0,row*390+28))
    sheet.save(out/"rollout.png")
