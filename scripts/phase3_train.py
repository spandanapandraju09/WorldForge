"""Fit the motion VAE on balanced training pairs, using only the prior for selection."""
import argparse
import csv
import json
from functools import lru_cache

import torch
from torch.nn import functional as F
from phase2_routes import ROOT
from phase3_motion import MotionVAE
from train_action_conditioned_vae import load_rgb

OUT=ROOT.parent/'phase3'/'motion'
DATA=ROOT/'dataset'


def rows(split):
    source='balanced_train.csv' if split=='train' else 'transitions.csv'
    with (DATA/source).open(newline='') as f:
        return [r for r in csv.DictReader(f) if r['split']==split]


@lru_cache(maxsize=3500)
def load(path):
    return (load_rgb(DATA/path)*255).round().byte().contiguous()


def batch(items):
    def stack(key):
        return torch.stack([load(r[key]) for r in items]).float()/255
    return stack('frame_t'),torch.tensor([int(r['action_id']) for r in items]),stack('frame_t_plus_1')


@torch.no_grad()
def validation(model,items):
    model.eval()
    sums=torch.zeros(3)
    counts=torch.zeros(3)
    for i in range(0,len(items),16):
        x,a,y=batch(items[i:i+16])
        error=(model(x,a)-y).abs().mean((1,2,3))
        sums.scatter_add_(0,a,error)
        counts+=torch.bincount(a,minlength=3)
    return (sums/counts).tolist()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--epochs',type=int,default=8)
    args=parser.parse_args()
    torch.set_num_threads(3)
    torch.manual_seed(2026)
    OUT.mkdir(parents=True,exist_ok=True)
    model=MotionVAE().to(memory_format=torch.channels_last)
    optimizer=torch.optim.AdamW(model.parameters(),lr=.002)
    train=rows('train')
    valid=rows('validation')
    best=float('inf')
    history=[]
    for epoch in range(1,args.epochs+1):
        model.train()
        total=0
        for ids in torch.randperm(len(train)).split(16):
            x,a,y=batch([train[i] for i in ids.tolist()])
            pred,rec,kl=model(x,a,y)
            loss=F.l1_loss(pred,y)+.5*F.l1_loss(rec,y)+.0002*kl
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),1.)
            optimizer.step()
            total+=loss.item()*len(ids)
        per_action=validation(model,valid)
        score=sum(per_action)/3
        history.append(dict(epoch=epoch,train_loss=total/len(train),validation_mae=per_action,macro_mae=score))
        print(history[-1],flush=True)
        if score<best:
            best=score
            torch.save(dict(model_state_dict=model.state_dict(),epoch=epoch,seed=2026,
                            training_pairs=len(train),validation_macro_mae=score),
                       OUT/'motion_vae.pt')
        (OUT/'history.json').write_text(json.dumps(history,indent=2)+'\n')


if __name__=='__main__':
    main()
