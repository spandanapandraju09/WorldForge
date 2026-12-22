"""Generate a self-contained interface with relative links to the local dataset."""
import json
from phase2_routes import ROOT, SCENES
data=json.loads((ROOT/'dataset/manifest.json').read_text())
audit=json.loads((ROOT/'quality.json').read_text())
report=json.loads((ROOT/'vae/metrics.json').read_text()) if (ROOT/'vae/metrics.json').exists() else None
clips=[dict(name=e['scene'].replace('_',' '),split=e['split'],id=e['episode_id'],poses=e['poses']) for e in data['episodes']]
stills={}
for scene in SCENES:
    path='showcase/'+scene+'_0001.png' if scene!='North_Studio' else '../north_studio/train/episode_0000/frame_000000.png'
    if (ROOT/path).exists():
        stills[scene.replace('_',' ')]=path
template=r"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>World Forge · Phase 2</title>
<style>
*{box-sizing:border-box}body{max-width:1120px;margin:auto;background:#101b1d;color:#eef1e7;padding:3vw;font:16px/1.45 system-ui}
header,nav,section,footer{display:flex;gap:12px;align-items:center;justify-content:space-between;flex-wrap:wrap}header{border-bottom:1px solid #385054;padding-bottom:16px}h1{font-size:24px;margin:0;letter-spacing:-.8px}h2{font-size:20px;margin:0}b,a{color:#afe5ce}
small,caption,figcaption{color:#afc2c2}button,select{font:inherit;color:inherit;background:#203336;border:1px solid #456064;border-radius:5px;padding:8px;cursor:pointer}
button:disabled{opacity:.4}#play{background:#b8edcf;color:#102b24;min-width:85px}input{flex:1;min-width:90px;accent-color:#afe5ce}
section{margin:24px 0}figure{margin:0;flex:1;min-width:min(100%,320px)}img{width:100%;display:block;border-radius:5px}figure img{aspect-ratio:16/9;object-fit:contain;background:#0c1515}
figcaption{margin:6px 0}footer{font-size:14px;border-top:1px solid #385054;padding-top:16px}table{width:100%;border-collapse:collapse;text-align:right;font-variant-numeric:tabular-nums}td,th{padding:9px;border-bottom:1px solid #385054}td:first-child,th:first-child{text-align:left}#score img{max-width:680px;margin:18px auto}summary{cursor:pointer;margin-top:18px}p{color:#c4d3d2}
</style>
<header><h1>World Forge &nbsp; / &nbsp; Phase 2</h1><small id="stats"></small></header>
<section><select id="place" aria-label="Scene"></select><select id="route" aria-label="Route"></select><b id="step"></b></section>
<section><figure><img id="current" alt="Current observation"><figcaption id="pose"></figcaption></figure>
<figure><img id="future" alt="Next observation"><figcaption id="action"></figcaption></figure></section>
<nav><button id="play">Play</button><button id="prev">Back</button><input type="range" min="0" max="98" value="0" id="slider" aria-label="Transition"><button id="next">Next</button></nav>
<p>Each 512 × 288 Blender source gives ten 320 × 180 views from the same point. A turn changes the viewing angle by 2°. Moving forward advances the camera 28 cm to a new source.</p>
<footer><a id="still" hidden>4K scene still</a><a id="src">Open source PNG</a><a href="dataset/transitions.csv">Action labels</a><a href="dataset/balanced_train.csv">Balanced training pairs</a><a href="dataset/manifest.json">Camera poses</a><a href="quality.json">Quality report</a></footer>
<section id="score"></section>
<script>
const stills=STILL_DATA,clips=CLIP_DATA,audit=AUDIT_DATA,model=MODEL_DATA;
const el=id=>document.getElementById(id), place=el('place'),route=el('route'),slider=el('slider');
el('stats').textContent=audit.unique_frames+' views · '+audit.unique_source_positions+' source positions · '+clips.length+' routes';
for(const name of new Set(clips.map(c=>c.name)))place.add(new Option(name,name));
let timer;
function pause(){clearInterval(timer);timer=null;el('play').textContent='Play'}
function show(n){
 const c=clips[+route.value];n=Math.min(98,Math.max(0,n));slider.value=n;
 const [x,y,z,a]=c.poses[n],b=c.poses[n+1][3];
 const url=k=>'dataset/'+c.split+'/'+c.id+'/frame_'+String(k).padStart(6,'0')+'.png';
 el('current').src=url(n);el('future').src=url(n+1);
 el('src').href='sources/'+c.id+'/'+String(Math.floor(n/10)).padStart(2,'0')+'.png';
 el('step').textContent='Transition '+(n+1)+' / 99';
 el('pose').textContent='Frame '+n+' · '+x.toFixed(2)+', '+y.toFixed(2)+', '+z.toFixed(2)+' m · '+a.toFixed(1)+'°';
 el('action').textContent=(a===b?'Forward 28 cm':b>a?'Turn right 2°':'Turn left 2°')+' · Frame '+(n+1);
 el('next').disabled=n===98;el('prev').disabled=n===0;
}
function load(){pause();
 el('still').hidden=!stills[place.value];
 el('still').href=stills[place.value]||'';
 route.replaceChildren();clips.forEach((c,i)=>{if(c.name===place.value)route.add(new Option(c.id+' · '+c.split,i))});show(0)}
place.onchange=load;route.onchange=()=>{pause();show(0)};slider.oninput=()=>show(+slider.value);
el('prev').onclick=()=>show(+slider.value-1);el('next').onclick=()=>show(+slider.value+1);
el('play').onclick=()=>{if(timer)return pause();if(+slider.value===98)show(0);el('play').textContent='Pause';
timer=setInterval(()=>{if(+slider.value===98)pause();else show(+slider.value+1)},240)};
load();
if(model){
 const test=model.splits.test;
 el('score').innerHTML='<h2>Frame VAE · Held-out routes</h2><table><tr><th>Scene</th><th>MAE</th><th>PSNR (dB)</th><th>SSIM</th></tr>'+
 Object.entries({...test.by_scene,Overall:test}).map(([k,v])=>'<tr><td>'+k.replaceAll('_',' ')+'</td><td>'+v.mae.toFixed(4)+'</td><td>'+v.psnr_db.toFixed(2)+'</td><td>'+v.ssim.toFixed(3)+'</td></tr>').join('')+
 '</table><p>Reconstruction of recorded frames from known scenes. Each scene contributes one test route. The model sees its input image.</p><details open><summary>Originals and reconstructions</summary><img src="vae/reconstructions.png" alt="Five input and reconstruction pairs"></details><a href="vae/metrics.json">Full metrics</a>';
}
</script></html>"""
for tag,values in [('STILL_DATA',stills),('CLIP_DATA',clips),('AUDIT_DATA',audit),('MODEL_DATA',report)]:
    template=template.replace(tag,json.dumps(values))
(ROOT/'index.html').write_text(template)
