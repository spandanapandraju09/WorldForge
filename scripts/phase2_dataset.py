"""Reproject level wide-angle images into perspective observations, then audit."""
import csv
import random
import hashlib
import json
import math
import argparse
from collections import Counter
from PIL import Image, ImageStat
from phase2_routes import ROOT, SCENES, ACTIONS, routes

dataset=ROOT/'dataset'
def projection(deg):
    # R_yaw maps output camera rays into the source camera at the same optical centre.
    a=math.radians(deg)
    c,d=math.cos(a),math.sin(a)
    q=240*c+160*d
    return ((264*c-256*d)/q,0,256+264*(240*d-160*c)/q,
            -144*d/q,264/q,144-264*90/q,-d/q,0)

def build(route):
    folder=dataset/route['split']/route['episode_id']
    folder.mkdir(exist_ok=True,parents=True)
    poses=[]
    for j,p in enumerate(route['anchors']):
        path=ROOT/'sources'/route['episode_id']/f'{j:02}.png'
        with Image.open(path) as im:
            if im.size!=(512,288) or im.mode!='RGB':
                raise ValueError(str(path))
            for offset in p['angles']:
                frame=folder/f'frame_{len(poses):06}.png'
                if not frame.exists():
                    view=im.transform((320,180),Image.Transform.PERSPECTIVE,
                                      projection(offset),Image.Resampling.BICUBIC)
                    temp=frame.with_suffix('.part')
                    view.save(temp,format='PNG',compress_level=1)
                    temp.replace(frame)
                poses.append([p['x'],p['y'],p['z'],p['heading']+offset])
    return dict(route,poses=poses,frames_directory=str(folder.relative_to(dataset)),steps_recorded=len(poses)-1)

def publish(episodes):
    seen={}
    sources=set()
    counts=Counter()
    actions=Counter()
    rows=[]
    changes=[]
    for ep in episodes:
        split=ep['split']
        seq=ep['poses']
        prev=None
        for k,(x,y,z,yaw) in enumerate(seq):
            path=f"{ep['frames_directory']}/frame_{k:06}.png"
            with Image.open(dataset/path) as im:
                if im.size!=(320,180) or im.mode!='RGB':
                    raise ValueError(path)
                digest=hashlib.sha256(im.tobytes()).digest()
                if digest in seen:
                    raise ValueError(f"Repeat {path} and {seen[digest]}")
                seen[digest]=path
                thumb=im.convert('L').resize((32,18))
                if ImageStat.Stat(thumb).stddev[0]<3:
                    raise ValueError(f"Flat frame {path}")
                values=list(thumb.getdata())
            counts[split]+=1
            if k%10==0:
                source=(ep['scene'],round(x,7),round(y,7),round(z,7))
                if source in sources:
                    raise ValueError(f'Repeated source pose {source}')
                sources.add(source)
            if k:
                px,py,pz,angle=seq[k-1]
                if k%10==0:
                    action=2
                    dx,dy=.28*math.sin(math.radians(angle)),.28*math.cos(math.radians(angle))
                    if max(abs(x-px-dx),abs(y-py-dy),abs(z-pz),abs(yaw-angle))>1e-6:
                        raise ValueError(f'Invalid forward {path}')
                else:
                    action=1 if yaw>angle else 0
                    if (x,y,z)!=(px,py,pz) or abs(abs(yaw-angle)-2)>1e-6:
                        raise ValueError(f'Invalid yaw {path}')
                actions[ACTIONS[action]]+=1
                changes.append(sum(abs(a-b) for a,b in zip(values,prev))/len(values))
                rows.append([ep['episode_id'],ep['seed'],split,k-1,previous,action,ACTIONS[action],path,ep['scene']])
            prev=values
            previous=path
    report=dict(frames_by_split=counts,unique_frames=len(seen),unique_source_positions=len(sources),
                transitions=len(rows),actions=actions,minimum_thumbnail_mae_255=min(changes),
                mean_thumbnail_mae_255=sum(changes)/len(changes))
    manifest=dict(actions=ACTIONS,episodes=episodes,transitions_recorded=len(rows),transitions_file='transitions.csv',
                  pose_fields=['x_m','y_m','z_m','yaw_clockwise_from_positive_y_degrees'],
                  resolution=[320,180],source_resolution=[512,288],source_focal_px=264,focal_px=240,
                  provenance='Blender Cycles, ten perspective views per position. Source index = frame index // 10.',
                  environments=SCENES)
    with (dataset/'transitions.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow('episode_id episode_seed split step frame_t action_id action_name frame_t_plus_1 environment'.split())
        w.writerows(rows)
    # Select equal counts per action within each training route. Keep source order.
    sampler=random.Random(2026)
    balanced=[]
    for ep in episodes:
        if ep['split']!='train':
            continue
        seq=[row for row in rows if row[0]==ep['episode_id']]
        groups=[[row for row in seq if row[5]==action] for action in ACTIONS]
        count=min(map(len,groups))
        for group in groups:
            balanced.extend(sampler.sample(group,count))
    balanced.sort(key=lambda row:(row[0],row[3]))
    with (dataset/'balanced_train.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow('episode_id episode_seed split step frame_t action_id action_name frame_t_plus_1 environment'.split())
        writer.writerows(balanced)
    report['balanced_training_actions']=Counter(row[6] for row in balanced)
    (dataset/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    (ROOT/'quality.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--available',action='store_true')
    args=parser.parse_args()
    episodes=[]
    for name in SCENES:
        for route in routes(name):
            if args.available and not (ROOT/'sources'/route['episode_id']/'09.png').exists():
                continue
            episodes.append(build(route))
    print('Prepared',len(episodes),'episodes')
    if not args.available:
        publish(episodes)
