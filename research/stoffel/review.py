"""Generate an offline, single-file comparison of the source and Cycles captures."""

from pathlib import Path
import base64, json, sys


def embed(path):
    img = Path(path)
    mime = "jpeg" if img.suffix == ".jpg" else "png"
    return (
        "data:image/" + mime + ";base64," + base64.b64encode(img.read_bytes()).decode()
    )


# Image rectangles in native pixels. No independent stretching of the axes.
views = [
    [
        "Ogen",
        "voor",
        [157, 96, 205, 180],
        [195, 80, 410, 360],
        "De pupilcentra liggen op de plaat 188,6 pixels uit elkaar en in Blender 186,4 bij vergelijkbare kopbreedte. De binnenhoeken staan in de render dichter bij elkaar.",
    ],
    [
        "Voor",
        "voor",
        [101, 91, 314, 356],
        [104, 72, 592, 688],
        "Let op de wangen, de borst en de ruimte tussen de voorpoten.",
    ],
    [
        "Zij",
        "zij",
        [537, 92, 574, 356],
        [20, 167, 760, 475],
        "De snuit is opgewipt. In de illustratie zie je meer van de bovenkant van het schild.",
    ],
    [
        "Achter",
        "achter",
        [88, 490, 270, 315],
        [113, 10, 574, 780],
        "De achterkop en de plaats van de staart zijn goed te vergelijken. De achtercamera staat iets hoger dan het midden van het model.",
    ],
    [
        "Boven",
        "boven",
        [455, 456, 268, 340],
        [182, 10, 436, 780],
        "De ontwerpplaat toont een compactere houding. Bij de master steken kop en hals verder uit.",
    ],
    [
        "Buik",
        "onder",
        [828, 472, 244, 322],
        [182, 10, 436, 780],
        "Volg de middennaad, de vakken en de drie tenen per voet. De voetstand verschilt van de ontwerpplaat.",
    ],
]
src = embed("../../references/stoffel-reference.jpg")
data = {v[1]: embed(v[1] + ".png") for v in views}
page = """<!doctype html><html lang="nl"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Stoffel · Ontwerp en Blender</title>
<style>
*{box-sizing:border-box}body{background:#fbf4e7;color:#41281a;font:16px/1.5 system-ui;margin:auto;max-width:980px;padding:20px}
h1{font:600 clamp(28px,5vw,47px)/1.1 Georgia;margin:.4em 0}nav,footer{display:flex;gap:7px;flex-wrap:wrap;margin:16px 0}
button{color:inherit;background:transparent;border:1px solid #bea88b;border-radius:20px;padding:8px 15px;font:inherit;cursor:pointer}
button[aria-pressed=true]{background:#364d36;color:white;border-color:#364d36}#frame{position:relative;background:#e6c6a9;max-width:100%;margin:auto;border-radius:15px;overflow:hidden;touch-action:pan-y;cursor:ew-resize}
.layer{position:absolute;inset:0;overflow:hidden}img{position:absolute;user-select:none;pointer-events:none}
#bar{position:absolute;top:0;bottom:0;background:white;box-shadow:0 0 4px #40261566;width:2px;transform:translateX(-1px)}
#bar:after{content:'↔';position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);background:#fffaf0;border-radius:100%;font-size:22px;padding:2px 6px}
label{display:flex;justify-content:space-between;font-weight:600;margin-top:12px}input{width:100%;accent-color:#405e37;cursor:ew-resize}p{margin:.5em 0}small{color:#78583c}#desc{min-height:3em}
</style>
<small>SOUL &nbsp; / &nbsp; ONTWERPSTUDIE</small><h1>Stoffel van dichtbij</h1>
<p>Schuif over het beeld om de illustratie met het 3D-model te vergelijken.</p><nav></nav>
<div id="frame"><div class="layer"><img id="render" alt="Blender-render"></div><div class="layer" id="orig"><img id="bron" alt="Originele ontwerpplaat"></div><div id="bar"></div></div>
<label for="range"><span>Ontwerpplaat</span><span>Blender</span></label>
<input id="range" type="range" min="0" max="100" value="50" aria-label="Zichtbaar deel van de illustratie">
<p id="desc"></p><small>Alle beelden zijn proportioneel geschaald. De houdingen en gezichtshoeken wijken per aanzicht af. De schuif toont geen exacte driedimensionale registratie.</small>
<script>
const views=VIEWS,images=IMAGES,source=SOURCE;
const el=id=>document.getElementById(id),frame=el('frame'),range=el('range');
function set(n){range.value=n;el('orig').style.clipPath='inset(0 '+(100-range.value)+'% 0 0)';el('bar').style.left=range.value+'%'}
function move(e){let r=frame.getBoundingClientRect();set((e.clientX-r.left)/r.width*100)}
frame.onpointerdown=e=>{frame.setPointerCapture(e.pointerId);move(e)};frame.onpointermove=e=>{if(frame.hasPointerCapture(e.pointerId))move(e)};
range.oninput=()=>set(range.value);
function show(i){
 let [name,key,ref,cam,txt]=views[i],ratio=Math.max(ref[2]/ref[3],cam[2]/cam[3]);
 frame.style.aspectRatio=ratio;frame.style.width=(Math.min(580,innerHeight*.59)*ratio)+'px';
 function fit(id,rect,w,h,url){
  let [x,y,a,b]=rect,k=Math.min(ratio/a,1/b),img=el(id);
  img.style.width=w*k*100/ratio+'%';img.style.left=(.5-(x+a*.5)*k/ratio)*100+'%';img.style.top=(.5-(y+b*.5)*k)*100+'%';
  img.style.clipPath='inset('+[y/h,(w-x-a)/w,(h-y-b)/h,x/w].map(n=>n*100+'%').join(' ')+')';img.src=url;
 }
 fit('bron',ref,1536,1024,source);fit('render',cam,800,800,images[key]);
 el('desc').textContent=txt;document.querySelectorAll('button').forEach((b,j)=>b.setAttribute('aria-pressed',j===i));set(50)
}
views.forEach(([name],i)=>{let b=document.createElement('button');b.textContent=name;b.onclick=()=>show(i);document.querySelector('nav').append(b)});show(0);
</script></html>"""
Path(sys.argv[1]).write_text(
    page.replace("VIEWS", json.dumps(views))
    .replace("IMAGES", json.dumps(data))
    .replace("SOURCE", json.dumps(src))
)
