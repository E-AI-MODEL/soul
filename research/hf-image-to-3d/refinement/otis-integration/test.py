from playwright.sync_api import sync_playwright
from pathlib import Path
import json,time,hashlib
out=Path(__file__).parent
with sync_playwright() as pw:
 br=pw.chromium.launch(executable_path='/tmp/chromium',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 for name,viewport in [('phone',{'width':390,'height':844}),('desktop',{'width':1280,'height':800})]:
  pg=br.new_page(viewport=viewport,has_touch=name=='phone',is_mobile=name=='phone',reduced_motion='reduce')
  err=[];req=[]
  pg.on('pageerror',lambda e:err.append(str(e)))
  pg.on('request',lambda r:req.append(r.url))
  pg.goto('http://127.0.0.1:8832/?proef=10',wait_until='domcontentloaded')
  pg.wait_for_function("() => document.body.dataset.plek==='kamp' && window.soulProef?.world?.campReady",timeout=120000)
  assert not any('otis-research.glb' in x for x in req)
  pg.screenshot(path=str(out/f'{name}-prior.png'))
  result=pg.evaluate("""async () => {
    const {world:w,S}=window.soulProef, T=S.THREE;
    const c=await w.researchCharacter('otis-research.glb');
    window.charResearch=c;
    w.render(0);
    const s=c.skins.reduce((a,b)=>a.geometry.attributes.position.count>b.geometry.attributes.position.count?a:b), bone=s.skeleton.getBoneByName('head'), q0=bone.quaternion.clone();
    const p=s.geometry.attributes.position, v=new T.Vector3(), ids=[];
    for(let i=0;i<p.count;i+=Math.max(1,Math.floor(p.count/800))) ids.push(i);
    const positions=()=>ids.map(i=>s.applyBoneTransform(i,v.fromBufferAttribute(p,i)).clone());
    c.root.updateMatrixWorld(true);s.skeleton.update(); const before=positions();
    bone.rotateZ(.20);c.root.updateMatrixWorld(true);s.skeleton.update();
    const after=positions();const max=Math.max(...before.map((v,i)=>v.distanceTo(after[i])));
    bone.quaternion.copy(q0);c.root.updateMatrixWorld(true);s.skeleton.update(); w.render(0);
    return {scene:c.root.isGroup,skins:c.skins.length,bones:s.skeleton.bones.length,clips:c.clips.length,vertexMaxDisplacement:max,furVertexColor:s.geometry.hasAttribute("color"),furVertexColorsEnabled:s.material.vertexColors,materialsCount:(()=>{let m=new Set(); c.root.traverse(o=>{if(o.isMesh)m.add(o.material.name)});return m.size})(),charTriangles:c.skins.reduce((n,a)=>n+(a.geometry.index?.count??a.geometry.attributes.position.count)/3,0)};
  }""")
  pg.screenshot(path=str(out/f'{name}-rest.png'))
  pg.evaluate("""() => {let {world:w}=window.soulProef,c=window.charResearch,s=c.skins.reduce((a,b)=>a.geometry.attributes.position.count>b.geometry.attributes.position.count?a:b);s.skeleton.getBoneByName('head').rotateZ(.30);c.root.updateMatrixWorld(true);s.skeleton.update();w.render(0)}""")
  pg.screenshot(path=str(out/f'{name}-pose.png'))
  result.update(errors=err,late_requests=sum('otis-research.glb' in x for x in req),different=hashlib.sha256((out/f'{name}-rest.png').read_bytes()).digest()!=hashlib.sha256((out/f'{name}-pose.png').read_bytes()).digest())
  print(name,json.dumps(result),flush=True); assert result['vertexMaxDisplacement']>0.001 and result['late_requests']==1 and not err
  pg.close()
 br.close()
