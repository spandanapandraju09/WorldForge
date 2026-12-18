"""Compare one-step and five-step fine-tuning with matched starts and update counts."""
import json

import torch
from torch.nn import functional as F
from PIL import Image, ImageDraw
from phase5_compare import root, route, rgb, scores
from phase3_motion import MotionVAE


def main():
    gallery = [route(root/"phase5"/f"gallery_{i}", 2) for i in range(2)]
    archive, actions = route(root/"phase4", 2)
    weights = torch.load(root/"phase5/motion_640.pt", weights_only=True)["model_state_dict"]
    output = root/"phase6"
    output.mkdir(exist_ok=True)
    report = {}
    panels = [("Recorded archive view", rgb(archive[-1]))]
    for horizon in (0, 1, 5):
        model = MotionVAE(scale=2)
        model.load_state_dict(weights)
        optimizer = torch.optim.AdamW(model.parameters(), lr=.0001)
        generator = torch.Generator().manual_seed(2026)
        for epoch in range(3 if horizon else 0):
            for index in torch.randperm(12, generator=generator).tolist():
                route_index, start = divmod(index, 6)
                frames, moves = gallery[route_index]
                prediction = frames[start:start+1]
                loss = 0
                for offset in range(horizon):
                    pos = start + offset
                    prediction = model(prediction, moves[pos:pos+1])
                    loss += F.l1_loss(prediction, frames[pos+1:pos+2])
                optimizer.zero_grad()
                (loss/horizon).backward()
                optimizer.step()
        name = {0:"phase5",1:"one_step_control",5:"five_step_training"}[horizon]
        if horizon:
            torch.save(dict(scale=2,model_state_dict=model.state_dict()),output/f"{name}.pt")
        report[name] = {}
        with torch.inference_mode():
            prediction = archive[:-1]
            for step in range(1,len(archive)):
                moves = actions[step-1:]
                prediction = model(prediction[:len(moves)],moves)
                if step in (1,5,10):
                    report[name][step] = dict(starts=len(moves),**scores(prediction,archive[step:]))
            panels.append((name.replace("_"," "),rgb(prediction[0])))
    sheet = Image.new("RGB",(1280,776),"#202629")
    draw = ImageDraw.Draw(sheet)
    for i,(label,panel) in enumerate(panels):
        x,y = i%2*640,i//2*388
        draw.text((x+10,y+7),label,fill="white")
        sheet.paste(panel,(x,y+28))
    sheet.save(output/"archive_step10.png")
    (output/"metrics.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report))

if __name__ == "__main__":
    main()
