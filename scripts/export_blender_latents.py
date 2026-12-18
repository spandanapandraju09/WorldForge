"""Export deterministic frame encodings with one action between adjacent frames."""
import argparse
import json
from pathlib import Path

import numpy as np
import torch
from torch.nn import functional as F
from phase5_compare import root, route
from phase7_evaluate import ROUTES
from train_frame_vae import FrameVAE


@torch.inference_mode()
def export(output):
    model = FrameVAE()
    state = torch.load(root/"phase3/frame/frame_vae.pt",weights_only=True,map_location="cpu")
    model.load_state_dict(state["model_state_dict"])
    model.eval()
    output.mkdir(parents=True,exist_ok=True)
    groups = {
        "train":[root/"phase5"/f"gallery_{i}" for i in range(2)],
        "previously_evaluated":[root/"phase4"],
        "test":[root/"phase7"/r for r in ROUTES],
    }
    manifest = []
    for split,folders in groups.items():
        for folder in folders:
            frames,actions = route(folder,2)
            latent,_ = model.encode(F.pad(frames,(0,0,0,4),mode="replicate"))
            encoded = latent.numpy().astype(np.float16)
            assert len(encoded)==len(actions)+1 and np.isfinite(encoded).all()
            filename = folder.name+".npz"
            np.savez_compressed(output/filename,latents=encoded,actions=actions.numpy())
            manifest.append(dict(split=split,route=folder.name,source=str(folder.relative_to(root)),
                                 file=filename,shape=list(encoded.shape),actions=len(actions)))
    (output/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=root/"phase7/latents")
    export(parser.parse_args().output)
