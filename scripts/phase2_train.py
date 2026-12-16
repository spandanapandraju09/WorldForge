"""Train the existing fully convolutional FrameVAE on random crops. Score full views."""
import json, math, random, argparse
import torch
import numpy as np
from PIL import Image, ImageDraw
from torch.utils.data import DataLoader, Subset
from train_frame_vae import FrameDataset, FrameVAE, vae_loss, ssim_batch
from phase2_routes import ROOT, SCENES

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--epochs',type=int,default=10)
parser.add_argument('--seed',type=int,default=2026)
parser.add_argument('--refine',action='store_true',help='Fine-tune the Phase 2 weights with edge and deterministic reconstruction losses')
args=parser.parse_args()
random.seed(args.seed)
torch.manual_seed(args.seed)
torch.set_num_threads(4)
device='mps' if torch.backends.mps.is_available() else 'cpu'
out=ROOT.parent/'phase3'/'frame' if args.refine else ROOT/'vae'
out.mkdir(exist_ok=True,parents=True)
dataset=ROOT/'dataset'
meta=json.loads((dataset/'manifest.json').read_text())
data={k:FrameDataset(dataset,k) for k in ('train','validation','test')}
model=FrameVAE().to(device,memory_format=torch.channels_last)
if args.refine:
    base=torch.load(ROOT/'vae'/'frame_vae.pt',map_location='cpu',weights_only=True)
    model.load_state_dict(base['model_state_dict'])
opt=torch.optim.AdamW(model.parameters(),lr=.0004 if args.refine else .001,weight_decay=1e-5)
beta=2e-7 if args.refine else 1e-6
def batch(x):
    return x.to(device,memory_format=torch.channels_last)

# Cache bytes once so every epoch can use a different patch per image.
images=torch.stack([(x*255).round().byte() for x in data['train']])
def crops(indices):
    items=[]
    for i in indices:
        y=random.randint(0,120)
        x=random.randint(0,240)
        items.append(images[i,:,y:y+60,x:x+80])
    return batch(torch.stack(items).float()/255)

@torch.no_grad()
def score(split,indices=None,preview=False):
    model.eval()
    ds=data[split]
    chosen=list(range(len(ds))) if indices is None else indices
    records=[]
    prior=None
    deltas=[]
    examples={}
    for b,frames in enumerate(DataLoader(Subset(ds,chosen),batch_size=8)):
        target=batch(frames)
        rec=model(target,sample=False)[0]
        diff=rec-target
        values=torch.stack([diff.square().mean((1,2,3)),diff.abs().mean((1,2,3)),ssim_batch(rec,target)],1).cpu().tolist()
        for j,value in enumerate(values):
            path=ds.paths[chosen[b*8+j]]
            ep=path.parent.name
            scene=SCENES[int(ep.split('_')[1])//10]
            records.append((scene,value))
            if prior is not None and prior[0]==ep and indices is None:
                deltas.append(float((diff[j]-prior[1]).abs().mean()))
            prior=(ep,diff[j])
            if preview and scene not in examples and path.stem=='frame_000045':
                examples[scene]=[frames[j],rec[j].cpu()]
    if preview:
        sheet=Image.new('RGB',(680,5*215+34),'#112125')
        draw=ImageDraw.Draw(sheet)
        draw.text((12,8),'Input   /   320 x 180',fill='white')
        draw.text((350,8),'Frame VAE reconstruction',fill='white')
        for i,(scene,items) in enumerate(examples.items()):
            draw.text((12,36+215*i),scene.replace('_',' '),fill='#a1d7cf')
            for j,t in enumerate(items):
                sheet.paste(Image.fromarray((t.permute(1,2,0).numpy()*255).round().astype('uint8')),(12+338*j,55+215*i))
        sheet.save(out/'reconstructions.png')
    def aggregate(vals):
        mse,mae,ssim=np.mean(vals,axis=0).tolist()
        return dict(frames=len(vals),mse=mse,mae=mae,ssim=ssim,psnr_db=-10*math.log10(max(mse,1e-12)))
    result=aggregate([v for _,v in records])
    result['by_scene']={name:aggregate([v for scene,v in records if scene==name]) for name in SCENES}
    if deltas:
        result['temporal_delta_mae']=float(np.mean(deltas))
    return result

history=[]
best=float('inf')
print('Training',device,images.shape,flush=True)
for epoch in range(1,args.epochs+1):
    model.train()
    total=0
    for ids in torch.randperm(len(images)).split(32):
        x=crops(ids)
        opt.zero_grad(set_to_none=True)
        rec,mu,logvar=model(x)
        loss,_,_=vae_loss(rec,x,mu,logvar,beta)
        if args.refine:
            # Optimize the same posterior-mean reconstruction used at inference.
            diff=model.decode(mu)-x
            edge=sum(diff.diff(dim=d).abs().mean() for d in (2,3))
            loss=loss+diff.abs().mean()+.4*edge
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(),5.)
        opt.step()
        total+=loss.item()*len(ids)
    validation=score('validation',range(4,len(data['validation']),10))
    metric=validation['mae']
    history.append(dict(epoch=epoch,train_patch_loss=total/len(images),validation_subset_mae=metric))
    print(history[-1],flush=True)
    if metric<best:
        best=metric
        checkpoint=dict(model_state_dict={k:v.detach().cpu().clone() for k,v in model.state_dict().items()},
                        best_epoch=epoch,seed=args.seed,input_shape=[3,180,320],latent_channels=16)
        torch.save(checkpoint,out/'frame_vae.pt')
    (out/'history.json').write_text(json.dumps(history,indent=2)+'\n')
model.load_state_dict(checkpoint['model_state_dict'])
results=dict(device=device,seed=args.seed,best_epoch=checkpoint['best_epoch'],beta=beta,
             refined=args.refine,training_crop=[80,60],evaluation_resolution=[320,180],latent_shape=[16,23,40],
             selection='Minimum full-frame MAE on one view per validation source position',
             splits={'validation':score('validation'),'test':score('test',preview=True)})
(out/'metrics.json').write_text(json.dumps(results,indent=2)+'\n')
print(results['splits']['test'],flush=True)
