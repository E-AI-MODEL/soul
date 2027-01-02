set -eu
d=$(mktemp -d)
trap 'rm -f "$d/t.mjs" "$d/sterren.js" "$d/check.mjs" && rmdir "$d"' EXIT
rev=331706e36fd85998fa8840afa0a76fd9bd699680
git show "$rev":source/public/sterrenwereld/vendor/three.bundle.js > "$d/t.mjs"
git show "$rev":source/public/sterrenwereld/sterren.js > "$d/sterren.js"
{
echo "import * as THREE from './t.mjs';const sceneStoffel=new THREE.Scene(),buikTexture=null,schildTexture=null,clamp=(x,a,b)=>Math.max(a,Math.min(x,b)),maakCanvas=()=>new THREE.Texture();"
sed -n '359,571p;572s/.*/const zijTexture=new THREE.Texture();/p;587,671p' "$d/sterren.js"
cat <<'JS'
let tris=0;
stoffel.traverse(o=>{if(o.isMesh)tris+=(o.geometry.index||o.geometry.attributes.position).count/3})
console.log(tris,new THREE.Box3().setFromObject(stoffel,true).getSize(new THREE.Vector3()))
const p=lichaam.geometry.attributes.position;let w=0;for(let i=0;i<p.count;i++)if(p.getZ(i)>.91&&p.getY(i)>1.16)w=Math.max(w,Math.abs(p.getX(i)));console.log("Head width",2*w)
if(process.env.OUT){const fs=await import("node:fs");const out=[];stoffel.traverse(o=>{if(!o.isMesh)return;const g=o.geometry,p=g.attributes.position;const geo=g.index?g.toNonIndexed():g.clone();geo.applyMatrix4(o.matrixWorld);out.push(Buffer.from(geo.attributes.position.array.buffer))});fs.writeFileSync(process.env.OUT,Buffer.concat(out))}
JS
} >"$d/check.mjs"
node "$d/check.mjs"
