"""Generate the offline report from the selected checkpoints and test metrics."""
import json
from phase2_routes import ROOT
out=ROOT.parent/'phase3'
def read(path):
    return json.loads(path.read_text())
motion=read(out/'motion/metrics.json')
before=read(ROOT/'vae/metrics.json')['splits']['test']
after=read(out/'frame/metrics.json')['splits']['test']
page="""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>World Forge · Motion and reconstruction</title>
<style>
*{box-sizing:border-box}body{background:#101b1d;color:#f0f2ea;max-width:1180px;margin:auto;padding:3vw;font:16px/1.45 system-ui}
h1,h2{letter-spacing:-.035em;margin:14px 0 6px}h1{font-size:clamp(26px,3.5vw,43px)}h2{font-size:24px}
p,figcaption,small{color:#b3c3c3}p{max-width:80ch;margin:6px 0 20px}
header,nav,footer{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
header,footer{border-block:1px solid #334e51;padding:14px 0}section{margin:32px 0}
button,select{font:inherit;border:1px solid #536f71;color:inherit;background:#1c3134;border-radius:6px;padding:8px 14px;cursor:pointer}
#play{background:#b7ead2;color:#102a27;min-width:90px}b,a{color:#b7ead2}input{flex:1;min-width:90px;accent-color:#b7ead2}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:18px 0}
figure{margin:0}img{display:block;width:100%;border-radius:5px}figcaption{margin-top:6px;font-size:14px}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;text-align:right}
th,td{padding:10px 8px;border-bottom:1px solid #334e51}th:first-child,td:first-child{text-align:left}
th{font-size:13px;color:#bfd6d5}article{overflow-x:auto}td{white-space:nowrap}
#recon{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:18px 0}
@media(max-width:690px){.grid,#recon{grid-template-columns:1fr}body{padding:5vw}}
</style>
<header><strong>WORLD FORGE &nbsp; / &nbsp; 03</strong><a href="../phase2/index.html">Browse dataset</a></header>
<h1>Predicting the next view</h1>
<p>One starting image and ten recorded actions. Each prediction becomes the next input. The recorded images are shown for comparison.</p>
<nav><select id="scene" aria-label="Environment"></select><button id="play">Play</button><input type="range" id="step" min="0" max="10" value="0" aria-label="Prediction step"><b id="label"></b></nav>
<div class="grid">
<figure><img id="recorded" alt="Recorded observation"><figcaption>Recorded frame</figcaption></figure>
<figure><img id="vae" alt="Motion VAE output"><figcaption>Motion VAE</figcaption></figure>
<figure><img id="geometry" alt="Fixed geometry baseline"><figcaption>Camera geometry alone</figcaption></figure>
</div>
<small id="sequence"></small>
<section><h2>What to look for</h2>
<p>Forward steps show the clearest gain over geometry alone. Turns score almost identically. At step 10, look at the left window in North Studio. Repeated warping softens details and stretches the border where new scenery comes into view.</p>
<h2>How prediction error changes</h2>
<p>Lower mean absolute error (MAE) is better. Hold repeats the initial frame. Geometry applies the known rotation and assumes seven metres of depth for forward motion.</p>
<article><table><thead><tr><th>Steps ahead</th><th>Starts</th><th>Hold MAE</th><th>Geometry MAE</th><th>VAE MAE</th><th>VAE SSIM</th></tr></thead><tbody id="horizons"></tbody></table></article>
<h2>One step by action</h2><article><table><thead><tr><th>Action</th><th>Pairs</th><th>Hold MAE</th><th>Geometry MAE</th><th>VAE MAE</th><th>VAE SSIM</th></tr></thead><tbody id="actions"></tbody></table></article>
<p>All five test routes come from environments seen in training. The 450 turns use views derived from the same source position. The 45 forward steps change position.</p></section>
<section><h2>Frame reconstruction</h2><p>Both encoders see the image they reconstruct. Scores cover 500 full views from the same held-out routes.</p>
<article><table><thead><tr><th>Checkpoint</th><th>MAE</th><th>PSNR (dB)</th><th>SSIM</th></tr></thead><tbody id="frames"></tbody></table></article>
<div id="recon"><figure><figcaption>Phase 2</figcaption><img src="../phase2/vae/reconstructions.png" alt="Original and earlier reconstructions"></figure>
<figure><figcaption>Phase 3</figcaption><img src="frame/reconstructions.png" alt="Original and refined reconstructions"></figure></div></section>
<footer><a href="motion/metrics.json">Motion metrics</a><a href="frame/metrics.json">Frame metrics</a><a href="motion/history.json">Training history</a></footer>
<script>
const m=MOTION_DATA, scores=FRAME_DATA;
const el=id=>document.getElementById(id),scene=el('scene'),step=el('step');
m.clips.forEach((c,i)=>scene.add(new Option(c.scene.replaceAll('_',' '),i)));
function show(){
 const c=m.clips[+scene.value],s=+step.value;
 for(const id of ['recorded','vae','geometry'])el(id).src='motion/previews/'+c.episode+(s?'_'+s+'_'+id:'_input')+'.png';
 el('label').textContent='Step '+s+' / 10';
 el('sequence').textContent='From frame '+c.start+(s?' · ':' · Starting view')+c.actions.slice(0,s).join(' · ').replaceAll('_',' ');
}
let timer;
function stop(){clearInterval(timer);timer=null;el('play').textContent='Play'}
el('play').onclick=()=>{
 if(timer)return stop();
 if(+step.value===10)step.value=0;
 show();el('play').textContent='Pause';
 timer=setInterval(()=>{if(+step.value>=10)return stop();step.stepUp();show()},650);
};
scene.onchange=step.oninput=()=>{stop();show()};show();
function row(id,values){
 const line=el(id).insertRow();
 for(const v of values)line.insertCell().textContent=v;
}
for(const [id,results] of [['horizons',m.horizons],['actions',m.one_step_by_action]])
 for(const [key,v] of Object.entries(results))row(id,[key.replaceAll('_',' '),v.vae.samples,...[v.hold,v.geometry,v.vae].map(z=>z.mae.toFixed(5)),v.vae.ssim.toFixed(3)]);
scores.forEach((v,i)=>row('frames',['Phase '+(i+2),v.mae.toFixed(5),v.psnr_db.toFixed(2),v.ssim.toFixed(3)]));
</script></html>"""
(out/'index.html').write_text(page.replace('MOTION_DATA',json.dumps(motion)).replace('FRAME_DATA',json.dumps([before,after])))
