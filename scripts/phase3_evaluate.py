"""Score all valid autoregressive starts without using future observations for inference."""
import json
import math
from collections import defaultdict
from itertools import groupby

import torch
from PIL import Image
from phase2_routes import ACTIONS
from phase3_motion import MotionVAE
from phase3_train import OUT, batch, rows
from train_frame_vae import ssim_batch

HORIZONS=(1,3,5,10)


def save(tensor,path):
    Image.fromarray(tensor.permute(1,2,0).mul(255).round().byte().numpy()).save(path)


def summary(values):
    mse,mae,ssim=torch.stack(values).mean(0).tolist()
    return dict(samples=len(values),mse=mse,mae=mae,ssim=ssim,psnr_db=-10*math.log10(max(mse,1e-12)))


@torch.inference_mode()
def evaluate():
    torch.set_num_threads(4)
    state=torch.load(OUT/'motion_vae.pt',weights_only=True,map_location='cpu')
    model=MotionVAE()
    model.load_state_dict(state['model_state_dict'])
    model.eval()
    previews=OUT/'previews'
    previews.mkdir(exist_ok=True)
    totals=defaultdict(lambda:defaultdict(list))
    clips=[]
    for ep,records in groupby(rows('test'),lambda r:r['episode_id']):
        seq=list(records)
        if any(int(r['step'])!=k or (k and r['frame_t']!=seq[k-1]['frame_t_plus_1']) for k,r in enumerate(seq)):
            raise ValueError(f'Broken route {ep}')
        print('Rollout',ep,flush=True)
        start=5
        clips.append(dict(scene=seq[0]['environment'],episode=ep,start=start,
                          actions=[ACTIONS[int(r['action_id'])] for r in seq[start:start+10]]))
        initial,actions,targets=batch(seq)
        save(initial[start],previews/f'{ep}_input.png')
        pred=geo=initial
        for h in range(1,max(HORIZONS)+1):
            a=actions[h-1:]
            y=targets[h-1:]
            n=len(a)
            pred=torch.cat([model(pred[i:min(i+12,n)],a[i:i+12]) for i in range(0,n,12)])
            geo=model.baseline(geo[:n],a)
            for name,v in [('vae',pred),('geometry',geo),('recorded',y),('hold',initial[:n])]:
                if name!='hold':
                    save(v[start],previews/f'{ep}_{h}_{name}.png')
                if name=='recorded' or h not in HORIZONS:
                    continue
                diff=v-y
                scores=torch.stack([diff.square().mean((1,2,3)),diff.abs().mean((1,2,3)),
                    torch.cat([ssim_batch(u,t) for u,t in zip(v.split(12),y.split(12))])],1)
                totals[str(h)][name].extend(scores.unbind())
                if h==1:
                    for action,title in ACTIONS.items():
                        totals[title][name].extend(scores[a==action].unbind())
    results={k:{method:summary(vals) for method,vals in group.items()} for k,group in totals.items()}
    report=dict(epoch=state['epoch'],training_pairs=state['training_pairs'],
                horizons={h:results[str(h)] for h in HORIZONS},
                one_step_by_action={a:results[a] for a in ACTIONS.values()},clips=clips)
    (OUT/'metrics.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report['horizons'],flush=True)


if __name__=='__main__':
    evaluate()
